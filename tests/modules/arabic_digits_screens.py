"""
WealthFlow QA Module — Arabic display sweep (part of the arabic_digits module):
every main screen shows no Western numbers, salary months are Arabic, and Arabic digits typed into a
number field arrive as Western digits. Read-only: nothing is saved.
"""

import re

SCREENS = (
    "dashboard", "financial-advisor", "employment", "balance", "bank-certificates", "fixed-assets",
    "exchange-rates", "gold-price", "expenses", "settings-categories", "budgets", "reports", "advanced-reports",
)
# Visible words made only of digits and punctuation (identifiers such as 24K hold letters and are allowed).
_WESTERN_WORDS = """() => (document.querySelector('#main-content')?.innerText || '').split(/\\s+/)
  .filter(w => /[0-9]/.test(w) && !/[A-Za-z@]/.test(w)).slice(0, 5)"""
_TYPE_PROBE = """() => document.body.insertAdjacentHTML('beforeend',
  '<input id="arProbe" type="number" style="position:fixed;top:0;left:0;z-index:99999">')"""


def sweep_screens(context, report_step):
    page = context.page
    for screen in SCREENS:
        context.goto_route(f"#{screen}")
        page.wait_for_timeout(2500)
        western = page.evaluate(_WESTERN_WORDS)
        report_step(f"Arabic UI: {screen} shows no Western numbers", not western, f"western={western}", screen)
        if screen == "employment":
            months = page.eval_on_selector_all(
                "#salaryTableArea tbody tr td:nth-child(2)", "els => els.map(e => e.innerText)")
            english = [m for m in months if re.search("[A-Za-z]", m)]
            report_step("Arabic UI: salary months are Arabic", not english, f"english={english[:3]}", screen)

    page.evaluate(_TYPE_PROBE)
    page.click("#arProbe")
    page.keyboard.type("١٢٣")
    value = page.input_value("#arProbe")
    page.evaluate("() => document.getElementById('arProbe').remove()")
    report_step("Arabic digits typed in a number field arrive as Western digits", value == "123",
                f"value={value}", "input")
