"use strict";
// Scenario Planner — "no effect because …" notices and warnings for the events of the active scenario.
// Keys and values come from the backend (scenario planner overrides); text is translated here.
// ════════════════════════════════════════════════════════════════════════════

window.SP = window.SP || {};

window.SP.noticesHtml = (notices) => {
  if (!notices || !notices.length) return "";
  const rows = notices
    .map((item) => {
      const type = item.event_type
        ? `<strong data-i18n="scenario_planner_event_${item.event_type}"></strong>: `
        : "";
      const text = window.SP.fmt(item.key, { months: item.months ?? "" });
      return `<div class="small">${type}${wfEsc(text)}</div>`;
    })
    .join("");
  return `<div class="alert alert-warning mb-0" role="alert">${rows}</div>`;
};
