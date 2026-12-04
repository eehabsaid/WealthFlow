"use strict";
// Applies arabicDisplayText() to everything rendered while the UI is Arabic, and puts the original
// text back when the language changes. Form values, code and editable areas are never touched.

const _AR_SKIP_PARENTS = "script,style,code,pre,textarea,[contenteditable],[data-no-localize]";
const _AR_ATTRIBUTES = ["title", "placeholder", "aria-label"];
const _arOriginals = new Map();

function _arRemember(node, key, original, shown) {
  if (!_arOriginals.has(node)) _arOriginals.set(node, {});
  _arOriginals.get(node)[key] = { original, shown };
}

function _arTextNode(node) {
  const parent = node.parentElement;
  if (!parent || parent.closest(_AR_SKIP_PARENTS)) return;
  const original = node.nodeValue;
  const shown = arabicDisplayText(original);
  if (shown === original) return;
  // An <option> without a value attribute submits its text: pin the original value first.
  if (parent.tagName === "OPTION" && !parent.hasAttribute("value")) {
    parent.setAttribute("value", parent.value);
  }
  _arRemember(node, "text", original, shown);
  node.nodeValue = shown;
}

function _arAttributes(element) {
  _AR_ATTRIBUTES.forEach((name) => {
    const original = element.getAttribute(name);
    if (original === null) return;
    const shown = arabicDisplayText(original);
    if (shown === original) return;
    _arRemember(element, name, original, shown);
    element.setAttribute(name, shown);
  });
}

function _arTree(root) {
  if (root.nodeType === Node.TEXT_NODE) {
    _arTextNode(root);
    return;
  }
  if (root.nodeType !== Node.ELEMENT_NODE) return;
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT);
  for (let node = root; node; node = walker.nextNode()) {
    if (node.nodeType === Node.TEXT_NODE) _arTextNode(node);
    else _arAttributes(node);
  }
}

function _arRestore() {
  _arOriginals.forEach((entries, node) => {
    Object.entries(entries).forEach(([key, { original, shown }]) => {
      if (key === "text") {
        if (node.nodeValue === shown) node.nodeValue = original;
      } else if (node.getAttribute(key) === shown) {
        node.setAttribute(key, original);
      }
    });
  });
  _arOriginals.clear();
}

// Forget nodes that left the page so re-rendered screens do not pile up in memory.
function _arPrune() {
  _arOriginals.forEach((_, node) => {
    if (!node.isConnected) _arOriginals.delete(node);
  });
}

function _arOnMutations(mutations) {
  if (!isArabicUI()) return;
  mutations.forEach((mutation) => {
    if (mutation.type === "childList") mutation.addedNodes.forEach(_arTree);
    else if (mutation.type === "characterData") _arTextNode(mutation.target);
    else _arAttributes(mutation.target);
  });
  if (_arOriginals.size > 5000) _arPrune();
}

// Charts are drawn on <canvas>, outside the DOM, so the same rule is applied where text is painted.
function _arPatchCanvas() {
  const proto = window.CanvasRenderingContext2D && window.CanvasRenderingContext2D.prototype;
  if (!proto) return;
  ["fillText", "strokeText", "measureText"].forEach((name) => {
    const draw = proto[name];
    proto[name] = function (text, ...rest) {
      return draw.call(this, arabicDisplayText(text), ...rest);
    };
  });
}

function startArabicDisplay() {
  _arPatchCanvas();
  new MutationObserver(_arOnMutations).observe(document.body, {
    childList: true,
    subtree: true,
    characterData: true,
    attributes: true,
    attributeFilter: _AR_ATTRIBUTES,
  });
  new MutationObserver(() => {
    if (isArabicUI()) _arTree(document.body);
    else _arRestore();
  }).observe(document.documentElement, { attributes: true, attributeFilter: ["lang", "dir"] });
  if (isArabicUI()) _arTree(document.body);
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", startArabicDisplay);
} else {
  startArabicDisplay();
}
