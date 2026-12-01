"use strict";
// Fixed assets: cards view with a value-change badge versus cost.

function renderAssetCards(rows) {
  const cards = rows
    .map((r) => {
      const meta = [];
      if (r.purity) meta.push(`<span>${wfEsc(r.purity)}</span>`);
      if (r.weight !== null) meta.push(`<span>${fmt(r.weight)} g</span>`);
      if (r.kind === "gold")
        meta.push(
          `<span>${fmtInt(r.count)} <span data-i18n="number_of_purchases">Purchases</span></span>`
        );
      return `
        <article class="asset-card">
          <header class="asset-card__head">
            <h3 class="asset-card__name">${wfEsc(r.name)}</h3>
            <span class="type-badge" data-i18n="${r.typeKey}">${wfEsc(r.typeLabel)}</span>
          </header>
          <div class="asset-card__value amt-positive">${fmt(r.current)}</div>
          <div class="asset-card__cost">
            <span><span data-i18n="total_purchase_value">Purchase value</span>: ${fmt(r.purchase)}</span>
            ${assetChangeBadge(r.purchase, r.current)}
          </div>
          ${meta.length ? `<div class="asset-card__meta">${meta.join("")}</div>` : ""}
          <footer class="asset-card__actions">${_assetActions(r)}</footer>
        </article>`;
    })
    .join("");
  return `<div class="asset-cards">${cards}</div>`;
}
