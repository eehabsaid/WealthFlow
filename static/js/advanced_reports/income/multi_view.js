"use strict";

// ── Income Analytics — Multi-Year mode: year-by-year table and charts ──

const INCOME_TREND_YEARS = 6; // the trend chart stays readable: only the latest years get a line

function _incomeFmtInt(v) {
  return Number(v || 0).toLocaleString(_incomeLocale(), { maximumFractionDigits: 0 });
}

function _incomeRenderTableMulti(D) {
  const ser = D.series;
  const n = ser.length;
  const cells = (amts, neg) =>
    amts
      .map(
        (v) =>
          `<td class="num${neg && v < 0 ? " income-neg" : ""}" title="${_incomeFmt(v)}">${_incomeFmtInt(v)}</td>`
      )
      .join("");
  const th = ser
    .map(
      (s, i) =>
        `<th class="num"><span class="income-ydot" style="background:${_incomeYearColor(i)}"></span>${s.year}</th>`
    )
    .join("");
  let body = "";
  (D.groups || []).forEach((g) => {
    const s = (D.sources || []).find((x) => x.id === g.source);
    const recs = g.counts.reduce((a, c) => a + c, 0);
    body +=
      `<tr class="income-grp collapsed" data-g="${g.source}"><td><span class="income-caret">▾</span>` +
      `<span class="income-dot" style="display:inline-block;background:${s ? s.color : ""};margin-inline-end:8px"></span>` +
      `${_incomeSourceLabel(g.source)}<span class="income-badge">${recs}</span></td><td colspan="${n}"></td></tr>`;
    g.items.forEach((it) => {
      body +=
        `<tr class="income-item" style="display:none" data-g="${g.source}" data-k="${wfEsc(it.key)}">` +
        `<td>${wfEsc(_incomeItemLabel(g.source, it.key))}</td>${cells(it.amounts)}</tr>`;
    });
    body += `<tr class="income-sub" data-g="${g.source}"><td>${t("income_subtotal", "Subtotal")} — ${_incomeSourceLabel(g.source)}</td>${cells(g.amounts)}</tr>`;
  });
  const foot = (label, key, hint) =>
    `<tr class="income-grand"><td title="${wfEsc(hint || "")}">${label}</td>${cells(
      ser.map((s) => s[key]),
      true
    )}</tr>`;
  body +=
    foot(t("income_grand", "Total income"), "total") +
    foot(t("income_net_result", "Net result"), "net") +
    foot(t("income_total_saving", "Total saving"), "saving", t("income_total_saving_hint", ""));
  return (
    `<div class="income-card income-tbl-card"><div class="income-tbl-head">` +
    `<div class="income-ch-title" style="margin:0">${t("income_breakdown", "Detailed breakdown")}</div>` +
    `<span class="income-ks" style="margin:0">${ser[n - 1].year} → ${ser[0].year}</span></div>` +
    `<div class="income-tbl-wrap"><table class="income-tbl-multi"><thead><tr><th>${t("income_item", "Item")}</th>${th}</tr></thead>` +
    `<tbody>${body}</tbody></table></div></div>`
  );
}

function _incomeChartsShellMulti() {
  const cur = wfEsc(window.baseCurrencyCode ? baseCurrencyCode() : "");
  const many = ((window._incomeData || {}).series || []).length > INCOME_TREND_YEARS;
  const trend =
    t("income_trend_years", "Month-by-month trend by year") +
    (many
      ? ` (${t("income_latest_note", "latest {n} years only").replace("{n}", INCOME_TREND_YEARS)})`
      : "");
  const card = (id, title) =>
    `<div class="income-card"><div class="income-ch-title"><span class="income-ch-name">${title}</span><span>${cur}</span></div>` +
    `<div class="income-ch"><canvas id="${id}"></canvas></div></div>`;
  return (
    `<div class="income-charts">${card("incomeC1", trend)}` +
    `${card("incomeC2", t("income_cmp_years", "Years by source"))}</div>` +
    `<div class="income-charts income-charts-one">${card("incomeC3", t("income_result_title", "Income, expenses and net result"))}</div>`
  );
}

function _incomeDrawMulti(D, c1, c2) {
  const S = window._incomeState;
  const tc = _incomeThemeColors();
  const ser = D.series;
  const asc = ser.slice().reverse();
  const months = S.months.length ? S.months : Array.from({ length: 12 }, (_, i) => i + 1);
  window._incomeCharts.push(
    new Chart(c1, {
      type: "line",
      data: {
        labels: months.map((m) => _incomeMonthName(m, "short")),
        datasets: ser.slice(0, INCOME_TREND_YEARS).map((s, i) => ({
          label: String(s.year),
          data: months.map((m) => s.by_month[m] || 0),
          borderColor: _incomeYearColor(i),
          backgroundColor: _incomeYearColor(i),
          tension: 0.35,
          pointRadius: 2.5,
          borderWidth: 2,
          fill: false,
        })),
      },
      options: _incomeChartBaseOpts(false, false),
    })
  );
  const srcs = _incomeActiveSources(D).filter((s) => s.id !== "expense"); // stacked income mix per year
  window._incomeCharts.push(
    new Chart(c2, {
      type: "bar",
      data: {
        labels: asc.map((s) => String(s.year)),
        datasets: srcs.map((src) => ({
          label: _incomeSourceLabel(src.id),
          data: asc.map((s) => (s.sources[src.id] || { amount: 0 }).amount),
          backgroundColor: src.color,
          borderRadius: 2,
          maxBarThickness: 34,
        })),
      },
      options: _incomeChartBaseOpts(true, false),
    })
  );
  const c3 = document.getElementById("incomeC3");
  if (!c3) return;
  const bar = (label, key, color) => ({
    label,
    data: asc.map((s) => s[key]),
    backgroundColor: color,
    borderRadius: 3,
    maxBarThickness: 26,
  });
  const opts = _incomeChartBaseOpts(false, false);
  opts.scales.y2 = {
    position: _incomeIsAr() ? "left" : "right",
    grid: { drawOnChartArea: false },
    ticks: { color: tc.tick, callback: (v) => _incomeFmt0(v) },
  };
  window._incomeCharts.push(
    new Chart(c3, {
      type: "bar",
      data: {
        labels: asc.map((s) => String(s.year)),
        datasets: [
          bar(t("income_total", "Total income"), "total", tc.up),
          bar(t("income_expenses_kpi", "Expenses"), "expense", "rgb(var(--pal-red-60))"),
          {
            type: "line",
            label: `${t("income_total_saving", "Total saving")} →`,
            data: asc.map((s) => s.saving),
            yAxisID: "y2",
            borderColor: tc.seriesA,
            backgroundColor: tc.seriesA,
            borderWidth: 2.5,
            tension: 0.3,
            pointRadius: 3,
          },
        ],
      },
      options: opts,
    })
  );
}
