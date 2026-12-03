"use strict";

window.refreshCompanies = async () => {
  const r = await fetch("/api/companies/");
  _companies = (await r.json()).companies || [];
};
