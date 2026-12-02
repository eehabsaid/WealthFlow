"use strict";

// ── Income Analytics — Multi-Year mode: year-by-year table and charts ──

function _incomeRenderTableMulti(D) {
  const ser = D.series;
  const cols = ser.map((s, i) => i).reverse(); // oldest → newest
  const n = ser.length;
  const last = n - 1;
  const th = cols
    .map((i) => `<th class="num" style="color:${_incomeYearColor(i)}">${ser[i].year}</th>`)
    .join("");
  const head =
    `<tr><th>${t("income_item", "Item")}</th>${th}` +
    `<th class="num" colspan="2">${t("income_first_last", "First → last")}</th></tr>`;
  const cells = (amts) =>
    cols.map((i) => `<td class="num">${_incomeFmt(amts[i])}</td>`).join("") +
    _incomeDCells(amts[last], amts[0]);
  let body = "";
  (D.groups || []).forEach((g) => {
    const s = (D.sources || []).find((x) => x.id === g.source);
    body +=
      `<tr class="income-grp" data-g="${g.source}"><td colspan="${n + 3}"><span class="income-caret">▾</span>` +
      `<span class="income-dot" style="display:inline-block;width:9px;height:9px;border-radius:50%;background:${s ? s.color : ""};margin-inline-end:8px"></span>` +
      `${_incomeSourceLabel(g.source)}<span class="income-badge">${g.counts.reduce((a, c) => a + c, 0)} ${t("income_records", "records")}</span></td></tr>`;
    g.items.forEach((it) => {
      body += `<tr class="income-item" data-g="${g.source}" data-k="${wfEsc(it.key)}"><td>${wfEsc(_incomeItemLabel(g.source, it.key))}</td>${cells(it.amounts)}</tr>`;
    });
    body += `<tr class="income-sub" data-g="${g.source}"><td>${t("income_subtotal", "Subtotal")} — ${_incomeSourceLabel(g.source)}</td>${cells(g.amounts)}</tr>`;
  });
  const foot = (label, key) =>
    `<tr class="income-grand"><td>${label}</td>${cells(ser.map((s) => s[key]))}</tr>`;
  body +=
    foot(t("income_grand", "Total income"), "total") +
    foot(t("income_net_result", "Net result"), "net");
  return (
    `<div class="income-card income-tbl-card"><div class="income-tbl-head">` +
    `<div class="income-ch-title" style="margin:0">${t("income_breakdown", "Detailed breakdown")}</div>` +
    `<span class="income-ks" style="margin:0">${ser[last].year} → ${ser[0].year}</span></div>` +
    `<div class="income-tbl-wrap"><table><thead>${head}</thead><tbody>${body}</tbody></table></div></div>`
  );
}

function _incomeChartsShellMulti() {
  const cur = wfEsc(window.baseCurrencyCode ? baseCurrencyCode() : "");
  const card = (id, title) =>
    `<div class="income-card"><div class="income-ch-title">${title}<span>${cur}</span></div>` +
    `<div class="income-ch"><canvas id="${id}"></canvas></div></div>`;
  return (
    `<div class="income-charts">${card("incomeC1", t("income_trend_years", "Month-by-month trend by year"))}` +
    `${card("incomeC2", t("income_cmp_years", "Years by source"))}</div>` +
    `<div class="income-charts" style="grid-template-columns:1fr">${card("incomeC3", t("income_result_title", "Income, expenses and net result"))}</div>`
  );
}

function _incomeDrawMulti(D, c1, c2) {
  const S = window._incomeState;
  const tc = _incomeThemeColors();
  const ser = D.series;
  const months = S.months.length ? S.months : Array.from({ length: 12 }, (_, i) => i + 1);
  const col = (i) => _incomeYearColor(i);
  window._incomeCharts.push(
    new Chart(c1, {
      type: "line",
      data: {
        labels: months.map((m) => _incomeMonthName(m, "short")),
        datasets: ser.map((s, i) => ({
          label: String(s.year),
          data: months.map((m) => s.by_month[m] || 0),
          borderColor: col(i),
          backgroundColor: col(i),
          tension: 0.35,
          pointRadius: 3,
          fill: false,
        })),
      },
      options: _incomeChartBaseOpts(false, false),
    })
  );
  const active = _incomeActiveSources(D);
  window._incomeCharts.push(
    new Chart(c2, {
      type: "bar",
      data: {
        labels: active.map((s) => _incomeSourceLabel(s.id)),
        datasets: ser.map((s, i) => ({
          label: String(s.year),
          data: active.map((a) => (_incomeGroup(D, a.id).amounts || [])[i] || 0),
          backgroundColor: col(i),
          borderRadius: 4,
          maxBarThickness: 28,
        })),
      },
      options: _incomeChartBaseOpts(false, false),
    })
  );
  const c3 = document.getElementById("incomeC3");
  if (!c3) return;
  const asc = ser.slice().reverse();
  const line = (label, key, color) => ({
    type: "line",
    label,
    data: asc.map((s) => s[key]),
    borderColor: color,
    backgroundColor: color,
    tension: 0.3,
    pointRadius: 4,
  });
  window._incomeCharts.push(
    new Chart(c3, {
      type: "bar",
      data: {
        labels: asc.map((s) => String(s.year)),
        datasets: [
          {
            label: t("income_total", "Total income"),
            data: asc.map((s) => s.total),
            backgroundColor: tc.up,
            borderRadius: 4,
            maxBarThickness: 40,
          },
          {
            label: t("income_expenses_kpi", "Expenses"),
            data: asc.map((s) => s.expense),
            backgroundColor: "#ef4444",
            borderRadius: 4,
            maxBarThickness: 40,
          },
          line(t("income_net_result", "Net result"), "net", tc.seriesA),
        ],
      },
      options: _incomeChartBaseOpts(false, false),
    })
  );
}
