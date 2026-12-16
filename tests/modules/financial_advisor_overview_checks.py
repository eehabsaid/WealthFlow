"""
Financial Advisor overview — KPI icon rendering + card fill-share checks.

Guards two regressions:
1. KPI icons must render a real glyph. The Gold card once used bi-coin-fill,
   which is not in the vendored bootstrap-icons CSS, so the icon was blank.
2. Advisor card heights must follow their content: no card may be mostly dead
   whitespace. The minimum fill share is a configurable advisor tunable
   (OVERVIEW_CARD_MIN_FILL_SHARE in advisor_config), not a hardcoded number.
"""

from core.services.financial_advisor import advisor_config

_ICONS_JS = """() => {
  const pane = document.querySelector('#financialAdvisorTabsContent .tab-pane.active');
  if (!pane) return {error: 'no active pane'};
  const icons = [...pane.querySelectorAll('.overview-kpi-icon-wrap i[class*="bi-"]')]
    .filter(el => el.offsetParent !== null);
  const blank = icons.filter(el => {
    const c = getComputedStyle(el, '::before').content;
    return !c || c === 'none' || c === '\"\"' || c === \"''\";
  }).map(el => el.className);
  return {total: icons.length, blank};
}"""

_FILL_JS = """(args) => {
  const pane = document.querySelector('#financialAdvisorTabsContent .tab-pane.active');
  if (!pane) return {error: 'no active pane'};
  const cards = [...pane.querySelectorAll('.overview-card')].filter(el => el.offsetParent !== null);
  const low = [];
  for (const card of cards) {
    const cs = getComputedStyle(card);
    const inner = card.clientHeight - parseFloat(cs.paddingTop || 0) - parseFloat(cs.paddingBottom || 0);
    if (inner <= 0) continue;
    const kids = [...card.children].filter(el => el.getBoundingClientRect().height > 0)
      .sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top);
    if (!kids.length) continue;
    let min = Infinity, max = -Infinity, maxGap = 0;
    for (const k of kids) {
      const r = k.getBoundingClientRect();
      min = Math.min(min, r.top);
      max = Math.max(max, r.bottom);
    }
    // One dead gap between two stacked blocks (e.g. content pinned top, footer
    // pinned bottom) is whitespace the span metric cannot see: measure it too.
    for (let i = 1; i < kids.length; i++) {
      const prev = kids[i - 1].getBoundingClientRect();
      maxGap = Math.max(maxGap, kids[i].getBoundingClientRect().top - prev.bottom);
    }
    const share = (max - min) / inner;
    const gapShare = maxGap / inner;
    if (share < args.minShare || gapShare > args.maxGapShare) {
      low.push({
        share: Math.round(share * 100) / 100,
        gap: Math.round(gapShare * 100) / 100,
        h: card.clientHeight,
      });
    }
  }
  return {cards: cards.length, low};
}"""


def run_overview_icon_and_fill_checks(context, reporter):
    min_share = float(advisor_config.get("OVERVIEW_CARD_MIN_FILL_SHARE"))
    max_gap_share = float(advisor_config.get("OVERVIEW_CARD_MAX_INTERNAL_GAP_SHARE"))
    icons = context.page.evaluate(_ICONS_JS)
    fill = context.page.evaluate(_FILL_JS, {"minShare": min_share, "maxGapShare": max_gap_share})
    problems = []
    if icons.get("error"):
        problems.append(icons["error"])
    elif not icons["total"]:
        problems.append("no KPI icons found in the overview pane")
    elif icons["blank"]:
        problems.append(f"blank KPI icon(s): {icons['blank']}")
    if fill.get("error"):
        problems.append(fill["error"])
    elif fill["low"]:
        problems.append(
            f"card(s) below fill share {min_share} or with internal gap > {max_gap_share}: {fill['low']}"
        )
    reporter.add_step(
        "Financial Advisor overview: KPI icons render + cards follow content",
        "Financial Advisor",
        "FAIL" if problems else "PASS",
        "; ".join(problems) or f"{icons.get('total', 0)} icons rendered, {fill.get('cards', 0)} cards >= {min_share} fill",
    )
