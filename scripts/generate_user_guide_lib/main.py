import os

from .content import SECTIONS
from .render_docx import render_docx
from .render_html import render_html


def main():
    base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    html_path = os.path.normpath(os.path.join(base, "docs", "user_guide.html"))
    docx_path = os.path.normpath(os.path.join(base, "docs", "user_guide.docx"))

    print("WealthFlow User Guide Generator")
    print(f"Sections: {len(SECTIONS)}")
    print(f"  Sysadmin-only: {sum(1 for s in SECTIONS if s['sysadmin_only'])}")
    print()

    render_html(SECTIONS, html_path)
    render_docx(SECTIONS, docx_path)

    print()
    print("Done. Both files generated from the same content model.")
