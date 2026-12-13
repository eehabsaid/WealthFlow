"use strict";

// balance/allocation.js — Allocation & Portfolio tab renderer
// Renders: Asset Allocation bars
// Called by index.js with pre-fetched data. Zero API calls here.
// ════════════════════════════════════════════════════════════════════════════

function renderBalanceAllocation(data) {
  const pane = document.getElementById("bal-pane-allocation");
  if (!pane) return;

  const { cashAllocationValue, allocationValues, goldValue } = data;
  const grossAssets = Object.values(allocationValues).reduce((sum, value) => sum + value, 0);

  pane.innerHTML = `
        <div class="kpi-card mb-4">
            <div class="kpi-label" data-i18n="asset_allocation">Asset Allocation</div>
            ${renderAllocationBar("type_cash", cashAllocationValue, grossAssets)}
            ${renderAllocationBar("bank_certificates", allocationValues.bank_certificates || 0, grossAssets)}
            ${renderAllocationBar("type_gold", allocationValues.type_gold || goldValue, grossAssets)}
            ${renderAllocationBar("type_real_estate", allocationValues.type_real_estate || 0, grossAssets)}
            ${renderAllocationBar("type_vehicles", allocationValues.type_vehicles || 0, grossAssets)}
            ${renderAllocationBar("type_other_assets", allocationValues.type_other_assets || 0, grossAssets)}
        </div>
    `;
}
