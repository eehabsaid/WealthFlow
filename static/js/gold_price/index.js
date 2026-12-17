// gold_price.js — Gold pricing dashboard with international rates

"use strict";

// ════════════════════════════════════════════════════════════════════════════
// GOLD PRICE RENDERING
// ════════════════════════════════════════════════════════════════════════════

async function renderGoldPrice() {
  const mc = document.getElementById("main-content");
  mc.innerHTML = `<div class="spinner-overlay">
        <div class="spinner-border text-primary"></div>
        <span data-i18n="loading_gold">${t("loading_gold", "Loading gold prices...")}</span></div>`;

  let data;
  try {
    const res = await fetch("/api/gold/");
    data = await res.json();
  } catch (e) {
    mc.innerHTML = `<div class="empty-state">
            <div class="empty-icon">⚠️</div>
            <div class="empty-title" data-i18n="error_loading_gold">${t("error_loading_gold", "Error loading gold price.")}</div></div>`;
    return;
  }

  const gd = data.gold;
  const hasData = !!gd;
  // Gulf-market users get spot prices in their own currency (no dealer buy/sell spread).
  const isSpot = hasData && gd.market === "spot";
  const priceCurrency =
    (hasData && gd.currency) ||
    (typeof baseCurrencyCode === "function" ? baseCurrencyCode() : "EGP");
  // Templated keys re-translate on language change; the currency fills {currency}.
  const spotAttrs = (key) =>
    `data-i18n-key="${key}" data-i18n-params='${JSON.stringify({ currency: priceCurrency })}'`;

  const buyText = t("buy", "BUY");
  const sellText = t("sell", "SELL");
  const purityText = t("purity", "Purity");
  const egpPerGramText = isSpot
    ? t("gold_currency_per_gram", "{currency} / gram").replace("{currency}", priceCurrency)
    : t("egp_per_gram", "EGP / gram");

  const caratCards = hasData
    ? Object.entries(CARAT_META)
        .map(
          ([key, meta]) => `
                <div class="col-6 col-md-3">
                    <div class="kpi-card" style="--kpi-accent:${wfEsc(meta.color)};--kpi-bg:rgb(var(--pal-amber-70), 0.08);text-align:center;border-color:color-mix(in srgb, ${wfEsc(meta.color)} 26.7%, transparent)">
                        <div style="font-size:28px;margin-bottom:4px">🥇</div>
                        <div class="kpi-label carat-ink" style="--carat:${wfEsc(meta.color)};color:${wfEsc(meta.color)}">${meta.label_en} — ${wfEsc(meta.label)}</div>
                        <div style="font-size:10px;color:var(--text-muted);margin-bottom:2px" ${isSpot ? spotAttrs("gold_currency_per_gram") : 'data-i18n="egp_per_gram"'}>${egpPerGramText}</div>
                        <div style="display:flex;gap:10px;font-size:13px;margin-top:8px">
                            ${
                              isSpot
                                ? ""
                                : `<div style="flex:1;background:rgba(255,255,255,0.1);padding:6px;border-radius:4px;text-align:center">
                                <div style="font-size:10px;color:var(--text-muted);margin-bottom:2px" data-i18n="buy">${buyText}</div>
                                <div class="carat-ink" style="--carat:${wfEsc(meta.color)};font-weight:bold;color:${wfEsc(meta.color)}">${fmt(gd[key + "_buy"])}</div>
                            </div>`
                            }
                            <div style="flex:1;background:rgba(255,255,255,0.1);padding:6px;border-radius:4px;text-align:center">
                                <div style="font-size:10px;color:var(--text-muted);margin-bottom:2px" data-i18n="sell">${sellText}</div>
                                <div class="carat-ink" style="--carat:${wfEsc(meta.color)};font-weight:bold;color:${wfEsc(meta.color)}">${fmt(gd[key])}</div>
                            </div>
                        </div>
                        <div style="font-size:11px;color:var(--text-muted);margin-top:6px"><span data-i18n="purity">${purityText}</span>: ${meta.purity}</div>
                    </div>
                </div>`
        )
        .join("")
    : "";

  const sourceText = t("source", "Source");
  const refreshText = t("refresh_prices", "Refresh Prices");
  const noDataText = t("no_gold_data", "No gold price data yet.");
  const goldSpotText = t("gold_spot", "Gold Spot (USD/oz)");
  const caratPerGramText = t("24k_per_gram", "24K per gram (USD)");
  const usdEgpText = isSpot
    ? t("usd_currency_rate", "USD → {currency} rate").replace("{currency}", priceCurrency)
    : t("usd_egp_rate", "USD → EGP rate");
  const caratHeader = t("carat", "Carat");
  const arabicLabel = t("arabic_label", "Arabic");
  const spreadText = t("spread", "Spread");
  const disclaimerText = isSpot
    ? t(
        "gold_spot_disclaimer",
        "Prices are international spot prices converted to {currency}. Shop prices include making charges and are higher."
      ).replace("{currency}", priceCurrency)
    : t(
        "gold_disclaimer",
        "Prices are directly from goldbullioneg.com. BUY = selling to the shop, SELL = buying from the shop."
      );
  const sourceLabel = isSpot
    ? "api.gold-api.com + open.er-api.com"
    : "goldbullioneg.com + open.er-api.com";

  mc.innerHTML = `
        <div class="page-header">
            <div>
                <div class="page-title"><i class="bi bi-gem"></i><span data-i18n="gold_prices">Gold Prices</span></div>
                <div class="page-subtitle">
                    <span data-i18n="source">${sourceText}</span>: ${sourceLabel}
                    ${hasData ? `· <strong>${formatDate(gd.fetched_at)}</strong>` : ""}
                </div>
            </div>
            <button class="btn-primary-custom" onclick="refreshGoldPrice()" id="btnRefreshGold">
                <i class="bi bi-arrow-clockwise"></i> <span data-i18n="refresh_prices">${refreshText}</span>
            </button>
        </div>

        ${
          !hasData
            ? `
                <div class="empty-state">
                    <div class="empty-icon">🥇</div>
                    <div class="empty-title" data-i18n="no_gold_data">${noDataText}</div>
                </div>`
            : `
                <div class="row g-3 mb-4">${caratCards}</div>

                <div class="row g-3 mb-4">
                    <div class="col-md-4"><div class="kpi-card"><div class="kpi-label" data-i18n="gold_spot">${goldSpotText}</div><div class="kpi-value">$${fmt(gd.usd_per_oz)}</div></div></div>
                    <div class="col-md-4"><div class="kpi-card"><div class="kpi-label" data-i18n="24k_per_gram">${caratPerGramText}</div><div class="kpi-value">$${fmtNum(gd.usd_gram_24k, 4)}</div></div></div>
                    <div class="col-md-4"><div class="kpi-card"><div class="kpi-label" ${isSpot ? spotAttrs("usd_currency_rate") : 'data-i18n="usd_egp_rate"'}>${usdEgpText}</div><div class="kpi-value">${fmtNum(isSpot ? gd.usd_to_base : gd.usd_to_egp, 2)}</div></div></div>
                </div>

                <div class="table-container">
                    <table class="data-table">
                        <thead>
                            <tr>
                                <th data-i18n="carat">${caratHeader}</th>
                                <th data-i18n="arabic_label">${arabicLabel}</th>
                                <th data-i18n="purity">${purityText}</th>
                                ${isSpot ? "" : `<th class="text-center" data-i18n="buy">${buyText}</th>`}
                                <th class="text-center" data-i18n="sell">${sellText}</th>
                                ${isSpot ? "" : `<th class="text-center" data-i18n="spread">${spreadText}</th>`}
                            </tr>
                        </thead>
                        <tbody>
                            ${Object.entries(CARAT_META)
                              .map(([key, meta]) => {
                                const egpBuy = Number(gd[key + "_buy"]);
                                const egpSell = Number(gd[key]);
                                const spread = egpBuy - egpSell;
                                return `<tr>
                                        <td><strong class="carat-ink" style="--carat:${wfEsc(meta.color)};color:${wfEsc(meta.color)}">${meta.label_en}</strong></td>
                                        <td>${wfEsc(meta.label)}</td>
                                        <td>${meta.purity}</td>
                                        ${isSpot ? "" : `<td class="text-center num-col carat-ink" style="--carat:${wfEsc(meta.color)};color:${wfEsc(meta.color)}">${fmt(egpBuy)}</td>`}
                                        <td class="text-center num-col carat-ink" style="--carat:${wfEsc(meta.color)};color:${wfEsc(meta.color)}">${fmt(egpSell)}</td>
                                        ${isSpot ? "" : `<td class="text-center num-col" style="color:var(--text-muted)">${fmt(spread)}</td>`}
                                    </tr>`;
                              })
                              .join("")}
                        </tbody>
                    </table>
                </div>`
        }

        <div style="margin-top:14px;font-size:12px;color:var(--text-muted)">
            <i class="bi bi-info-circle"></i> <span ${isSpot ? spotAttrs("gold_spot_disclaimer") : 'data-i18n="gold_disclaimer"'}>${disclaimerText}</span>
        </div>`;
  applyTranslations();
}

window.renderGoldPrice = renderGoldPrice;
