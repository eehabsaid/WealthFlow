"use strict";

window.refreshBanks = async () => {
  const r = await fetch("/api/banks/");
  _banks = (await r.json()).banks || [];
};
