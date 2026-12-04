"use strict";
// Valuation history rows management
// This file is part of the fixed_assets module. Do not edit directly.

function updateValuationSummary() {
  const summaryStrip = document.getElementById("valuationSummaryStrip");
  const badge = document.getElementById("valuation-count-badge");

  const rows = document.querySelectorAll(".valuation-row");
  const count = rows.length;

  if (badge) {
    badge.textContent = count > 0 ? `(${count})` : "";
  }

  let latestBase = 0;
  let latestDate = null;

  rows.forEach((row) => {
    const valDate = row.querySelector(".valuation-date").value;
    const valMarket = parseFloat(row.querySelector(".valuation-market-value").value) || 0;
    if (valDate) {
      if (!latestDate || valDate > latestDate) {
        latestDate = valDate;
        latestBase = valMarket;
      }
    }
  });

  const fmt = (n) =>
    Number(n || 0).toLocaleString(getNumberLocale(), {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });

  if (summaryStrip) {
    summaryStrip.innerHTML = `
      <div class="stat">
        <span class="stat-label" data-i18n="items">Items</span>
        <span class="stat-value">${count}</span>
      </div>
      <div class="stat">
        <span class="stat-label" data-i18n="latest_value">Latest Value</span>
        <span class="stat-value">${latestDate ? baseCurrencyCode() + " " + fmt(latestBase) : "-"}</span>
      </div>
    `;
    if (typeof applyTranslations === "function") {
      applyTranslations();
    }
  }
}

function addValuationRow(data = {}, expand = false) {
  const container = document.getElementById("valuationContainer");
  if (!container) return;

  const row = document.createElement("div");
  row.className = "valuation-row item-card card";

  const sourceVal = data.valuation_source || "Manual";
  const dateVal = data.valuation_date || "";
  const marketVal = data.market_value || "";
  const notesVal = data.notes || "";

  const fmt = (n) =>
    Number(n || 0).toLocaleString(getNumberLocale(), {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });
  const initialAmountPreview = marketVal
    ? `${baseCurrencyCode()} ${fmt(parseFloat(marketVal) || 0)}`
    : `${baseCurrencyCode()} 0.00`;

  row.innerHTML = `
    <div class="item-header card-header">
      <div class="item-header-left">
        <svg class="item-chevron" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M9 18l6-6-6-6"/></svg>
        <span class="item-category-badge" data-i18n="val_${sourceVal.toLowerCase()}">${sourceVal}</span>
        <span class="item-name-preview">${dateVal || t("unnamed_item", "(Unnamed item)")}</span>
      </div>
      <div class="item-header-right">
        <span class="item-amount-preview">${initialAmountPreview}</span>
        <button type="button" class="valuation-sync-btn btn btn-outline-primary btn-sm" title="${t("sync_now", "Sync Now")}" data-i18n-title="sync_now" style="display:none;" onclick="event.stopPropagation(); syncValuationRow(this);">
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M23 4v6h-6M1 20v-6h6M3.51 9a9 9 0 0114.36-3.36L23 10M1 14l5.13 4.36A9 9 0 0020.49 15"/></svg>
          <span data-i18n="sync_now">${t("sync_now", "Sync Now")}</span>
        </button>
        <button type="button" class="item-remove-btn" title="Remove" onclick="event.stopPropagation(); const r = this.closest('.valuation-row'); r.remove(); updateValuationSummary();">
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 6h18M8 6V4a2 2 0 012-2h4a2 2 0 012 2v2m3 0v14a2 2 0 01-2 2H7a2 2 0 01-2-2V6h14z"/></svg>
        </button>
      </div>
    </div>
    <div class="item-body card-body">
      <div class="field-grid">
        <div class="field">
          <label class="form-label small" data-i18n="date">Date</label>
          <input type="date" class="form-control valuation-date" value="${dateVal}">
        </div>
        <div class="field">
          <label class="form-label small" data-i18n="current_market_value">Market Value</label>
          <input type="number" step="0.01" class="form-control valuation-market-value" value="${marketVal}">
        </div>
        <div class="field span-2">
          <label class="form-label small" data-i18n="valuation_source">Valuation Source</label>
          <select class="form-select valuation-source">
            <option value="Manual" data-i18n="val_manual">Manual Input</option>
            <option value="Automatic" data-i18n="val_automatic">System Synced</option>
          </select>
        </div>
        <div class="field span-4">
          <label class="form-label small" data-i18n="notes">Notes</label>
          <textarea class="form-control valuation-notes" rows="2">${wfEsc(notesVal)}</textarea>
        </div>
      </div>
    </div>
  `;

  if (expand) {
    container.prepend(row);
    row.scrollIntoView({ behavior: "smooth", block: "nearest" });
  } else {
    container.appendChild(row);
  }

  row.querySelector(".valuation-source").value = sourceVal;
  updateValuationSyncButtonVisibility(row);

  // Event Listeners for Live Sync
  const dateInput = row.querySelector(".valuation-date");
  const datePreview = row.querySelector(".item-name-preview");
  dateInput.addEventListener("input", () => {
    datePreview.textContent = dateInput.value || t("unnamed_item", "(Unnamed item)");
    updateValuationSummary();
  });

  const sourceSelect = row.querySelector(".valuation-source");
  const sourceBadge = row.querySelector(".item-category-badge");
  sourceSelect.addEventListener("change", () => {
    const s = sourceSelect.value;
    sourceBadge.setAttribute("data-i18n", `val_${s.toLowerCase()}`);
    sourceBadge.textContent = s;
    updateValuationSyncButtonVisibility(row);
    if (typeof applyTranslations === "function") {
      applyTranslations();
    }
  });

  const marketInput = row.querySelector(".valuation-market-value");
  const amountPreview = row.querySelector(".item-amount-preview");
  marketInput.addEventListener("input", () => {
    amountPreview.textContent = `${baseCurrencyCode()} ${fmt(parseFloat(marketInput.value) || 0)}`;
    updateValuationSummary();
  });

  // Reusable card accordion init
  initCollapsibleCard(row, "#valuationContainer");

  // Initial expansion state
  const shouldExpand = expand;
  toggleCollapsibleCard(row, "#valuationContainer", shouldExpand);

  if (typeof applyTranslations === "function") {
    applyTranslations();
  }

  updateValuationSummary();
}
