import argparse
import os

from .content import SECTIONS
from .render_docx import render_docx
from .render_html import render_html
from .render_pdf import render_pdf


def main():
    parser = argparse.ArgumentParser(
        description="WealthFlow User Guide Generator (Arabic) — builds HTML, PDF, and/or DOCX."
    )
    parser.add_argument(
        "--formats",
        nargs="+",
        choices=["html", "pdf", "docx"],
        default=["html", "pdf", "docx"],
        help="Output formats to build (default: all three).",
    )
    parser.add_argument(
        "--out",
        default=None,
        help="Output directory (default: docs/).",
    )
    args = parser.parse_args()

    base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    out_dir = os.path.normpath(args.out or os.path.join(base, "docs"))
    html_path = os.path.join(out_dir, "user_guide_ar.html")
    pdf_path = os.path.join(out_dir, "user_guide_ar.pdf")
    docx_path = os.path.join(out_dir, "user_guide_ar.docx")

    print("WealthFlow User Guide Generator (Arabic)")
    print(f"Sections: {len(SECTIONS)}")
    print(f"  Sysadmin-only: {sum(1 for s in SECTIONS if s['sysadmin_only'])}")
    print(f"  Formats: {', '.join(args.formats)}")
    print()

    # PDF depends on the HTML file, so always render HTML first when PDF is requested.
    if "html" in args.formats or "pdf" in args.formats:
        render_html(SECTIONS, html_path)
    if "pdf" in args.formats:
        render_pdf(html_path, pdf_path)
    if "docx" in args.formats:
        render_docx(SECTIONS, docx_path)

    print()
    print("Done.")


if __name__ == "__main__":
    main()
