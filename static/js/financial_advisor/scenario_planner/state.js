"use strict";
// Financial Scenario Planner tab logic
// Split from the former monolithic scenario_planner.js (200-line rule).
// Sibling files (load order does not matter at runtime, all attach to
// window.SP before any user interaction triggers a call):
// - state.js                     Shared window.SP.state + money/delta format helpers
// - api.js                       Event schema + scenario list fetch, backend recalculation
// - render_view.js               Top-level pane view renderer
// - render_timeline_rail.js      Timeline chart HTML + scenario selector rail
// - render_builder.js            Scenario builder sub-tab pane
// - render_dashboard.js          Dashboard sub-tab pane + KPI badge helper
// - render_compare_insights.js   Compare + insights sub-tab panes
// - events.js                    DOM event listener wiring for the pane
// - modal_actions.js             New/duplicate/delete scenario + event CRUD actions

window.SP = window.SP || {};
window.SP.name = (sc) =>
  sc.name_key ? t(sc.name_key) : sc.name || t("scenario_planner_scenario_n").replace("{id}", sc.id);
window.SP.fmt = (key, values) =>
  Object.keys(values).reduce((text, k) => text.replace(`{${k}}`, values[k]), t(key));

window.SP.state = {
  scenarioPlannerData: null,
  cachedScenarios: [],
  cachedEventSchema: null,
  cachedEventSchemaVersion: null,
  activeScenarioId: null,
  selectedScenarioIds: [],
  activeSubTab: "dashboard", // "builder" | "dashboard" | "compare" | "insights"
  selectedEventType: "house",
  debounceTimer: null,
  themeListenerAttached: false,
};

window.SP.money = function (value) {
  const num = Number(value) || 0;
  if (typeof fmtMoney === "function") {
    return fmtMoney(num);
  }
  return num.toLocaleString(getNumberLocale(), {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
};

window.SP.attachThemeListener = function () {
  if (window.SP.state.themeListenerAttached) return;
  window.addEventListener("themeChanged", () => {
    if (window.SP.state.scenarioPlannerData && typeof _renderScenarioPlannerChart === "function") {
      _renderScenarioPlannerChart(window.SP.state.scenarioPlannerData);
    }
  });
  window.SP.state.themeListenerAttached = true;
};
