"""Read-only inspection of what is on screen. Nothing here clicks or changes data."""

import json
from pathlib import Path

LOCALES = Path(__file__).resolve().parents[2] / "static" / "i18n"

_SCREEN_JS = """() => {
  const out = [];
  const shown = (e) => { const s = getComputedStyle(e), r = e.getBoundingClientRect();
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const extra = document.documentElement.scrollWidth - document.documentElement.clientWidth;
  if (extra > 2) out.push(`page scrolls sideways by ${extra}px`);
  const scope = document.querySelector('.modal.show') || document.querySelector('#main-content');
  if (!scope) return ['no content area'];
  const text = scope.innerText || '';
  if (!text.trim()) out.push('screen is empty');
  for (const bad of ['[object Object]', 'undefined', 'NaN', 'Invalid Date']) {
    const hit = text.split('\\n').find((l) => new RegExp('(^|[^A-Za-z_])' + bad.replace(/[[\\]]/g, '\\\\$&') + '($|[^A-Za-z_])').test(l));
    if (hit) out.push(`shows "${bad}": ${hit.trim().slice(0, 80)}`);
  }
  if (document.querySelector('#main-content .spinner-overlay')) out.push('still loading');
  for (const el of scope.querySelectorAll('[data-i18n]')) {
    if (shown(el) && el.innerText.trim() === el.dataset.i18n && el.dataset.i18n.includes('_'))
      out.push(`raw translation key: ${el.dataset.i18n}`);
  }
  for (const b of scope.querySelectorAll('button, a.btn')) {
    if (shown(b) && !b.innerText.trim() && !b.title && !b.getAttribute('aria-label'))
      out.push(`button without a name: ${(b.getAttribute('onclick') || b.className).slice(0, 60)}`);
  }
  const rgb = (c) => { const n = (c.match(/[\\d.]+/g) || []).map(Number);
    return c.startsWith('color(srgb') ? n.map((v, i) => (i < 3 ? v * 255 : v)) : n; };
  const lum = ([r, g, b]) => [r, g, b].map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; })
    .reduce((sum, v, i) => sum + v * [0.2126, 0.7152, 0.0722][i], 0);
  const backdrop = (e) => { for (; e; e = e.parentElement) { const s = getComputedStyle(e); if (s.backgroundImage !== 'none') return null;
    const c = rgb(s.backgroundColor); if (c.length === 3 || c[3] > 0.9) return c; if (c[3] > 0.05) return null; } return null; };
  for (const el of scope.querySelectorAll('*')) {
    const own = [...el.childNodes].some((n) => n.nodeType === 3 && /\\p{L}|\\d/u.test(n.textContent));
    if (!own || !shown(el) || el.closest('[disabled], option, .leaflet-container')) continue;
    const fg = rgb(getComputedStyle(el).color), bg = backdrop(el);
    if (!bg || (fg.length > 3 && fg[3] < 0.2)) continue;
    const [hi, lo] = [lum(fg), lum(bg)].sort((a, b) => b - a);
    if ((hi + 0.05) / (lo + 0.05) < 1.6) out.push(`unreadable text (same colour as background): ${el.innerText.trim().slice(0, 50)}`);
  }
  return [...new Set(out)].slice(0, 12);
}"""


def screen_problems(page):
    return page.evaluate(_SCREEN_JS)


def active_menu_routes(page):
    return page.evaluate("() => [...document.querySelectorAll('#sidebar .nav-item.active')].map((e) => e.dataset.route)")


def direction(page):
    return page.evaluate("() => getComputedStyle(document.body).direction")


_UNTRANSLATED_JS = """(english) => {
  const scope = document.querySelector('.modal.show') || document.querySelector('#app');
  const found = [];
  for (const el of scope.querySelectorAll('button, th, label, h1, h2, h3, h4, h5, h6, option, [data-i18n]')) {
    if (!el.getClientRects().length) continue;  // option text is stored user data, not a UI string
    const text = (el.textContent || '').trim();
    if (english.includes(text)) {
      const where = el.closest("[id]")?.id || el.closest("[class]")?.className?.toString().split(" ")[0] || el.tagName;
      found.push(`still in English: ${text.slice(0, 60)} (in ${where})`);
    }
  }
  return [...new Set(found)].slice(0, 12);
}"""


def _locale(code):
    return json.loads((LOCALES / f"{code}.json").read_text(encoding="utf-8"))


def untranslated(page, code):
    """English UI phrases still visible although ``code`` has its own wording for them."""
    english, other = _locale("en"), _locale(code)
    translated = {v for v in other.values() if isinstance(v, str)}
    phrases = [v for k, v in english.items()
               if isinstance(v, str) and " " in v and other.get(k, v) != v and v not in translated]
    return page.evaluate(_UNTRANSLATED_JS, phrases)
