"use strict";
// Fixed assets: table view (rows come from _fixedAssetRows in render.js).

function renderAssetTable(rows) {
  const body = rows
    .map(
      (r) => `
            <tr>
              <td class="fixed-assets-card-title">${wfEsc(r.name)}</td>
              <td><span class="type-badge" data-i18n="${r.typeKey}">${wfEsc(r.typeLabel)}</span></td>
              <td>${r.purity || "—"}</td>
              <td class="text-end">${r.weight === null ? "—" : fmt(r.weight)}</td>
              <td class="text-end">${fmt(r.purchase)}</td>
              <td class="text-end value-cell"><span class="amt-positive fw-bold">${fmt(r.current)}</span> ${assetChangeBadge(r.purchase, r.current)}</td>
              <td class="text-end">${fmtInt(r.count)}</td>
              <td class="actions-cell">${_assetActions(r)}</td>
            </tr>`
    )
    .join("");
  return `
    <div class="surface-panel surface-panel--flush">
      <div class="table-container">
        <table class="data-table assets-table">
          <thead>
            <tr>
              <th data-i18n="asset_name">Asset Name</th>
              <th data-i18n="asset_type">Asset Type</th>
              <th data-i18n="purity">Purity</th>
              <th class="text-end" data-i18n="total_weight">Total Weight</th>
              <th class="text-end" data-i18n="total_purchase_value">Total Purchase Value</th>
              <th class="text-end" data-i18n="current_market_value">Current Market Value</th>
              <th class="text-end" data-i18n="number_of_purchases">Number of Purchases</th>
              <th data-i18n="actions">Actions</th>
            </tr>
          </thead>
          <tbody>${body}</tbody>
        </table>
      </div>
    </div>`;
}
