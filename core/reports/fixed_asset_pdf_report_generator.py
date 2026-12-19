import datetime
import io

from django.http import HttpResponse, JsonResponse
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Spacer

from ai.services.exports.arabic_digits import pdf_arabic_digits
from core.models import FixedAsset
from core.reports.fixed_asset_report_helpers import (
    PAGE_MARGIN,
    build_fixed_asset_pdf_story as _build_fixed_asset_pdf_story,
    fixed_asset_pdf_canvas_class as _fixed_asset_pdf_canvas_class,
    fixed_asset_pdf_header as _fixed_asset_pdf_header,
    fixed_asset_pdf_kpi_cards as _fixed_asset_pdf_kpi_cards,
    fixed_asset_pdf_paragraph as _fixed_asset_pdf_paragraph,
    fixed_asset_pdf_styles as _fixed_asset_pdf_styles,
    fixed_asset_report_context as _fixed_asset_report_context,
    fixed_asset_report_label as _fixed_asset_report_label,
)
from core.utils.date_formatter import format_date
from core.validators import _api_auth_required


class FixedAssetPdfReportGenerator(object):

    def get(self, request):
        auth_error = _api_auth_required(request)
        if auth_error:
            return auth_error
        try:
            context = _fixed_asset_report_context(request)
        except ValueError as exc:
            return JsonResponse({"error": str(exc)}, status=400)
        except FixedAsset.DoesNotExist:
            return JsonResponse({"error": "No fixed assets found"}, status=404)

        lang = context["lang"]
        t = context["t"]
        assets = context["assets"]
        scope = context["scope"]
        portfolio_snapshot = context.get("portfolio_snapshot") or {}

        from core.reports.pdf_font_utils import get_arabic_pdf_font

        font_name, font_name_bold = get_arabic_pdf_font()
        styles = _fixed_asset_pdf_styles(lang, font_name, font_name_bold)
        rtl = styles["rtl"]

        def label(key, default):
            return _fixed_asset_report_label(t, lang, key, default)

        base_title = label("fixed_assets_report_title", "Fixed Assets Report")
        asset_name = str(assets[0].name or "").strip()
        report_title = f"{base_title} - {asset_name}" if scope == "single" and asset_name else base_title
        generated_label = label("income_generated", "Generated")
        generated_date = format_date(datetime.date.today(), lang)
        meta_lines = []
        if scope == "portfolio":
            meta_lines.append(label("entire_portfolio", "Entire Portfolio"))
        meta_lines.append(f"{generated_label}: {generated_date}")

        hero_title = report_title if scope == "single" else base_title
        story = [
            _fixed_asset_pdf_header(hero_title, meta_lines, styles),
            Spacer(1, 0.4 * cm),
        ]

        if scope == "portfolio":
            summary_items = [
                (
                    label("total_fixed_assets_value", "Total Fixed Assets"),
                    f"{float(portfolio_snapshot.get('total_fixed_assets_value') or 0):,.2f}",
                ),
                (
                    label("net_worth", "Net Worth"),
                    f"{float(portfolio_snapshot.get('total_net_worth') or 0):,.2f}",
                ),
                (
                    label("net_worth_contribution", "Net Worth Contribution"),
                    f"{float(portfolio_snapshot.get('net_worth_contribution') or 0):,.2f}%",
                ),
            ]
            story.append(_fixed_asset_pdf_paragraph(label("portfolio_distribution", "Portfolio Distribution"), styles["section"]))
            story.append(_fixed_asset_pdf_kpi_cards(summary_items, styles, rtl))
            story.append(Spacer(1, 0.2 * cm))

        for index, asset in enumerate(assets):
            if index:
                story.append(Spacer(1, 0.35 * cm))
            story.extend(_build_fixed_asset_pdf_story(asset, lang, t, styles))

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=PAGE_MARGIN,
            leftMargin=PAGE_MARGIN,
            topMargin=PAGE_MARGIN,
            bottomMargin=PAGE_MARGIN,
            title=report_title,
            author="WealthFlow",
        )
        canvasmaker = _fixed_asset_pdf_canvas_class(lang, font_name, font_name_bold, base_title, t)
        with pdf_arabic_digits(lang):
            doc.build(story, canvasmaker=canvasmaker)
        pdf_bytes = buffer.getvalue()
        buffer.close()

        filename = (
            f"fixed_asset_{assets[0].id}_report.pdf"
            if scope == "single"
            else "fixed_assets_portfolio_report.pdf"
        )
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response
