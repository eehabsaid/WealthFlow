"use strict";
// One theme script for the app and the auth/legal pages. The list of themes comes
// from the server registry (#wf-themes); nothing here names a specific theme.
(function () {
  const STORAGE_KEY = "theme";
  const OVERRIDE_KEY = "theme_override";
  const SETTING_KEY = "active_theme";
  const TOGGLE_SELECTOR = "#themeToggleBtn, #theme-toggle";
  const registry = readRegistry();
  const themes = registry.themes;
  const fallback = themes.find((theme) => theme.default) || themes[0];
  // Signed in: the server sends the user's own theme (`active`). Signed out: the last
  // theme used on this device. A browser value never decides for a signed-in user.
  const signedIn = Boolean(registry.active);

  function readRegistry() {
    const node = document.getElementById("wf-themes");
    try {
      const data = JSON.parse(node.textContent);
      return { themes: data.themes, active: data.active };
    } catch {
      return { themes: [], active: "" };
    }
  }

  function sessionOverride() {
    try {
      return sessionStorage.getItem(OVERRIDE_KEY);
    } catch {
      return null;
    }
  }

  function storedId() {
    try {
      return localStorage.getItem(STORAGE_KEY);
    } catch {
      return null;
    }
  }

  function initialId() {
    return signedIn ? sessionOverride() || registry.active : storedId();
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

  function remember(id) {
    try {
      localStorage.setItem(STORAGE_KEY, id);
    } catch {
      // storage unavailable: the choice lasts for this page only
    }
  }

  function saveForUser(id) {
    fetch("/api/settings/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ key: SETTING_KEY, value: id }),
    }).catch(() => undefined);
  }

  function applyStoredTheme() {
    const theme = applyTheme(chosenId);
    remember(theme.id);
    return theme;
  }

  function currentTheme() {
    return resolve(document.documentElement.getAttribute("data-theme"));
  }

  function toggleTheme() {
    const index = themes.indexOf(currentTheme());
    const next = themes[(index + 1) % themes.length];
    chosenId = next.id;
    applyTheme(next.id);
    remember(next.id);
    if (signedIn) saveForUser(next.id);
    window.dispatchEvent(
      new CustomEvent("themeChanged", { detail: { theme: next.id, mode: next.mode } })
    );
  }

  let chosenId = initialId();
  window.WFTheme = { themes, applyTheme, applyStoredTheme, currentTheme, toggleTheme, syncButtons };
  window.toggleTheme = toggleTheme;
  window.applyStoredTheme = applyStoredTheme;
  applyStoredTheme();
  document.addEventListener("DOMContentLoaded", applyStoredTheme);
})();
