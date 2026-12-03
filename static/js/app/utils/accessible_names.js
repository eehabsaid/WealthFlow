"use strict";
// Icon-only buttons have no readable name for screen readers or hover. Name each one from its icon,
// as soon as it appears on screen; applyTranslations keeps the title in the chosen language.

const ICON_BUTTON_KEYS = {
  "bi-pencil": "btn_edit",
  "bi-trash": "btn_delete",
  "bi-x": "btn_close",
  "bi-x-lg": "btn_close",
  "bi-x-circle": "btn_close",
  "bi-check2": "btn_save",
  "bi-slash-circle": "btn_disable",
  "bi-shield-lock": "manage_permissions",
};

function iconButtonKey(button) {
  if (button.classList.contains("btn-close")) return "btn_close";
  const icon = button.querySelector("i.bi");
  if (!icon) return null;
  const name = [...icon.classList].find((c) => ICON_BUTTON_KEYS[c]);
  return name ? ICON_BUTTON_KEYS[name] : null;
}

function nameIconButtons(root) {
  root.querySelectorAll("button:not([title]):not([aria-label])").forEach((button) => {
    if (button.textContent.trim()) return;
    const key = iconButtonKey(button);
    if (!key) return;
    button.setAttribute("data-i18n-title", key);
    button.title = t(key, key);
  });
}

document.addEventListener("DOMContentLoaded", () => {
  new MutationObserver(() => nameIconButtons(document.body)).observe(document.body, {
    childList: true,
    subtree: true,
  });
});
