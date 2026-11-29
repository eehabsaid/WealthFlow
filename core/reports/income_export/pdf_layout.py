"""Income Analytics PDF building blocks: styles, RTL-aware rows, KPI cards, source and breakdown tables."""
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, Table, TableStyle

from core.reports.income_export.context import SOURCE_COLORS, income_item_label, income_source_label
from core.reports.pdf_font_utils import process_pdf_text

NAVY = colors.HexColor("#0d1530")
ACCENT = colors.HexColor("#1a6ef5")
MUTED = colors.HexColor("#4a6399")
CARD = colors.HexColor("#f3f6fc")
GRID = colors.HexColor("#d7e0ef")
SUB_BG = colors.HexColor("#f7f9fd")
UP = colors.HexColor("#00a870")
DOWN = colors.HexColor("#e0284a")
WIDTH = 17.8 * cm


def txt(text):
    return process_pdf_text(str(text))


def money(v):
    return f"{float(v or 0):,.2f}"


def pct(a, b):
    if not a:
        return "—"
    p = (b - a) / abs(a) * 100
    return f"{p:+.1f}%" if round(p, 1) else "0.0%"


def tint(hex_color, keep=0.16):
    c = colors.HexColor(hex_color)
    return colors.Color(1 - (1 - c.red) * keep, 1 - (1 - c.green) * keep, 1 - (1 - c.blue) * keep)


