"use strict";

// ── Income Analytics — Multi-Year mode + expense helpers (year chips, hero lines, table, charts) ──

// One distinct colour per selected year: the first two match Period A / B, the rest spread around the colour wheel.
function _incomeYearColor(i) {
  if (i === 0) return "rgb(var(--pal-blue-68))";
  if (i === 1) return "rgb(var(--pal-orange-71))";
  return `hsl(${Math.round((i * 137.5 + 40) % 360)} 68% 58%)`;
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
    `<div class="income-fgroup income-years-group"><div class="income-years-head">` +
    `<span class="income-flabel"><span data-i18n="income_years">Years</span> · ${order.length}</span>` +
    `<span class="income-years-actions">` +
    `<button class="income-btn income-btn-sm" id="incomeYAll" data-i18n="income_all_years">All years</button>` +
    `<button class="income-btn income-btn-sm" id="incomeYLast3" data-i18n="income_last3">Last 3</button></span></div>` +
    `<div class="income-chips income-year-chips" id="incomeYearChips">${chips}</div></div>`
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

// Expenses, net result and total saving under the hero total (period A, plus period B when comparing).
function _incomeHeroStats(D) {
  const P = D.periods;
  const cell = (label, key, hint) => {
    const a = D.stats_a[key];
    const b = P[1]
      ? `<small>${wfEsc(_incomePeriodLabel(P[1]))}: ${_incomeFmt(D.stats_b[key])}</small>`
      : "";
    return (
      `<div class="income-hero-stat"${hint ? ` title="${wfEsc(hint)}"` : ""}><span>${label}</span>` +
      `<b class="${a < 0 ? "income-neg" : ""}">${_incomeFmt(a)}</b>${b}</div>`
    );
  };
  return (
    `<div class="income-hero-stats">${cell(t("income_expenses_kpi", "Expenses"), "expense")}` +
    `${cell(t("income_net_result", "Net result"), "net")}` +
    `${cell(t("income_total_saving", "Total saving"), "saving", t("income_total_saving_hint", ""))}</div>`
  );
}

// Net result + total saving rows under "Total income" in the Off / Year vs Year / Month vs Month table.
function _incomeResultRows(D, cmp) {
  const row = (label, key, hint) => {
    const a = D.stats_a[key];
    const cls = (v) => (v < 0 ? " income-neg" : "");
    const cells = cmp
      ? `<td class="num${cls(a)}">${_incomeFmt(a)}</td><td class="num${cls(D.stats_b[key])}">${_incomeFmt(D.stats_b[key])}</td>${_incomeDCells(a, D.stats_b[key])}`
      : `<td class="num"></td><td class="num${cls(a)}">${_incomeFmt(a)}</td><td class="num"></td>`;
    return `<tr class="income-grand income-result"><td title="${wfEsc(hint || "")}">${label}</td>${cells}</tr>`;
  };
  return (
    row(t("income_net_result", "Net result"), "net") +
    row(t("income_total_saving", "Total saving"), "saving", t("income_total_saving_hint", ""))
  );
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
