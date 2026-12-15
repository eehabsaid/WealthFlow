"""Regression tests for the Financial Advisor final clean-up (coverage months, liquid assets, counts, literals, caching)."""
import ast
import json
import re
from datetime import date
from pathlib import Path
from unittest import mock

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase

from core.models import BalanceEntry, Currency, Expense
from core.services.financial_advisor import registry
from core.services.financial_advisor.shared.coverage import coverage_months

ROOT = Path(settings.BASE_DIR)
I18N = ROOT / "static" / "i18n"
ADVISOR_JS = ROOT / "static" / "js" / "financial_advisor"


class CoverageMonthsTests(TestCase):
    def setUp(self):
        egp = Currency.objects.get_or_create(code="EGP", defaults={"symbol": "E", "name": "Pound"})[0]
        self.user = get_user_model().objects.create_user("cov_u", password="x")
        BalanceEntry.objects.create(owner=self.user, title="Wallet", balance_type="cash", currency=egp, amount=50000)
        for month in (9, 10, 11):
            Expense.objects.create(owner=self.user, date=date(2026, month, 5), year=2026, month=month, amount=1000, amount_base=1000)
        self.client.login(username="cov_u", password="x")

    def _get(self, name):
        response = self.client.get(f"/api/financial-advisor/{name}/")
        self.assertEqual(response.status_code, 200, name)
        return response.json()

    def test_function_rules(self):
        self.assertEqual(coverage_months(5000, 1000), 5.0)
        self.assertEqual(coverage_months(-10, 1000), 0.0)
        self.assertIsNone(coverage_months(5000, 0))

    def test_same_coverage_number_in_every_payload(self):
        expected = self._get("data-basis")["emergency_fund_months"]
        self.assertGreater(expected, 0)
        overview = self._get("overview")
        self.assertEqual(overview["kpis"]["emergency_months"], expected)
        self.assertEqual(overview["executive_summary"]["emergency_months"], expected)
        self.assertEqual(self._get("portfolio-optimizer")["expense_baseline"]["emergency_fund_months"], expected)
        what_if = self._get("what-if-simulator")
        self.assertEqual(what_if["baseline"]["cash_coverage_months"], expected)
        self.assertEqual(what_if["adjusted"]["cash_coverage_months"], expected)
        self.assertEqual(self._get("scenario-planner/compare")["baseline"]["cash_coverage_months"], expected)

    def test_overview_liquid_assets_is_the_shared_figure_and_parts_are_exposed(self):
        basis = self._get("data-basis")
        kpis = self._get("overview")["kpis"]
        self.assertEqual(kpis["liquid_assets"], basis["liquid_assets"]["amount"])
        for key in ("gold_assets", "fixed_assets", "total_net_worth"):
            self.assertIn(key, kpis)

    def test_goal_counts_are_integers_and_all_four_states_are_sent(self):
        goals = self._get("overview")["goals"]
        for key in ("total", "completed", "on_track", "needs_attention", "delayed"):
            self.assertIsInstance(goals[key], int, key)
        for paragraph in self._get("overview")["executive_summary"]["recommendation_paragraphs"]:
            for name in ("on_track", "total"):
                if name in paragraph.get("params", {}):
                    self.assertIsInstance(paragraph["params"][name], int, paragraph)


class AnswerCacheTests(TestCase):
    def test_nested_cache_shares_one_calculation_per_answer(self):
        user = get_user_model().objects.create_user("cache_nested", password="x")
        calls = []
        provider = {"overview": lambda o, t: calls.append(1) or {"n": 1}, "risk_analysis": lambda o, t: calls.append(2) or {"n": 2}}
        with mock.patch.dict(registry.ADVISOR_SERVICE_PROVIDERS, provider):
            with registry.advisor_request_cache():  # the whole answer
                registry.get_financial_advisor_payload("overview", user)
                with registry.advisor_request_cache():  # the context builder's own block
                    registry.get_financial_advisor_payload("overview", user)
                    registry.get_financial_advisor_payload("risk_analysis", user)
                registry.get_financial_advisor_payload("risk_analysis", user)  # a tool call later in the same answer
        self.assertEqual(sorted(calls), [1, 2])


