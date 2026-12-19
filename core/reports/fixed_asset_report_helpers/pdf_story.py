# pyright: reportMissingTypeStubs=false, reportPrivateUsage=false, reportUnknownParameterType=false, reportUnknownArgumentType=false, reportUnknownLambdaType=false, reportUnknownVariableType=false, reportUnknownMemberType=false, reportMissingParameterType=false, reportIncompatibleMethodOverride=false, reportOptionalMemberAccess=false, reportRedeclaration=false, reportAssignmentType=false
"""Fixed-assets PDF story building with wrapped cells and theme-token tables."""

from reportlab.lib.units import cm
from reportlab.platypus import CondPageBreak, KeepTogether, Spacer

from core.reports.fixed_asset_report_helpers.context import (
    fixed_asset_display_value,
    fixed_asset_report_label,
)
from core.reports.fixed_asset_report_helpers.pdf_table import fixed_asset_pdf_table
from core.reports.fixed_asset_report_helpers.pdf_theme import (
    CONTENT_WIDTH,
    DETAIL_WIDTHS,
    FURNITURE_WIDTHS,
    LEDGER_WIDTHS,
    VALUATION_WIDTHS,
    fixed_asset_pdf_paragraph,
)


def build_fixed_asset_pdf_story(asset, lang, t, styles):
    rtl = styles["rtl"]
    data = asset.to_dict()

    def label(key, default):
        return fixed_asset_report_label(t, lang, key, default)

    def user(value):
        if value is None or str(value).strip() in ("", "None"):
            return "-"
        return value

    def display(value):
        return fixed_asset_display_value(value, lang)

    def money(value):
        return f"{float(value or 0):,.2f}"

    story = []
    gain = float(data.get("gain_loss") or 0)
    gain_style = styles["cell_pos"] if gain > 0 else styles["cell_neg"] if gain < 0 else styles["cell_end"]
    basic_rows = [
        [label("asset_name", "Asset Name"), user(data.get("name"))],
        [label("asset_type", "Asset Type"), label(data.get("asset_type"), data.get("asset_type"))],
        [label("status", "Status"), label(data.get("status"), data.get("status"))],
        [label("purchase_date", "Purchase Date"), display(data.get("purchase_date"))],
        [label("purchase_price_base", "Purchase Price ({base})"), money(data.get("purchase_price"))],
        [label("total_investment_base", "Total Investment ({base})"), money(data.get("total_investment") or data.get("purchase_price"))],
        [label("current_market_value", "Current Market Value"), money(data.get("current_market_value"))],
        [label("gain_loss", "Gain / Loss"), fixed_asset_pdf_paragraph(money(data.get("gain_loss")), gain_style)],
        [label("notes", "Notes"), user(data.get("notes"))],
    ]
    heading = fixed_asset_pdf_paragraph(
        f"{label('asset_details', 'Asset Details')}: {user(asset.name)}",
        styles["section"],
    )
    details_table = fixed_asset_pdf_table(basic_rows, DETAIL_WIDTHS, styles=styles, rtl=rtl, label_col=0)
    story.append(KeepTogether([heading, details_table]))
    story.append(Spacer(1, 0.25 * cm))

    def append_table_section(title, table):
        heading = fixed_asset_pdf_paragraph(title, styles["subsection"])
        table.wrap(CONTENT_WIDTH, 10000)
        row_heights = getattr(table, "_rowHeights", None) or []
        keep_rows = 1 + int(getattr(table, "_repeatRows", 0) or 0)
        needed = heading.wrap(CONTENT_WIDTH, 10000)[1] + sum(row_heights[:keep_rows]) + 20
        story.append(CondPageBreak(needed))
        story.append(heading)
        story.append(table)
        story.append(Spacer(1, 0.25 * cm))

    def append_collection(title, rows, widths, numeric_cols=()):
        if not rows:
            return
        table = fixed_asset_pdf_table(
            rows,
            widths,
            header=True,
            styles=styles,
            rtl=rtl,
            numeric_cols=numeric_cols,
        )
        append_table_section(title, table)

    for key, default in (("acquisition_costs", "Acquisition Costs"), ("renovations", "Renovations")):
        items = data.get(key) or []
        if not items:
            continue
        rows = [
            [
                label("date", "Date"),
                label("category", "Category"),
                label("amount_base", "Amount ({base})"),
                label("notes", "Notes"),
            ]
        ]
        rows.extend(
            [
                display(item.get("date")),
                user(item.get("category")),
                money(item.get("amount_base")),
                user(item.get("notes")),
            ]
            for item in items
        )
        append_collection(label(key, default), rows, LEDGER_WIDTHS, (2,))

    furniture = data.get("furniture") or []
    if furniture:
        rows = [
            [
                label("asset_name", "Item"),
                label("category", "Category"),
                label("purchase_date", "Purchase Date"),
                label("amount_base", "Amount ({base})"),
                label("notes", "Notes"),
            ]
        ]
        rows.extend(
            [
                user(item.get("name")),
                user(item.get("category")),
                display(item.get("purchase_date")),
                money(item.get("amount_base")),
                user(item.get("notes")),
            ]
            for item in furniture
        )
        append_collection(label("furniture", "Furniture"), rows, FURNITURE_WIDTHS, (3,))

    valuations = data.get("valuation_history") or []
    if valuations:
        rows = [
            [
                label("date", "Date"),
                label("current_market_value", "Current Market Value"),
                label("valuation_source", "Valuation Source"),
                label("notes", "Notes"),
            ]
        ]
        rows.extend(
            [
                display(item.get("valuation_date")),
                money(item.get("market_value")),
                user(item.get("valuation_source")),
                user(item.get("notes")),
            ]
            for item in valuations
        )
        append_collection(label("valuation_history", "Valuation History"), rows, VALUATION_WIDTHS, (1,))

    sale = data.get("sale") or None
    if sale:
        sale_rows = [
            [label("sale_date", "Sale Date"), display(sale.get("sale_date"))],
            [label("sale_price_base", "Sale Price ({base})"), money(sale.get("sale_price"))],
            [label("selling_expenses_base", "Selling Expenses ({base})"), money(sale.get("selling_expenses"))],
            [label("net_sale_amount", "Net Sale Amount"), money(sale.get("net_sale_amount"))],
            [label("deposit_balance", "Deposit Balance"), display(sale.get("deposit_balance_id"))],
            [label("notes", "Notes"), user(sale.get("notes"))],
        ]
        append_table_section(
            label("sale_information", "Sale Information"),
            fixed_asset_pdf_table(sale_rows, DETAIL_WIDTHS, styles=styles, rtl=rtl, label_col=0),
        )
    return story
