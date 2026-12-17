"use strict";
// One theme script for the app and the auth/legal pages. The list of themes comes
// from the server registry (#wf-themes); nothing here names a specific theme.
(function () {
  const STORAGE_KEY = "theme";
  const TOGGLE_SELECTOR = "#themeToggleBtn, #theme-toggle";
  const themes = readRegistry();
  const fallback = themes.find((theme) => theme.default) || themes[0];

  function readRegistry() {
    const node = document.getElementById("wf-themes");
    try {
      return JSON.parse(node.textContent).themes;
    } catch {
      return [];
    }
  }

  function storedId() {
    try {
      return localStorage.getItem(STORAGE_KEY);
    } catch {
      return null;
    }
  }

  function resolve(id) {
    return themes.find((theme) => theme.id === id) || fallback;
  }

  function syncButtons(theme) {
    document.querySelectorAll(TOGGLE_SELECTOR).forEach((btn) => {
      btn.textContent = theme.icon;
    });
  }

  function setAttributes(theme) {
    const targets = [document.documentElement, document.body].filter(Boolean);
    targets.forEach((el) => {
      el.setAttribute("data-theme", theme.id);
      el.setAttribute("data-bs-theme", theme.mode);
    });
  }

  function applyTheme(id) {
    const theme = resolve(id);
    setAttributes(theme);
    syncButtons(theme);
    return theme;
  }

  function applyStoredTheme() {
    return applyTheme(storedId());
  }

  function currentTheme() {
    return resolve(document.documentElement.getAttribute("data-theme"));
  }

  function toggleTheme() {
    const index = themes.indexOf(currentTheme());
    const next = themes[(index + 1) % themes.length];
    applyTheme(next.id);
    try {
      localStorage.setItem(STORAGE_KEY, next.id);
    } catch {
      // storage unavailable: the choice lasts for this page only
    }
    window.dispatchEvent(
      new CustomEvent("themeChanged", { detail: { theme: next.id, mode: next.mode } })
    );
  }

  window.WFTheme = { themes, applyTheme, applyStoredTheme, currentTheme, toggleTheme, syncButtons };
  window.toggleTheme = toggleTheme;
  window.applyStoredTheme = applyStoredTheme;
  applyStoredTheme();
  document.addEventListener("DOMContentLoaded", applyStoredTheme);
})();
