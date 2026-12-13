import os


def render_pdf(html_path: str, out_path: str) -> None:
    from playwright.sync_api import sync_playwright

    abs_html = os.path.abspath(html_path)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.goto(f"file:///{abs_html.replace(os.sep, '/')}", wait_until="networkidle")
        page.pdf(
            path=out_path,
            format="A4",
            print_background=True,
            margin={"top": "12mm", "bottom": "12mm", "left": "12mm", "right": "12mm"},
        )
        browser.close()
    print(f"  ✓ PDF  → {out_path}")


# ─────────────────────────────────────────────────────────────────────────────
# DOCX RENDERER (python-docx, Arabic RTL)
# ─────────────────────────────────────────────────────────────────────────────
