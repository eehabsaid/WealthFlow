"use strict";
// Colours in JS are CSS expressions such as "rgb(var(--pal-blue-60), 0.5)" or
// "var(--text-primary)". themeColor() turns one into a plain colour for code that
// needs a real value, and canvas drawing accepts the expressions directly.
(function () {
  let probe = null;

  function probeElement() {
    if (!probe) {
      probe = document.createElement("span");
      probe.hidden = true;
      document.documentElement.appendChild(probe);
    }
    return probe;
  }

  function themeColor(expression) {
    if (typeof expression !== "string" || !expression.includes("var(")) return expression;
    const el = probeElement();
    el.style.color = "";
    el.style.color = expression;
    return el.style.color ? getComputedStyle(el).color : expression;
  }

  function themeColorAlpha(expression, alpha) {
    const el = probeElement();
    el.style.color = "";
    el.style.color = expression;
    const [r, g, b] = getComputedStyle(el).color.match(/[\d.]+/g);
    return `rgba(${r}, ${g}, ${b}, ${alpha})`;
  }

  function cssVar(name) {
    return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  }

  function patchCanvasColor(property) {
    const native = Object.getOwnPropertyDescriptor(CanvasRenderingContext2D.prototype, property);
    Object.defineProperty(CanvasRenderingContext2D.prototype, property, {
      configurable: true,
      enumerable: native.enumerable,
      get: native.get,
      set(value) {
        native.set.call(this, themeColor(value));
      },
    });
  }

  ["fillStyle", "strokeStyle", "shadowColor"].forEach(patchCanvasColor);
  const nativeAddColorStop = CanvasGradient.prototype.addColorStop;
  CanvasGradient.prototype.addColorStop = function (offset, color) {
    return nativeAddColorStop.call(this, offset, themeColor(color));
  };

  window.themeColor = themeColor;
  window.themeColorAlpha = themeColorAlpha;
  window.cssVar = cssVar;
})();
