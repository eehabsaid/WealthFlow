"use strict";

// Financial Advisor display formatting shared by every tab: percentages, counts, the explicit
// "no data" state, i18n parameter text and bidi-safe isolation of user-entered names.
// Script-global: called from many advisor files.

const _FA_LRI = "\u2066";
const _FA_FSI = "\u2068";
const _FA_PDI = "\u2069";

function faHasValue(value) {
  return value !== null && value !== undefined && value !== "" && Number.isFinite(Number(value));
}

// A finite number, or null when the API sent nothing (never a silent 0).
function faNumOrNull(value) {
  return faHasValue(value) ? Number(value) : null;
}

function faNoData() {
  return t("financial_advisor_no_data", "No data");
}

// Keeps a number+sign+symbol string in one left-to-right run, so "+443.9%" never flips in RTL text.
function faLtr(text) {
  return `${_FA_LRI}${text}${_FA_PDI}`;
}

// Plain number with at most `maxDigits` decimals (default 1), locale aware, Arabic digits respected.
function faNum(value, maxDigits = 1) {
  if (!faHasValue(value)) return faNoData();
  return Number(value).toLocaleString(getNumberLocale(), {
    minimumFractionDigits: 0,
    maximumFractionDigits: maxDigits,
  });
}

// Whole-number count (goals, days, transactions): never shows decimals.
function faCount(value) {
  if (!faHasValue(value)) return faNoData();
  return Math.round(Number(value)).toLocaleString(getNumberLocale(), { maximumFractionDigits: 0 });
}

// THE percent formatter: max 1 decimal, locale aware, Arabic percent sign in Arabic mode, direction-safe.
function faPct(value, { signed = false } = {}) {
  if (!faHasValue(value)) return faNoData();
  const n = Number(value);
  const body = n.toLocaleString(getNumberLocale(), {
    minimumFractionDigits: 0,
    maximumFractionDigits: 1,
  });
  const sign = signed && n > 0 ? "+" : "";
  return faLtr(`${sign}${body}${isArabicUI() ? "٪" : "%"}`);
}

function faSignedPct(value) {
  return faPct(value, { signed: true });
}

// Money, or the explicit no-data text when the API sent nothing.
function faMoney(value) {
  return faHasValue(value) ? fmtMoney(value) : faNoData();
}

// User-entered names (asset, goal, bank, category) are isolated so neighbouring numbers never reorder.
function faName(name) {
  return `${_FA_FSI}${name === null || name === undefined ? "" : name}${_FA_PDI}`;
}

// HTML variant for markup built with template strings.
function faNameHtml(name) {
  return `<bdi dir="auto">${_escapeHtml(name === null || name === undefined ? "" : name)}</bdi>`;
}

const _FA_NAME_PARAMS = ["name", "bank", "asset", "goal", "category", "label"];
const _FA_ONE_DECIMAL_PARAMS = ["months", "pct", "base", "scenario", "delta"];

// Interpolates {param} placeholders: integers stay integers, percentages/months use one decimal,
// money uses the money formatter, user-entered names are bidi-isolated.
function faParamText(template, params) {
  let text = template;
  Object.entries(params || {}).forEach(([key, value]) => {
    let shown;
    if (key === "asset_class_key") {
      text = text.replace("{asset_class}", t(value, value));
      return;
    }
    if (key === "amount") shown = _money(value);
    else if (_FA_NAME_PARAMS.includes(key) || typeof value === "string") shown = faName(value);
    else if (_FA_ONE_DECIMAL_PARAMS.some((k) => key === k || key.endsWith(`_${k}`)))
      shown = faNum(value, 1);
    else shown = Number.isInteger(Number(value)) ? faCount(value) : faNum(value, 1);
    text = text.split(`{${key}}`).join(shown);
  });
  return text;
}
