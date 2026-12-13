import os
from datetime import date

from .common import esc, kebab_id
from .html_doc import build


def _toc_html(sections: list) -> str:
    items = []
    for s in sections:
        sid = kebab_id(s["number"], s["title"])
        badge = (
            ' <span class="sysadmin-badge" aria-label="حصري لمدير النظام">⚠️</span>'
            if s["sysadmin_only"]
            else ""
        )
        items.append(
            f'<li class="toc-l{s["level"]}">'
            f'<a href="#{sid}" data-target="{sid}">{esc(s["title"])}{badge}</a>'
            f"</li>"
        )
    return "\n".join(items)


def _body_html(sections: list) -> str:
    parts = []
    for s in sections:
        sid = kebab_id(s["number"], s["title"])
        h_tag = f"h{s['level']}"
        badge_html = (
            '<p class="sysadmin-warning" role="note">⚠️ <strong>حصري لمدير النظام</strong> — '
            "هذا القسم مخصص لإداريي النظام فقط.</p>"
            if s["sysadmin_only"]
            else ""
        )
        purpose_html = (
            f'<p class="purpose">{esc(s["purpose"])}</p>' if s["purpose"] else ""
        )
        steps_html = ""
        if s["steps"]:
            lis = "\n".join(f"  <li>{esc(step)}</li>" for step in s["steps"])
            steps_html = f'<ol class="steps">\n{lis}\n</ol>'
        notes_html = ""
        if s["notes"]:
            lis = "\n".join(f"  <li>{esc(note)}</li>" for note in s["notes"])
            notes_html = f'<ul class="notes">\n{lis}\n</ul>'
        parts.append(f"""
<section id="{sid}" class="guide-section" aria-labelledby="{sid}-heading">
  <{h_tag} id="{sid}-heading" class="section-heading"><span class="sec-num">{esc(s["number"])}</span> {esc(s["title"])}</{h_tag}>
  {badge_html}
  {purpose_html}
  {steps_html}
  {notes_html}
</section>""")
    return "\n".join(parts)


def render_html(sections: list, out_path: str) -> None:
    today = date.today().isoformat()
    html_doc = build(_toc_html(sections), _body_html(sections), today)
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html_doc)
    print(f"  ✓ HTML → {out_path}")
