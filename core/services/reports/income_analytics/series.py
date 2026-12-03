"""Multi-Year mode: one series entry per selected year + per-year amounts on every group / item."""
from core.services.reports.income_analytics import periods


def period_rows(all_rows, src_filter, periods_list, months):
    return [
        [r for r in all_rows if r["source"] in src_filter and periods.in_period(r, p, months)]
        for p in periods_list
    ]


def saving_through(rows, year, month=12):
    """Total saving: every income minus every expense, cumulative from the first record to the end of year/month."""
    cutoff = (year, month)
    return round(sum(-r["amount"] if r["source"] == "expense" else r["amount"]
                     for r in rows if (r["year"], r["month"]) <= cutoff), 2)


def build_series(per_rows, periods_list, saving_rows):
    out = []
    for p, rows in zip(periods_list, per_rows):
        st = periods.period_stats(rows)
        spent = {}
        srcs = {}
        for r in rows:
            d = srcs.setdefault(r["source"], {"amount": 0.0, "count": 0})
            d["amount"] += r["amount"]
            d["count"] += 1
            if r["source"] == "expense":
                spent[str(r["month"])] = spent.get(str(r["month"]), 0) + r["amount"]
        out.append({
            "year": p["year"], "total": st["total"], "expense": st["expense"], "net": st["net"],
            "saving": saving_through(saving_rows, p["year"]),
            "records": st["records"], "active_months": st["active_months"], "by_month": st["by_month"],
            "expense_by_month": {m: round(v, 2) for m, v in sorted(spent.items(), key=lambda kv: int(kv[0]))},
            "sources": {k: {"amount": round(v["amount"], 2), "count": v["count"]} for k, v in srcs.items()},
        })
    return out


def attach_series(groups, per_rows, mode):
    """Add amounts[] / counts[] (one value per selected year) to groups and items; A/B fields follow years 0 / 1."""
    def sums(rs, src, key=None):
        sel = [r for r in rs if r["source"] == src and (key is None or periods.item_key(r, mode) == key)]
        return round(sum(r["amount"] for r in sel), 2), len(sel)

    for g in groups:
        vals = [sums(rs, g["source"]) for rs in per_rows]
        g["amounts"], g["counts"] = [v[0] for v in vals], [v[1] for v in vals]
        for it in g["items"]:
            iv = [sums(rs, g["source"], it["key"]) for rs in per_rows]
            it["amounts"], it["counts"] = [v[0] for v in iv], [v[1] for v in iv]
            _fill_ab(it)
        _fill_ab(g)


def _fill_ab(node):
    a, c = node["amounts"], node["counts"]
    node["amount_a"], node["count_a"] = a[0], c[0]
    node["amount_b"], node["count_b"] = (a[1], c[1]) if len(a) > 1 else (0, 0)
