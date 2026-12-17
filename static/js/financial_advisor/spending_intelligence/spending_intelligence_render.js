"use strict";

const _emojiToBiMap = {
  "💰": "bi-cash-stack",
  "🏠": "bi-house-door",
  "🚗": "bi-car-front",
  "🛒": "bi-cart3",
  "🍽️": "bi-cup-hot",
  "👨‍👩‍👧": "bi-people",
  "👨‍👩‍👦": "bi-people",
  "🚬": "bi-wind",
  "🚌": "bi-bus-front",
  "🎓": "bi-mortarboard",
  "💡": "bi-lightbulb",
  "🧼": "bi-droplet",
  "🛍️": "bi-bag",
  "✈️": "bi-airplane",
  "🏥": "bi-hospital",
  "📱": "bi-phone",
  "🍔": "bi-cup-hot",
  "👕": "bi-shop",
};

function _getIconClass(emojiStr) {
  if (!emojiStr) return "bi-tag";
  for (let key in _emojiToBiMap) {
    if (emojiStr.includes(key)) return _emojiToBiMap[key];
  }
  return "bi-tag";
}

function _buildKeyFindingsHtml(keyFindings) {
  let findingsHtml = `
    <h3 style="font-size:18px; font-weight:700; margin-top:16px; margin-bottom:16px; color:var(--text-primary);" data-i18n="spending_intelligence_key_findings"></h3>
    <div class="card border-0 mb-5 fade-in-up delay-2" si-modern-card>
      <div class="card-body d-flex flex-column justify-content-center" style="padding:32px; gap:20px;">
  `;

  if (keyFindings.most_frequent) {
    const mf = keyFindings.most_frequent;
    const catAvg = mf.count > 0 ? mf.avg_per_tx : 0;
    const catNameHtml = `<b><bdi dir="auto">${wfEsc(mf.name)}</bdi></b>`;
    const paramsObj = {
      category: catNameHtml,
      count: mf.count,
      avg: `<b>${fmt(Number(catAvg).toFixed(2))}</b>`,
    };
    findingsHtml += `
      <div style="background:rgb(var(--pal-blue-52), 0.05); border:1px solid rgb(var(--pal-blue-52), 0.15); border-radius:8px; padding:20px; display:flex; gap:16px; align-items:flex-start;">
        <i class="bi bi-info-circle-fill" style="color:rgb(var(--pal-blue-52)); font-size:18px; margin-top:2px;"></i>
        <div style="font-size:14px; color:var(--text-primary); line-height:1.6;">
          <span data-i18n-html-key="spending_intelligence_kf_frequent" data-i18n-params='${JSON.stringify(paramsObj).replace(/'/g, "&apos;")}'></span>
        </div>
      </div>
    `;
  }

  if (keyFindings.largest_expense) {
    const le = keyFindings.largest_expense;
    const amtStr = `<b>${fmt(Number(le.amount_base).toFixed(2))}</b>`;
    const dateHtml = `<b>${formatDate(le.date)}</b>`;
    if (le.description) {
      const paramsObj = { amount: amtStr, description: le.description, date: dateHtml };
      findingsHtml += `
          <div style="background:rgb(var(--pal-yellow-51), 0.08); border:1px solid rgb(var(--pal-yellow-51), 0.3); border-radius:8px; padding:20px; display:flex; gap:16px; align-items:flex-start;">
            <i class="bi bi-exclamation-triangle-fill" style="color:rgb(var(--pal-yellow-44)); font-size:18px; margin-top:2px;"></i>
            <div style="font-size:14px; color:var(--text-primary); line-height:1.6;">
              <span data-i18n-html-key="spending_intelligence_kf_largest_with_desc" data-i18n-params='${JSON.stringify(paramsObj).replace(/'/g, "&apos;")}'></span>
            </div>
          </div>
        `;
    } else {
      const paramsObj = { amount: amtStr, date: dateHtml };
      findingsHtml += `
          <div style="background:rgb(var(--pal-yellow-51), 0.08); border:1px solid rgb(var(--pal-yellow-51), 0.3); border-radius:8px; padding:20px; display:flex; gap:16px; align-items:flex-start;">
            <i class="bi bi-exclamation-triangle-fill" style="color:rgb(var(--pal-yellow-44)); font-size:18px; margin-top:2px;"></i>
            <div style="font-size:14px; color:var(--text-primary); line-height:1.6;">
              <span data-i18n-html-key="spending_intelligence_kf_largest_no_desc" data-i18n-params='${JSON.stringify(paramsObj).replace(/'/g, "&apos;")}'></span>
            </div>
          </div>
        `;
    }
  }

  if (!keyFindings.most_frequent && !keyFindings.largest_expense) {
    findingsHtml += `
        <div style="font-size:14px; color:rgb(var(--pal-slate-64), 0.6); line-height:1.6; text-align:center; padding:24px 0;">
          <i class="bi bi-info-circle mb-3" style="font-size:28px; display:block;"></i>
          <span data-i18n="spending_intelligence_no_history"></span>
        </div>
      `;
  }

  findingsHtml += `</div></div>`;
  return findingsHtml;
}

window._emojiToBiMap = _emojiToBiMap;
window._getIconClass = _getIconClass;
window._buildKeyFindingsHtml = _buildKeyFindingsHtml;
