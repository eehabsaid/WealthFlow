"use strict";
// Chart.js plugin: colours written as CSS expressions are resolved for the active
// theme before every update, and every chart redraws when the theme changes.
(function () {
  const bindings = new WeakMap();

  function bind(holder, key, expression) {
    const list = bindings.get(holder) || {};
    list[key] = expression;
    bindings.set(holder, list);
  }

  function resolveHolder(holder, depth) {
    if (!holder || typeof holder !== "object" || depth > 8) return;
    const known = bindings.get(holder) || {};
    Object.keys(known).forEach((key) => {
      holder[key] = themeColor(known[key]);
    });
    Object.keys(holder).forEach((key) => {
      const value = holder[key];
      if (typeof value === "string" && value.includes("var(")) {
        bind(holder, key, value);
        holder[key] = themeColor(value);
      } else if (value && typeof value === "object") {
        resolveHolder(value, depth + 1);
      }
    });
  }

  const plugin = {
    id: "wfThemeColors",
    beforeUpdate(chart) {
      resolveHolder(chart.config.data, 0);
      resolveHolder(chart.config.options, 0);
    },
  };

  Chart.register(plugin);
  window.addEventListener("themeChanged", () => {
    Object.values(Chart.instances).forEach((chart) => chart.update("none"));
  });
})();
