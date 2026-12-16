"use strict";
// Settings > Categories tab: expense categories CRUD, moved out of the sidebar
// into Settings (the old #expense-categories hash redirects here permanently).
// The table/filter/modal logic lives in js/expenses/categories.js (globals);
// this renderer only places the pieces inside the settings tab body.

async function renderExpenseCategoriesSettings() {
  const host = document.getElementById("settingsContent");
  if (!host) return;
  host.innerHTML = loadingHTML
    ? loadingHTML()
    : '<div class="spinner-overlay"><div class="spinner-border text-primary"></div></div>';
  const res = await fetch("/api/expense-categories/");
  const data = await res.json();
  window._expCategories = data.categories || [];
  host.innerHTML = `
    <div class="expense-filters mb-3">
      <div style="position:relative;flex:1;min-width:180px">
        <i class="bi bi-search" style="position:absolute;inset-inline-start:10px;top:50%;transform:translateY(-50%);color:var(--text-muted)"></i>
        <input type="text" id="catSearch" class="form-control form-control-sm"
               placeholder="Search categories or subcategories..." data-i18n-placeholder="category_search_placeholder"
               style="padding-inline-start:32px" oninput="applyCategoryFilters()">
      </div>
      <select id="catUsage" class="form-select form-select-sm" onchange="applyCategoryFilters()"
              aria-label="Usage" style="width:auto">
        <option value="" data-i18n="usage_all">All</option>
        <option value="used" data-i18n="usage_in_use">In use</option>
        <option value="unused" data-i18n="usage_unused">Unused</option>
      </select>
      <span id="categoryCount" style="align-self:center;font-size:12px;color:var(--text-muted)"></span>
      <button class="btn-primary-custom" onclick="showCategoryModal(null)">
        <i class="bi bi-plus-lg"></i> <span data-i18n="add_category">Add Category</span>
      </button>
    </div>
    <div class="table-container" id="categoryTableWrap"></div>`;
  renderCategoryTable(data.categories || [], data.total || (data.categories || []).length);
  applyTranslations();
}

window.renderExpenseCategoriesSettings = renderExpenseCategoriesSettings;
