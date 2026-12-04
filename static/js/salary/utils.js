"use strict";
// Shared salary module constants.
// MONTHS moved here from the former monolithic index.js (200-line rule) since
// this file loads before modal.js, which consumes it.

const MONTHS = [
  "January",
  "February",
  "March",
  "April",
  "May",
  "June",
  "July",
  "August",
  "September",
  "October",
  "November",
  "December",
];

// Display label from the existing month_* keys; the stored month stays the English name.
function salaryMonthLabel(month) {
  return MONTHS.includes(month) ? t(`month_${month.toLowerCase()}`, month) : month;
}
