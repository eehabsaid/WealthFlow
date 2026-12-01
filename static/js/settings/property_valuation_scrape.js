"use strict";
// Property valuation: rate scraping
// This file is part of the settings module. Do not edit directly.

async function scrapePropertyRates(baselineOnly = false) {
  const btn = document.getElementById("btnScrapeAqarmap");
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = `<span class="spinner-border spinner-border-sm me-1"></span>${t("scraping_property_rates", "Scraping…")}`;
  }

  try {
    const res = await fetch("/api/settings/scrape-property-rates/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ baseline_only: baselineOnly, timeout: 30 }),
    });

    const data = await res.json();

    const badge = document.getElementById("scrapeStatusBadge");
    if (res.ok && data.ok) {
      const textarea = document.getElementById("propertyValuationRateMap");
      if (textarea) textarea.value = data.rate_map_json;

      const liveSuccess = data.source === "aqarmap_live+baseline";
      if (badge) {
        if (liveSuccess) {
          badge.innerHTML = `<span style="color:var(--accent-green)"><i class="bi bi-check-circle-fill"></i> ${scrapeCountText("scrape_badge_live", "Aqarmap live — {n} districts", data.districts)}</span>`;
        } else {
          badge.innerHTML = `<span style="color:var(--accent-yellow,#f5a623)"><i class="bi bi-exclamation-triangle-fill"></i> ${scrapeCountText("scrape_badge_baseline", "Scrape failed — baseline used ({n} districts)", data.districts)}</span>`;
        }
      }
      showToast(
        liveSuccess
          ? scrapeCountText(
              "scrape_toast_live",
              "Rates fetched from Aqarmap - {n} districts",
              data.districts
            )
          : scrapeCountText(
              "scrape_toast_baseline",
              "Aqarmap unreachable - loaded {n} baseline districts",
              data.districts
            ) + scrapeReasonText(data.reason),
        liveSuccess ? "success" : "warning"
      );
    } else {
      const badge = document.getElementById("scrapeStatusBadge");
      if (badge)
        badge.innerHTML = `<span style="color:var(--accent-red)"><i class="bi bi-x-circle-fill"></i> ${t("error_scraping_property_rates", "Failed to fetch rates")}</span>`;
      showToast(t("error_scraping_property_rates", "Failed to fetch rates"), "error");
    }
  } catch {
    const badge = document.getElementById("scrapeStatusBadge");
    if (badge)
      badge.innerHTML = `<span style="color:var(--accent-red)"><i class="bi bi-x-circle-fill"></i> ${t("error_scraping_property_rates", "Failed to fetch rates")}</span>`;
    showToast(t("error_scraping_property_rates", "Failed to fetch rates"), "error");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `<i class="bi bi-cloud-download"></i> ${t("scrape_property_rates", "Scrape from Aqarmap")}`;
    }
  }
}

// A translated text with {n} replaced by the district count.
function scrapeCountText(key, fallback, count) {
  return t(key, fallback).replace("{n}", count);
}

// " (why)" for the toast when the live scrape returned nothing; "" when the reason is unknown.
function scrapeReasonText(reason) {
  const texts = {
    not_installed: t(
      "scrape_reason_not_installed",
      "no scraping tool is installed on the server (curl_cffi, cloudscraper or Playwright Chromium)"
    ),
    blocked: t(
      "scrape_reason_blocked",
      "Aqarmap refused every method, including a real browser (anti-bot protection) - try again later"
    ),
    network: t("scrape_reason_network", "the server could not connect to Aqarmap"),
    no_data: t(
      "scrape_reason_no_data",
      "Aqarmap answered but its page no longer has the price data"
    ),
  };
  return texts[reason] ? ` - ${texts[reason]}` : "";
}
