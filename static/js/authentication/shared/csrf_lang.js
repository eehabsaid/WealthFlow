"use strict";
// CSRF cookie sync and i18n language loading for auth pages.
// Part of the authentication module (split from the former monolithic
// shared.js, 200-line rule). Do not edit directly.

window.WFAuth = window.WFAuth || {};

(function () {
  const LANG_STORAGE_KEY = "lang";

  function getCookie(name) {
    const cookieStr = document.cookie || "";
    const parts = cookieStr.split(";");
    for (let i = 0; i < parts.length; i += 1) {
      const part = parts[i].trim();
      if (part.startsWith(`${name}=`)) {
        return decodeURIComponent(part.substring(name.length + 1));
      }
    }
    return "";
  }

  function syncCsrfInputs() {
    const token = getCookie("csrftoken");
    if (!token) {
      return;
    }
    document.querySelectorAll('input[name="csrfmiddlewaretoken"]').forEach((input) => {
      input.value = token;
    });
  }

  async function loadLanguage(code) {
    const res = await fetch(`/static/i18n/${code}.json?v=${Date.now()}`);
    if (!res.ok) {
      return;
    }

    const translations = await res.json();
    localStorage.setItem(LANG_STORAGE_KEY, code);
    document.cookie = `wf_lang=${code}; path=/; max-age=31536000; samesite=lax`;
    document.documentElement.lang = code;
    // Login page is unauthenticated: never call /api/settings/ here (it answers 401 and logs a console error).
    const rtlVal = String(translations.__rtl || "").toLowerCase();
    const isRTL = rtlVal === "true" || rtlVal === "1";
    document.documentElement.dir = isRTL ? "rtl" : "ltr";

    document.querySelectorAll(".lang-hidden-input").forEach((input) => {
      input.value = code;
    });

    document.querySelectorAll("[data-i18n]").forEach((el) => {
      const key = el.getAttribute("data-i18n");
      if (key && translations[key]) {
        el.textContent = translations[key];
      }
    });

    document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
      const key = el.getAttribute("data-i18n-placeholder");
      if (key && translations[key]) {
        el.setAttribute("placeholder", translations[key]);
      }
    });

    document.querySelectorAll("[data-i18n-title]").forEach((el) => {
      const key = el.getAttribute("data-i18n-title");
      if (key && translations[key]) {
        el.setAttribute("title", translations[key]);
      }
    });

    if (document.title && document.querySelector("title[data-i18n]")) {
      const key = document.querySelector("title[data-i18n]").getAttribute("data-i18n");
      if (key && translations[key]) {
        document.title = translations[key];
      }
    }

    const select = document.getElementById("authLanguageSelect");
    if (select) {
      select.value = code;
    }
  }

  Object.assign(window.WFAuth, {
    getCookie,
    syncCsrfInputs,
    loadLanguage,
  });
})();