class LiteralAndCatalogTests(TestCase):
    def test_i18n_files_share_the_same_keys(self):
        files = {lang: json.loads((I18N / f"{lang}.json").read_text(encoding="utf-8")) for lang in ("en", "ar", "fr", "de")}
        for lang, data in files.items():
            self.assertEqual(set(data), set(files["en"]), lang)

    def test_ai_user_messages_have_four_languages_with_the_same_fields(self):
        from ai.services.user_messages import _MESSAGES

        for key, table in _MESSAGES.items():
            self.assertEqual(set(table), {"en", "ar", "fr", "de"}, key)
            fields = {lang: set(re.findall(r"\{(\w+)\}", text)) for lang, text in table.items()}
            self.assertEqual(len({frozenset(f) for f in fields.values()}), 1, key)

    def test_no_currency_codes_or_threshold_literals_in_advisor_services(self):
        offenders = []
        for path in (ROOT / "core" / "services" / "financial_advisor").rglob("*.py"):
            if "advisor_config" in path.parts:
                continue
            tree = ast.parse(path.read_text(encoding="utf-8"))
            docstrings = {id(n.body[0].value) for n in ast.walk(tree) if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr)}
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docstrings and re.fullmatch(r"(USD|EUR|EGP|SAR|AED|GBP|KWD|QAR)", node.value):
                    offenders.append(f"{path.name}:{node.lineno}:{node.value}")
        self.assertEqual(offenders, [])

    def test_scoring_thresholds_come_from_config(self):
        source = (ROOT / "core/services/financial_advisor/portfolio_optimizer_service/scoring.py").read_text(encoding="utf-8")
        self.assertNotIn("score >= 85", source)
        self.assertNotIn("asset_classes_owned >= 2", source)

    def test_pyright_config_does_not_depend_on_a_machine_specific_venv(self):
        config = json.loads((ROOT / "pyrightconfig.json").read_text(encoding="utf-8"))
        # Venv resolution must stay RELATIVE (portable across machines). Without
        # venvPath/venv, pyright resolves imports against user site-packages and
        # silently ignores the project venv's django-stubs (182 real errors return).
        self.assertEqual(config.get("venvPath"), ".")
        self.assertEqual(config.get("venv"), "venv")


class FilesAndFrontendGuards(TestCase):
    TOUCHED = (
        "core/services/financial_advisor/advisor_config", "scripts/generate_user_guide_lib", "scripts/generate_user_guide_ar_lib", "scripts/generate_user_guide.py", "scripts/generate_user_guide_ar.py",
        "scripts/run_full_e2e.py", "scripts/run_full_e2e_lib", "core/services/financial_advisor/performance_service.py",
        "core/services/financial_advisor/overview_service/__init__.py", "ai/views/settings/ai_settings_save_helpers",
        "ai/views/ai_chat/ai_chat_core_views/__init__.py", "ai/services/user_messages.py", "static/js/financial_advisor/format.js",
    )

    def test_touched_files_stay_within_200_lines(self):
        for rel in self.TOUCHED:
            path = ROOT / rel
            files = list(path.rglob("*.py")) if path.is_dir() else [path]
            for file in files:
                lines = sum(1 for _ in file.open(encoding="utf-8"))
                self.assertLessEqual(lines, 200, f"{rel}: {file.name} has {lines} lines")

    def test_advisor_percentages_use_the_shared_formatter(self):
        pattern = re.compile(r"\$\{(?:fmtpresent|fmt)\([^`]*\)\}%")
        offenders = [str(p.relative_to(ROOT)) for p in ADVISOR_JS.rglob("*.js") if pattern.search(p.read_text(encoding="utf-8"))]
        self.assertEqual(offenders, [])

    def test_user_entered_names_are_isolated_for_bidi(self):
        card = (ADVISOR_JS / "overview" / "overview_cards_row3.js").read_text(encoding="utf-8")
        self.assertIn("faNameHtml(wealthGrowth.top_appreciating_asset.name)", card)
        self.assertIn("faSignedPct", card)
        formatter = (ADVISOR_JS / "format.js").read_text(encoding="utf-8")
        self.assertIn("\\u2066", formatter)
        self.assertIn("<bdi", formatter)


class CoverageRoundingTests(TestCase):
    def test_every_payload_rounds_coverage_to_one_decimal_with_an_awkward_ratio(self):
        egp = Currency.objects.get_or_create(code="EGP", defaults={"symbol": "E", "name": "Pound"})[0]
        user = get_user_model().objects.create_user("cov_round", password="x")
        BalanceEntry.objects.create(owner=user, title="Wallet", balance_type="cash", currency=egp, amount=66144)
        for month in (9, 10, 11):
            Expense.objects.create(owner=user, date=date(2026, month, 5), year=2026, month=month, amount=100, amount_base=100)
        self.client.login(username="cov_round", password="x")
        get = lambda name: self.client.get(f"/api/financial-advisor/{name}/").json()  # noqa: E731
        shown = {
            get("data-basis")["emergency_fund_months"],
            get("overview")["kpis"]["emergency_months"],
            get("portfolio-optimizer")["expense_baseline"]["emergency_fund_months"],
        }
        self.assertEqual(shown, {661.4})
