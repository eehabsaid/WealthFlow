"use strict";
// Spending Intelligence — Monthly Trend bars. Split out of
// spending_intelligence_render.js (200-line rule). Script-global: the render
// file and the trend card call these across files by plain function name.

function _renderMonthlyTrendBars(payload, selectedCatId = "all") {
  const container = document.getElementById("si-monthly-trend-card-body");
  if (!container) return;

  const monthlyComparison = payload?.monthly_comparison || {};
  const months = monthlyComparison.months || [];
  const byCategory = monthlyComparison.by_category || {};

  let barsData = [];
  if (selectedCatId === "all") {
    barsData = months;
  } else {
    const catMonths = byCategory[selectedCatId] || [];
    const catMonthMap = {};
    catMonths.forEach((m) => {
      catMonthMap[`${m.year}-${m.month}`] = m;
    });

    barsData = months.map((m) => {
      const match = catMonthMap[`${m.year}-${m.month}`];
      return {
        year: m.year,
        month: m.month,
        total_base: match ? match.total_base : 0.0,
        count: match ? match.count : 0,
        partial: m.partial,
      };
    });
  }

  let html = "";

  if (monthlyComparison.insufficient_history) {
    html += `
      <div style="background:rgb(var(--pal-slate-64), 0.05); border:1px solid rgb(var(--pal-slate-64), 0.1); border-radius:8px; padding:16px; font-size:13px; color:var(--text-secondary); margin-bottom:32px; line-height:1.6; text-align:center;">
        <i class="bi bi-info-circle me-1" style="font-size:16px;"></i> <span data-i18n-key="spending_intelligence_insufficient_history" data-i18n-params='${JSON.stringify({ needed: payload?.insufficient_months_needed ?? "" })}'></span>
      </div>
    `;
  }

  if (barsData.length > 0) {
    const maxAmount = Math.max(...barsData.map((m) => m.total_base));

    let barsHtml = "";
    barsData.forEach((m, idx) => {
      const heightPct = maxAmount > 0 ? (m.total_base / maxAmount) * 100 : 0;
      const monthKey = `month_short_${m.month}`;
      const monthName =
        typeof t === "function"
          ? t(monthKey)
          : new Date(m.year, m.month - 1).toLocaleString(getNumberLocale(), { month: "short" });

      let diffHtml = "";
      // The running month is partial by definition: never compare it (or compare it
      // against) as if it were a full month.
      if (idx > 0 && !m.partial && !barsData[idx - 1].partial) {
        const prevAmount = barsData[idx - 1].total_base;
        if (prevAmount > 0) {
          const diffPct = ((m.total_base - prevAmount) / prevAmount) * 100.0;
          const isIncrease = diffPct > 0;
          const color = isIncrease ? "var(--bs-danger)" : "var(--bs-success)";
          const icon = isIncrease ? "▲" : "▼";
          diffHtml = `
            <div style="text-align:center;">
              <div style="font-size:12px; color:${color}; font-weight:700;" title="${_escapeHtml(t("spending_intelligence_change_from_previous_month"))}">${icon} ${faPct(Math.abs(diffPct))}</div>
              <div style="font-size:10px; color:rgb(var(--pal-slate-64), 0.7); margin-top:2px;" data-i18n="spending_intelligence_compared_prev"></div>
            </div>
          `;
        }
      }

      const partialBadge = m.partial
        ? ` <span class="badge bg-secondary-subtle text-secondary-emphasis" style="font-size:9px;" data-i18n="spending_intelligence_partial_month"></span>`
        : "";

      barsHtml += `
        <div class="d-flex flex-column align-items-center" style="width:100px;">
          <div style="min-height:50px; height:auto; display:flex; align-items:flex-end; justify-content:center;">
             ${diffHtml}
          </div>
          <div style="width:100%; height:160px; display:flex; align-items:flex-end; margin-top:8px; margin-bottom:16px;">
            <div style="width:100%; height:${heightPct}%; background:var(--bs-primary); border-radius:8px 8px 0 0; transition:height 0.6s cubic-bezier(0.4, 0, 0.2, 1);${m.partial ? " opacity:0.55;" : ""}"></div>
          </div>
          <div style="font-size:13px; font-weight:600; color:rgb(var(--pal-slate-64), 0.8); margin-bottom:4px; text-align:center;">${monthName} ${m.year}${partialBadge}</div>
          <div style="font-size:15px; font-weight:800; color:var(--text-primary); text-align:center; margin-bottom:2px;">${fmt(Number(m.total_base).toFixed(2))}</div>
          <div style="font-size:11px; color:rgb(var(--pal-slate-64), 0.6); text-align:center;">${m.count} <span data-i18n="spending_intelligence_tx"></span></div>
        </div>
      `;
    });

    html += `
      <div class="d-flex justify-content-center" style="gap:32px; overflow-x:auto; padding-bottom:8px; contain:inline-size; justify-content:safe center !important;">
        ${barsHtml}
      </div>
    `;
  } else {
    html += `
      <div style="text-align:center; padding:32px 0; color:var(--text-secondary); font-size:14px; line-height:1.6;" data-i18n="spending_intelligence_no_data"></div>
    `;
  }

  container.innerHTML = html;
  if (typeof applyTranslations === "function") applyTranslations();
}

window._renderMonthlyTrendBars = _renderMonthlyTrendBars;
