"""Verify downloaded generated files (PDF, Excel) use the signed-in user's theme export tokens."""

import re
from io import BytesIO

from openpyxl import load_workbook
from pypdf import PdfReader

from tests.core.themes import THEMES_DIR, theme_ids

_VAR = re.compile(r"^var\(\s*(--[\w-]+)\s*\)$")
_HEX = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
_DEFAULT_THEME = "dark"


def signed_in_theme_id(page):
    return page.evaluate("""async () => {
        const res = await fetch('/api/auth/profile/');
        if (!res.ok) return '';
        const data = await res.json();
        return (data.profile && data.profile.preferred_theme) || '';
    }""")


def _theme_tokens(theme_id):
    ids = theme_ids()
    tid = str(theme_id or "").lower()
    if tid not in ids:
        tid = _DEFAULT_THEME if _DEFAULT_THEME in ids else ids[0]
    declared = {}
    for path in sorted((THEMES_DIR / tid).glob("*.css")):
        text = path.read_text(encoding="utf-8")
        for name, value in re.findall(r"^\s*(--[\w-]+)\s*:\s*([^;]+);", text, re.M):
            declared[name] = value.strip()

    def resolve(value, depth=0):
        ref = _VAR.match(value)
        if ref and depth < 6 and ref.group(1) in declared:
            return resolve(declared[ref.group(1)], depth + 1)
        return value

    colors = {}
    for name, value in declared.items():
        if not name.startswith("--export-"):
            continue
        match = _HEX.match(resolve(value))
        if match:
            digits = match.group(1)
            if len(digits) == 3:
                digits = "".join(ch * 2 for ch in digits)
            colors[name[len("--export-"):]] = digits.upper()
    return tid, colors


def _pdf_problems(data, colors):
    found = set()
    for page in PdfReader(BytesIO(data)).pages:
        contents = page.get_contents()
        if contents is None:
            continue
        stream = contents.get_data().decode("latin-1")
        for r, g, b in re.findall(r"([\d.]+) ([\d.]+) ([\d.]+) (?:rg|RG)", stream):
            found.add("".join(f"{round(float(v) * 255):02X}" for v in (r, g, b)))
    tokens = ("brand", "accent", "ink", "border", "zebra")
    return [f"pdf missing {token}" for token in tokens if colors.get(token) not in found]


def _xlsx_problems(data, colors):
    workbook = load_workbook(BytesIO(data))
    problems = []
    for sheet in workbook.worksheets:
        header = sheet.cell(row=1, column=1)
        fill = header.fill.fgColor.rgb[-6:].upper() if header.fill and header.fill.fgColor.rgb else ""
        if fill != colors.get("brand"):
            problems.append(f"{sheet.title} header fill")
        font_color = header.font.color
        text = font_color.rgb[-6:].upper() if font_color is not None and isinstance(font_color.rgb, str) else ""
        if text != colors.get("on-brand"):
            problems.append(f"{sheet.title} header font")
    for title, token in (("Summary", "brand"), ("Sale", "accent")):
        if title not in workbook.sheetnames:
            continue
        tab = workbook[title].sheet_properties.tabColor
        rgb = tab.rgb[-6:].upper() if tab is not None and isinstance(tab.rgb, str) else ""
        if rgb != colors.get(token):
            problems.append(f"{title} tab colour")
    summary = workbook["Summary"] if "Summary" in workbook.sheetnames else workbook.worksheets[0]
    fills = set()
    for row in summary.iter_rows():
        for cell in row:
            if cell.fill and cell.fill.fill_type == "solid" and cell.fill.fgColor.rgb:
                fills.add(cell.fill.fgColor.rgb[-6:].upper())
    if colors.get("total-bg") not in fills:
        problems.append("Summary total row fill")
    return problems


def verify_export_theme(path, theme_id):
    tid, colors = _theme_tokens(theme_id)
    with open(path, "rb") as handle:
        data = handle.read()
    if path.lower().endswith(".pdf"):
        problems = _pdf_problems(data, colors)
    elif path.lower().endswith(".xlsx"):
        problems = _xlsx_problems(data, colors)
    else:
        raise AssertionError(f"Unsupported export file: {path}")
    if problems:
        raise AssertionError(f"{path} does not match theme {tid}: {', '.join(problems)}")
    return f"theme {tid}"
