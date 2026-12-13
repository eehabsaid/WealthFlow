import os
from datetime import date


def render_docx(sections: list, out_path: str) -> None:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, RGBColor

    doc = Document()

    # ── Header: title right-aligned ─────────────────────────────────────────
    section = doc.sections[0]
    header_p = section.header.paragraphs[0]
    header_p.text = "دليل مستخدم ويث فلو"
    header_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT

    # ── Footer: page number field, centred ──────────────────────────────────
    footer_p = section.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer_p.add_run("صفحة ")

    def _add_page_number(r):
        fldChar1 = OxmlElement("w:fldChar")
        fldChar1.set(qn("w:fldCharType"), "begin")
        instrText = OxmlElement("w:instrText")
        instrText.set(qn("xml:space"), "preserve")
        instrText.text = "PAGE"
        fldChar2 = OxmlElement("w:fldChar")
        fldChar2.set(qn("w:fldCharType"), "separate")
        fldChar3 = OxmlElement("w:fldChar")
        fldChar3.set(qn("w:fldCharType"), "end")
        r._r.append(fldChar1)
        r._r.append(instrText)
        r._r.append(fldChar2)
        r._r.append(fldChar3)

    _add_page_number(run)

    # ── Title heading ────────────────────────────────────────────────────────
    doc.add_heading("دليل مستخدم ويث فلو", level=0)
    p = doc.add_paragraph()
    p.add_run(f"أُنشئ في: {date.today().isoformat()}")
    doc.add_page_break()

    # ── Contents page (generated from the same SECTIONS list) ───────────────
    doc.add_heading("المحتويات", level=1)
    for s in sections:
        p_toc = doc.add_paragraph(f"{s['number']}  {s['title']}")
        p_toc.paragraph_format.left_indent = Inches(0.3 * (s["level"] - 1))
        if s["sysadmin_only"]:
            run_badge = p_toc.add_run("  ⚠️ حصري لمدير النظام")
            run_badge.font.color.rgb = RGBColor(0x99, 0x66, 0x00)
            run_badge.bold = True
    doc.add_page_break()

    # ── Body ─────────────────────────────────────────────────────────────────
    for s in sections:
        h_level = min(s["level"], 3)
        doc.add_heading(f"{s['number']} {s['title']}", level=h_level)

        if s["sysadmin_only"]:
            p_warn = doc.add_paragraph()
            run_warn = p_warn.add_run(
                "⚠️ حصري لمدير النظام — هذا القسم مخصص لإداريي النظام فقط."
            )
            run_warn.bold = True
            run_warn.font.color.rgb = RGBColor(0x99, 0x66, 0x00)

        if s["purpose"]:
            p = doc.add_paragraph()
            p.add_run("الغرض: ").bold = True
            p.add_run(s["purpose"])

        if s["steps"]:
            doc.add_paragraph("الخطوات:", style="Heading 3")
            for idx, step in enumerate(s["steps"], 1):
                doc.add_paragraph(f"{idx}. {step}", style="List Paragraph")

        if s["notes"]:
            doc.add_paragraph("ملاحظات:", style="Heading 3")
            for note in s["notes"]:
                doc.add_paragraph(note, style="List Bullet")

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    doc.save(out_path)
    print(f"  ✓ DOCX → {out_path}")


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────
