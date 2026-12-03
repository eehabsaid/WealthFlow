"""Income Analytics service: one read-only build() for the API and both exports."""
from datetime import date

from core.services.reports.income_analytics import periods, series
from core.services.reports.income_analytics.sources import SOURCES, SOURCE_IDS, extract_all


def _period_numbers(i, multi, stats_a, stats_b):
    st = multi[i] if multi else (stats_a if i == 0 else stats_b)
    return {"total": st["total"], "records": st["records"], "by_month": st["by_month"], "saving": st["saving"]}


def build_income_analytics(owner, query):
    """query: a django QueryDict (or any .get()-able) with mode/year/months/ya/yb/ma/mya/mb/myb/sources/basis."""
    basis = query.get("basis") if query.get("basis") in ("net", "gross") else "net"
    all_rows = extract_all(owner, basis)

    sources_param = periods.parse_sources(query.get("sources"))
    src_filter = set(sources_param) if sources_param else set(SOURCE_IDS)
    rows = [r for r in all_rows if r["source"] in src_filter]

    all_years = sorted({r["year"] for r in all_rows}, reverse=True)
    mode, periods_list = periods.resolve_periods(rows, query, all_years)
    months = periods.parse_months(query.get("months")) if mode != "mom" else []

    in_a = [r for r in all_rows if periods.in_period(r, periods_list[0], months)]
    in_b = [r for r in all_rows if periods.in_period(r, periods_list[1], months)] if len(periods_list) > 1 else []
    rows_a = [r for r in in_a if r["source"] in src_filter]
    rows_b = [r for r in in_b if r["source"] in src_filter]

    stats_a = periods.period_stats(rows_a)
    stats_b = periods.period_stats(rows_b) if rows_b is not None else None
    # Total saving always uses every source and month on the net (paid) basis, whatever the filters.
    sav_rows = all_rows if basis == "net" else extract_all(owner, "net")
    for st, p in ((stats_a, periods_list[0]), (stats_b, periods_list[1] if len(periods_list) > 1 else None)):
        st["saving"] = series.saving_through(sav_rows, p["year"], p["month"] or 12) if p else 0

    # off mode: previous period = the same months of the previous year
    prev_total = None
    if mode == "off":
        prev_year = periods_list[0]["year"] - 1
        prev_rows = [r for r in rows if r["year"] == prev_year and (not months or r["month"] in months)]
        prev_total = round(sum(r["amount"] for r in prev_rows if r["source"] != "expense"), 2)

    groups = periods.group_rows(rows_a, rows_b, mode)
    multi = None
    per_rows = []
    if mode == "multi":
        per_rows = series.period_rows(all_rows, src_filter, periods_list, months)
        groups = periods.group_rows([r for rs in per_rows for r in rs], [], mode)
        series.attach_series(groups, per_rows, mode)
        multi = series.build_series(per_rows, periods_list, sav_rows)
    comparing = len(periods_list) > 1

    records = []
    rec_sets = [(p["key"], rs) for p, rs in zip(periods_list, per_rows)] if multi else (("A", rows_a), ("B", rows_b))
    for pk, p_rows in rec_sets:
        for r in p_rows:
            records.append({
                "source": r["source"],
                "key": periods.item_key(r, mode),
                "period": pk,
                "date": r["date"],
                "ref": r["ref"],
                "amount": r["amount"],
            })

    years_available = sorted({r["year"] for r in all_rows} | {date.today().year}, reverse=True)
    month_pairs = sorted({(r["year"], r["month"]) for r in all_rows}, reverse=True)
    latest_two_months = [
        {"year": y, "month": m} for y, m in month_pairs[:2]
    ]

    # Yellow note: gross basis, and a salary month in the selection has a paid amount but no gross.
    salary_gross_missing = basis == "gross" and any(
        r.get("gross_missing") for r in rows_a + rows_b if r["source"] == "salary"
    )

    return {
        "mode": mode,
        "basis": basis,
        "salary_gross_missing": salary_gross_missing,
        "years_available": years_available,
        "latest_two_months": latest_two_months,
        "sources": [
            {
                "id": s["id"],
                "color": s["color"],
                "total": round(sum(r["amount"] for r in in_a if r["source"] == s["id"]), 2),
                "count_a": sum(1 for r in in_a if r["source"] == s["id"]),
                "count_b": sum(1 for r in in_b if r["source"] == s["id"]),
            }
            for s in SOURCES
        ],
        "periods": [
            {
                "key": p["key"],
                "year": p["year"],
                "month": p["month"],
                **_period_numbers(i, multi, stats_a, stats_b),
            }
            for i, p in enumerate(periods_list)
        ],
        "stats_a": stats_a,
        "stats_b": stats_b,
        "groups": groups,
        "grand": {
            "total_a": stats_a["total"],
            "total_b": stats_b["total"] if comparing else None,
            "expense_a": stats_a["expense"],
            "expense_b": stats_b["expense"] if comparing else None,
            "net_a": stats_a["net"],
            "net_b": stats_b["net"] if comparing else None,
            "saving_a": stats_a["saving"],
            "saving_b": stats_b["saving"] if comparing else None,
        },
        "series": multi,
        "prev_period_total": prev_total,
        "records": records,
    }