class Layout:
    """Holds fonts, direction and labels; every table is mirrored for Arabic."""

    def __init__(self, t, font, bold, rtl):
        self.t, self.font, self.bold, self.rtl = t, font, bold, rtl
        side = 2 if rtl else 0
        self.st_label = ParagraphStyle("l", fontName=font, fontSize=8, leading=10, textColor=MUTED, alignment=side)
        self.st_value = ParagraphStyle("v", fontName=bold, fontSize=13, leading=16, textColor=NAVY, alignment=side)
        self.st_h = ParagraphStyle("h", fontName=bold, fontSize=12, leading=15, textColor=NAVY, spaceBefore=12, spaceAfter=6, alignment=side)
        self.text_align = "RIGHT" if rtl else "LEFT"

    def tr(self, key, default):
        return self.t.get(key, default)

    def row(self, cells):
        return list(reversed(cells)) if self.rtl else list(cells)

    def widths(self, ws):
        return list(reversed(ws)) if self.rtl else list(ws)

    def col(self, i, n):
        return n - 1 - i if self.rtl else i

    def base_style(self, n_cols, num_from):
        """Grid, padding, fonts; text column aligned to the reading side, numbers to the other side."""
        num_align = "LEFT" if self.rtl else "RIGHT"
        style = [
            ("FONTNAME", (0, 0), (-1, -1), self.font),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
            ("LINEBELOW", (0, 0), (-1, -1), 0.4, GRID),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), self.bold),
        ]
        for i in range(n_cols):
            c = self.col(i, n_cols)
            style.append(("ALIGN", (c, 0), (c, -1), num_align if i >= num_from else self.text_align))
        return style

    def _head(self, first, labels, comparing):
        head = list(first)
        if comparing:
            return head + [labels[0], labels[1], self.tr("income_change", "Change"), "%"]
        return head + [self.tr("income_count", "Records"), self.tr("income_amount", "Amount"), self.tr("income_share", "of total")]

    def kpis(self, d, labels):
        sa, comparing = d["stats_a"], d["grand"]["total_b"] is not None
        total = self.tr("income_total", "Total income")
        cells = [(f"{total} · {labels[0]}", money(sa["total"]))]
        if comparing:
            total_b = d["grand"]["total_b"]
            cells += [(f"{total} · {labels[1]}", money(total_b)),
                      (self.tr("income_change", "Change"), f"{money(total_b - sa['total'])}  ({pct(sa['total'], total_b)})")]
        else:
            avg = sa["total"] / sa["active_months"] if sa["active_months"] else 0
            cells += [(self.tr("income_avg", "Average per month"), money(avg)),
                      (self.tr("income_best", "Best month"), money(sa["best_month_total"] or 0))]
        cells.append((self.tr("income_count", "Records"), str(sa["records"] + (d["stats_b"]["records"] if comparing else 0))))
        row = [[Paragraph(txt(lbl), self.st_label), Paragraph(txt(val), self.st_value)] for lbl, val in cells]
        table = Table([self.row(row)], colWidths=[WIDTH / 4] * 4)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), CARD), ("LINEAFTER", (0, 0), (-2, -1), 3, colors.white),
            ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ("LINEABOVE", (self.col(0, 4), 0), (self.col(0, 4), 0), 2.5, ACCENT),
        ]))
        return table

    def _delta(self, style, r, n, a, b):
        if a != b:
            for c in (4, 5) if n == 6 else (3, 4):
                style.append(("TEXTCOLOR", (self.col(c, n), r), (self.col(c, n), r), UP if b > a else DOWN))

    def sources(self, d, labels):
        comparing = d["grand"]["total_b"] is not None
        total = d["stats_a"]["total"] or 0
        groups = {g["source"]: g for g in d["groups"]}
        head = self._head(["", self.tr("income_source", "Source")], labels, comparing)
        n = len(head)
        rows, style = [self.row([txt(h) for h in head])], self.base_style(n, 2)
        for i, s in enumerate(d["sources"], start=1):
            g = groups.get(s["id"], {"amount_a": 0, "amount_b": 0, "count_a": 0})
            a, b = g["amount_a"], g["amount_b"]
            vals = [money(a), money(b), money(b - a), pct(a, b)] if comparing else \
                [str(g["count_a"]), money(a), f"{(a / total * 100) if total else 0:.1f}%"]
            rows.append(self.row(["", txt(income_source_label(self.t, s["id"]))] + vals))
            style.append(("BACKGROUND", (self.col(0, n), i), (self.col(0, n), i), colors.HexColor(SOURCE_COLORS[s["id"]])))
            if comparing:
                self._delta(style, i, n, a, b)
        ws = [0.45 * cm, 5.35 * cm] + ([3.2 * cm, 3.2 * cm, 3.2 * cm, 2.4 * cm] if comparing else [2.6 * cm, 5.4 * cm, 4 * cm])
        table = Table(rows, colWidths=self.widths(ws), repeatRows=1)
        table.setStyle(TableStyle(style))
        return table

    def breakdown(self, d, labels):
        comparing = d["grand"]["total_b"] is not None
        head = self._head([self.tr("income_item", "Item")], labels, comparing)
        n, total = len(head), d["stats_a"]["total"] or 0
        rows, style = [self.row([txt(h) for h in head])], self.base_style(n, 1)

        def vals(a, b, ca):
            if comparing:
                return [money(a), money(b), money(b - a), pct(a, b)]
            return [str(ca), money(a), f"{(a / total * 100) if total else 0:.1f}%"]

        def add(label, a, b, ca, kind):
            rows.append(self.row([txt(label)] + vals(a, b, ca)))
            r = len(rows) - 1
            if kind == "sub":
                style.extend([("BACKGROUND", (0, r), (-1, r), SUB_BG), ("FONTNAME", (0, r), (-1, r), self.bold), ("TEXTCOLOR", (0, r), (-1, r), MUTED)])
            else:
                pad = "RIGHTPADDING" if self.rtl else "LEFTPADDING"
                style.append((pad, (self.col(0, n), r), (self.col(0, n), r), 18))
            if comparing:
                self._delta(style, r, n, a, b)

        for g in d["groups"]:
            label = income_source_label(self.t, g["source"])
            # Spanned row: the label lives in the first physical cell, aligned to the reading side.
            rows.append([txt(label)] + [""] * (n - 1))
            r = len(rows) - 1
            style.extend([("BACKGROUND", (0, r), (-1, r), tint(SOURCE_COLORS[g["source"]])), ("FONTNAME", (0, r), (-1, r), self.bold),
                          ("SPAN", (0, r), (-1, r)), ("ALIGN", (0, r), (-1, r), self.text_align)])
            for it in g["items"]:
                add(income_item_label(self.t, g["source"], it["key"]), it["amount_a"], it["amount_b"], it["count_a"], "item")
            add(f"{self.tr('income_subtotal', 'Subtotal')} — {label}", g["amount_a"], g["amount_b"], g["count_a"], "sub")
        ga, gb = d["grand"]["total_a"], d["grand"]["total_b"] or 0
        rows.append(self.row([txt(self.tr("income_grand", "Total income"))] + vals(ga, gb, d["stats_a"]["records"])))
        style.extend([("BACKGROUND", (0, -1), (-1, -1), NAVY), ("TEXTCOLOR", (0, -1), (-1, -1), colors.white),
                      ("FONTNAME", (0, -1), (-1, -1), self.bold), ("FONTSIZE", (0, -1), (-1, -1), 10)])
        ws = [6.6 * cm, 3.2 * cm, 3.2 * cm, 2.8 * cm, 2 * cm] if comparing else [8.8 * cm, 2.4 * cm, 4 * cm, 2.6 * cm]
        table = Table(rows, colWidths=self.widths(ws), repeatRows=1)
        table.setStyle(TableStyle(style))
        return table
