"use strict";
// Display only: turns a rendered string into Arabic digits and separators. Never used on stored or sent data.

// Words holding Latin letters (24K, v1.2, model names), emails and links are identifiers: left as written.
const _AR_SKIP_WORD = /[A-Za-z@]|:\/\//;
const _AR_NUMBER = /(?<![\d.,])(\d{1,3}(?:,\d{3})+|\d+)(\.\d+)?(?!\d|[.,]\d)(%)?/g;

function _arabicNumber(match, whole, fraction, percent) {
  return (
    whole.replace(/,/g, "٬") + (fraction ? fraction.replace(".", "٫") : "") + (percent ? "٪" : "")
  );
}

function arabicDisplayText(text) {
  const value = String(text);
  if (!isArabicUI() || !/[0-9]|[٠-٩]%/.test(value)) return value;
  return value
    .split(/(\s+)/)
    .map((word) => {
      if (_AR_SKIP_WORD.test(word)) return word;
      return localizeDigits(word.replace(_AR_NUMBER, _arabicNumber)).replace(/([٠-٩])%/g, "$1٪");
    })
    .join("");
}
