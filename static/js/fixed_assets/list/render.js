"use strict";
// Fixed assets list: shared model + Cards/Table switch. Table and card markup live in
// render_table.js / render_cards.js (all script-global). Asset saves are unchanged
// (they go through _sync_asset_renovations / _sync_asset_acquisition_costs / _sync_asset_furniture).

const FIXED_ASSETS_VIEW_KEY = "fixedAssetsView";

function _fixedAssetsView() {
  try {
    const saved = localStorage.getItem(FIXED_ASSETS_VIEW_KEY);
    if (saved) return saved === "cards" ? "cards" : "table";
    return window.innerWidth < 768 ? "cards" : "table";
  } catch (e) {
    return "table";
  }
}

function setFixedAssetsView(view) {
  try {
    localStorage.setItem(FIXED_ASSETS_VIEW_KEY, view);
  } catch (e) {
    /* storage unavailable: view stays for this render only */
  }
  renderFixedAssetsList(fixedAssetsState.assets);
}

// Value change vs cost, e.g. -7.5% / = at cost / +551%
function assetChangeBadge(purchase, current) {
  const cost = Number(purchase) || 0;
  const now = Number(current) || 0;
  if (cost <= 0) return "";
  const pct = ((now - cost) / cost) * 100;
  if (Math.abs(pct) < 0.05) {
    return `<span class="pct-badge pct-badge--flat" data-i18n="asset_at_cost">${t("asset_at_cost", "= at cost")}</span>`;
  }
  const digits = Math.abs(pct) >= 100 ? 0 : 1;
  const sign = pct > 0 ? "+" : "−";
  const cls = pct > 0 ? "up" : "down";
  const icon = pct > 0 ? "bi-arrow-up-right" : "bi-arrow-down-right";
  return `<span class="pct-badge pct-badge--${cls}"><i class="bi ${icon}"></i>${sign}${Math.abs(pct).toFixed(digits)}%</span>`;
}

function _fixedAssetRows(assets) {
  const all = normalizeFixedAssetsData(assets);
  const gold = all.filter((a) => isGoldAssetType(a.asset_type || a.type));
  const other = all.filter((a) => !isGoldAssetType(a.asset_type || a.type));

  const groups = {};
  gold.forEach((asset) => {
    const key = normalizeGoldPurity(asset?.gold_details?.purity || asset?.purity || "24k");
    const weight =
      (parseFloat(asset?.gold_details?.weight) || 0) *
      getGoldUnitFactor(asset?.gold_details?.unit || "gram");
    const g = (groups[key] = groups[key] || {
      purity_key: key,
      weight: 0,
      purchase: 0,
      current: 0,
      count: 0,
    });
    g.weight += weight;
    g.purchase += parseFloat(asset.purchase_price) || 0;
    g.current += parseFloat(asset.current_market_value) || 0;
    g.count += 1;
  });
  const rank = { "24k": 1, "22k": 2, "21k": 3, "18k": 4 };
  const rows = Object.values(groups)
    .sort((a, b) => (rank[a.purity_key] || 99) - (rank[b.purity_key] || 99))
    .map((g) => ({
      kind: "gold",
      purityKey: g.purity_key,
      name: t("type_gold", "Gold"),
      typeKey: "type_gold",
      typeLabel: t("type_gold", "Gold"),
      purity: g.purity_key.toUpperCase(),
      weight: g.weight,
      purchase: g.purchase,
      current: g.current,
      count: g.count,
    }));
  other.forEach((asset) => {
    const type = asset.asset_type || asset.type || FIXED_ASSET_TYPES.OTHER;
    rows.push({
      kind: "asset",
      id: asset.id,
      name: asset.name || "—",
      typeKey: fixedAssetTypeToI18nKey(type),
      typeLabel: type,
      purity: null,
      weight: null,
      purchase: parseFloat(asset.purchase_price) || 0,
      current: parseFloat(asset.current_market_value) || 0,
      count: 1,
    });
  });
  return rows;
}

function _assetActions(row) {
  const view =
    row.kind === "gold"
      ? `showGoldPurityGroupDetails('${row.purityKey}')`
      : `showFixedAssetDetails(${row.id})`;
  let html = `<button class="btn-icon" title="${t("view", "View")}" onclick="${view}"><i class="bi bi-eye"></i></button>`;
  if (row.kind === "asset") {
    html += `<button class="btn-icon" title="${t("edit", "Edit")}" onclick="showFixedAssetModal(${row.id})"><i class="bi bi-pencil"></i></button>`;
    html += `<button class="btn-icon del" title="${t("delete", "Delete")}" onclick="deleteFixedAsset(${row.id})"><i class="bi bi-trash"></i></button>`;
  }
  return `<div class="row-actions">${html}</div>`;
}

function _assetViewSwitch(view) {
  return `
    <div class="assets-toolbar">
      <div class="view-switch" role="group" aria-label="${t("view", "View")}">
        <button type="button" class="${view === "cards" ? "active" : ""}" onclick="setFixedAssetsView('cards')"><i class="bi bi-grid"></i> <span data-i18n="assets_view_cards">Cards</span></button>
        <button type="button" class="${view === "table" ? "active" : ""}" onclick="setFixedAssetsView('table')"><i class="bi bi-table"></i> <span data-i18n="assets_view_table">Table</span></button>
      </div>
    </div>`;
}

function renderFixedAssetsList(assets) {
  const container = document.getElementById("fixedAssetsContainer");
  if (!container) return;
  const rows = _fixedAssetRows(assets);

  if (rows.length === 0) {
    container.innerHTML = `
            <div class="text-center p-5 rounded-3 assets-empty">
                <div class="display-5 mb-3"><i class="bi bi-buildings"></i></div>
                <h4 class="mt-2 fixed-assets-empty-title" data-i18n="no_fixed_assets">No Fixed Assets Registered</h4>
                <p class="small mb-4 fixed-assets-muted" data-i18n="no_fixed_assets_desc">You haven't added any fixed assets or properties to your tracker portfolio yet.</p>
                <button class="btn btn-sm btn-primary-custom" onclick="showFixedAssetModal()">
                    <i class="bi bi-plus-lg"></i> <span data-i18n="add_first_asset">Register Your First Asset</span>
                </button>
            </div>`;
    if (typeof applyTranslations === "function") applyTranslations();
    return;
  }

  const view = _fixedAssetsView();
  container.innerHTML =
    _assetViewSwitch(view) + (view === "cards" ? renderAssetCards(rows) : renderAssetTable(rows));
  applyTranslations();
}
