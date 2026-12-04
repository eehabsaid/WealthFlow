"use strict";

function getNumberLocale() {
  const currentLang = localStorage.getItem("lang") || "en";
  // 'ar-EG-u-nu-arab' explicitly forces the localized Arabic-Indic digits (١, ٢, ٣)
  return currentLang === "ar" ? "ar-EG-u-nu-arab" : "en-US";
}

// True when the UI language is Arabic (this is what decides digit script, not the OS locale).
function isArabicUI() {
  return (localStorage.getItem("lang") || "en") === "ar";
}

const _AR_DIGIT_MAP = {
  0: "٠",
  1: "١",
  2: "٢",
  3: "٣",
  4: "٤",
  5: "٥",
  6: "٦",
  7: "٧",
  8: "٨",
  9: "٩",
};

// Display only: Western digits -> Arabic-Indic digits when the UI is Arabic, else unchanged.
// Touches ASCII 0-9 only, so letters, code, URLs, existing Arabic-Indic digits and other scripts are left alone.
function localizeDigits(value) {
  if (value === null || value === undefined) return "";
  const s = String(value);
  if (!isArabicUI()) return s;
  return s.replace(/[0-9]/g, (d) => _AR_DIGIT_MAP[d]);
}

// Input only: Arabic-Indic (٠-٩) and extended-Arabic (۰-۹) digits -> ASCII 0-9. Everything else unchanged.
function toWesternDigits(value) {
  if (value === null || value === undefined) return value;
  return String(value)
    .replace(/[٠-٩]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0x0660 + 0x30))
    .replace(/[۰-۹]/g, (c) => String.fromCharCode(c.charCodeAt(0) - 0x06f0 + 0x30));
}

// Percentage display: Arabic digits + ٪ when the UI is Arabic, else Western digits + %.
function fmtPct(n, digits = 1) {
  if (n === null || n === undefined) return "-";
  const num = Number(n).toLocaleString(getNumberLocale(), {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  });
  return isArabicUI() ? num + "٪" : num + "%";
}

// Plain number display with a fixed decimal count: Arabic digits + Arabic separators when the UI
// is Arabic, else Western. Use for standalone number displays that were previously `x.toFixed(n)`.
function fmtNum(n, digits = 2) {
  if (n === null || n === undefined) return "-";
  return Number(n).toLocaleString(getNumberLocale(), {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits,
  });
}

function fmt(n) {
  if (n === null || n === undefined) return "-";
  return Number(n).toLocaleString(getNumberLocale(), {
    minimumFractionDigits: 2,
    maximumFractionDigits: 6,
  });
}

function fmtpresent(n) {
  if (n === null || n === undefined) return "-";
  return Number(n).toLocaleString(getNumberLocale(), {
    minimumFractionDigits: 2,
    maximumFractionDigits: 4,
  });
}

// Money amounts: always exactly 2 decimals so every KPI/card/table reads the
// same. Rates, percentages and ratios keep using fmt / fmtpresent / fmtRate.
function fmtMoney(n) {
  if (n === null || n === undefined) return "-";
  return Number(n).toLocaleString(getNumberLocale(), {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

// Rewritten into a super compact format to keep your file line-count ultra-low:

function fmtInt(n) {
  return n === null || n === undefined ? "-" : Number(n).toLocaleString(getNumberLocale());
}

function amtClass(n) {
  if (n > 0) return "amt-negative";
  if (n < 0) return "amt-positive";
  return "amt-zero";
}

// ════════════════════════════════════════════════════════════════════════════
// LOADING HELPERS
// ════════════════════════════════════════════════════════════════════════════

// Escape user-entered text before it is placed into innerHTML / attribute values.
function wfEsc(value) {
  return String(value === null || value === undefined ? "" : value)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#39;");
}

// Escape regex metacharacters so user text (bank names such as "A+B (Egypt)") can be used in new RegExp().
function _escapeRegExp(value) {
  return String(value === null || value === undefined ? "" : value).replace(
    /[.*+?^${}()|[\]\\]/g,
    "\\$&"
  );
}
