"use strict";
// Arabic digits typed or pasted into a field are entered as Western digits, so validation and saving
// see exactly what they always did. Password fields are left alone.

const _AR_INPUT_DIGIT = /[٠-٩۰-۹]/;
const _AR_INPUT_SEPARATORS = { "٫": ".", "٬": "" };

function _arEditableField(target) {
  if (!target || !target.tagName) return false;
  if (target.tagName === "TEXTAREA") return false;
  return target.tagName === "INPUT" && target.type !== "password" && !target.readOnly;
}

function _arWesternEntry(text, field) {
  const western = toWesternDigits(text);
  if (field.type !== "number" && field.inputMode !== "decimal" && field.inputMode !== "numeric") {
    return western;
  }
  return western.replace(/[٫٬]/g, (mark) => _AR_INPUT_SEPARATORS[mark]).replace(/٪/g, "");
}

function _arInsert(event, text) {
  if (!_arEditableField(event.target) || !_AR_INPUT_DIGIT.test(text)) return;
  event.preventDefault();
  document.execCommand("insertText", false, _arWesternEntry(text, event.target));
}

// keydown covers number fields (browsers drop Arabic digits there before any input event);
// beforeinput covers on-screen keyboards; paste covers copied account numbers and amounts.
document.addEventListener("keydown", (event) => {
  if (event.ctrlKey || event.metaKey || !event.key || event.key.length !== 1) return;
  _arInsert(event, event.key);
});
document.addEventListener("beforeinput", (event) => {
  if (event.inputType === "insertText" && event.data) _arInsert(event, event.data);
});
document.addEventListener("paste", (event) => {
  _arInsert(event, (event.clipboardData && event.clipboardData.getData("text")) || "");
});
