"use strict";

// ── Income Analytics — Multi-Year mode + expense helpers (year chips, hero lines, table, charts) ──

const INCOME_YEAR_COLORS = [
  "#5aa2ff",
  "#ffb86b",
  "#34d399",
  "#c084fc",
  "#f472b6",
  "#22d3ee",
  "#fbbf24",
  "#a3e635",
  "#fb7185",
  "#94a3b8",
];

function _incomeYearColor(i) {
  return INCOME_YEAR_COLORS[i % INCOME_YEAR_COLORS.length];
}

function _incomeYearChips(D) {
  const order = (D.series || []).map((x) => x.year);
  const chips = (D.years_available || [])
    .map((y) => {
      const i = order.indexOf(y);
      const dot = i >= 0 ? _incomeYearColor(i) : "var(--border-color)";
      return (
        `<button class="income-chip ${i >= 0 ? "on" : ""}" data-y="${y}">` +
        `<span class="income-dot" style="background:${dot}"></span>${y}</button>`
      );
    })
    .join("");
  return (
    `<div class="income-fgroup"><span class="income-flabel" data-i18n="income_years">Years</span>` +
    `<div class="income-chips" id="incomeYearChips">${chips}</div></div>` +
    `<div class="income-fgroup"><span class="income-flabel">&nbsp;</span><div class="income-btnrow">` +
    `<button class="income-btn" id="incomeYAll" data-i18n="income_all_years">All years</button>` +
    `<button class="income-btn" id="incomeYLast3" data-i18n="income_last3">Last 3</button></div></div>`
  );
}

function _incomeBindYears() {
  const S = window._incomeState;
  const D = window._incomeData;
  document.querySelectorAll("#incomeYearChips .income-chip").forEach((b) => {
    b.onclick = () => {
      const y = parseInt(b.dataset.y, 10);
      const cur = (D.series || []).map((x) => x.year);
      const list = cur.includes(y) ? cur.filter((x) => x !== y) : [...cur, y];
      S.years = list.length ? list.sort((a, c) => c - a) : [y];
      _incomeRefresh();
    };
  });
  const all = document.getElementById("incomeYAll");
  if (all)
    all.onclick = () => {
      S.years = [];
      _incomeRefresh();
    };
  const last3 = document.getElementById("incomeYLast3");
  if (last3)
    last3.onclick = () => {
      S.years = (D.years_available || []).slice(0, 3);
      _incomeRefresh();
    };
}

// Expenses + net under the hero total (A, B and — in Multi-Year — every other selected year).
function _incomeHeroExtra(D) {
  const x = (s) =>
    `${t("income_expenses_kpi", "Expenses")} ${_incomeFmt(s.expense)} · ` +
    `${t("income_net_result", "Net result")} ${_incomeFmt(s.net)}`;
  const P = D.periods;
  let h = `<div class="income-ks">${x(D.stats_a)}</div>`;
  if (P[1])
    h += `<div class="income-ks"><span class="income-pb">${wfEsc(_incomePeriodLabel(P[1]))}</span>: ${x(D.stats_b)}</div>`;
  (D.series || []).slice(2).forEach((s, i) => {
    h += `<div class="income-ks"><span style="color:${_incomeYearColor(i + 2)}">${s.year}</span>: ${_incomeFmt(s.total)} · ${x(s)}</div>`;
  });
  return h;
}

// Dashed expense lines (one per period) for the monthly charts; [] when expenses are filtered out.
function _incomeExpenseSets(D, months, periods) {
  if (!window._incomeState.sources.includes("expense")) return [];
  const label = _incomeSourceLabel("expense");
  return periods.map(([period, lab, color]) => ({
    type: "line",
    label: lab ? `${lab} · ${label}` : label,
    data: months.map((m) =>
      (D.records || [])
        .filter(
          (r) =>
            r.period === period && r.source === "expense" && parseInt(r.date.slice(5, 7), 10) === m
        )
        .reduce((a, r) => a + r.amount, 0)
    ),
    borderColor: color,
    backgroundColor: color,
    borderDash: [6, 4],
    tension: 0.35,
    pointRadius: 2,
    fill: false,
  }));
}
