"""The temperature policy: purpose values, the cap, the Settings override, and that no call site hardcodes a number."""
import re
from pathlib import Path
from unittest.mock import patch

from django.test import SimpleTestCase, TestCase

from ai.integrations.ai_provider.ollama_options import build_options
from ai.utils import temperature_policy as policy
from ai.utils.temperature_policy import temperature_for, temperature_ladder

AI_ROOT = Path(__file__).resolve().parents[1]
LITERAL = re.compile(r"\btemperature\s*=\s*\d")
EXEMPT_DIRS = ("tests", "views/settings", "training")   # settings screens store the number; training/evaluate.py calls Ollama over plain HTTP


class TemperaturePolicyTests(SimpleTestCase):
    def test_each_purpose_has_its_value(self):
        expected = {"extraction": 0.0, "memory": 0.0, "tool_call": 0.1, "code": 0.1, "translate": 0.1, "analysis": 0.2, "writing": 0.4, "brainstorm": 0.7}
        for purpose, value in expected.items():
            self.assertEqual(temperature_for(purpose), value, purpose)

    def test_no_purpose_or_unknown_purpose_uses_the_fallback(self):
        self.assertEqual(temperature_for(), 0.2)
        self.assertEqual(temperature_for("nonsense"), 0.2)

    def test_default_writing_and_brainstorm_follow_the_saved_setting(self):
        for purpose in (None, "default", "writing", "brainstorm"):
            self.assertEqual(temperature_for(purpose, "0.5"), 0.5, purpose)
            self.assertEqual(temperature_for(purpose, 0), 0.0, purpose)

    def test_blank_invalid_or_out_of_range_setting_is_ignored(self):
        for bad in (None, "", "abc", -1, 2.5):
            self.assertEqual(temperature_for("writing", bad), 0.4, bad)
            self.assertEqual(temperature_for(None, bad), 0.2, bad)

    def test_other_purposes_ignore_the_setting(self):
        for purpose in ("extraction", "memory", "tool_call", "code", "translate", "analysis"):
            self.assertEqual(temperature_for(purpose, 1.5), temperature_for(purpose), purpose)

    def test_cap_holds_even_if_a_table_value_is_raised(self):
        with patch.dict(policy.TEMPERATURES, {"code": 0.9, "tool_call": 0.8, "extraction": 1.0, "memory": 0.6}):
            for purpose in ("code", "tool_call", "extraction", "memory"):
                self.assertEqual(temperature_for(purpose, 1.5), policy.CAP, purpose)

    def test_ladders_start_strict_and_only_loosen(self):
        for name in policy.LADDERS:
            ladder = temperature_ladder(name)
            self.assertEqual(ladder[0], 0.1)
            self.assertEqual(list(ladder), sorted(ladder))

    def test_no_call_site_hardcodes_a_temperature(self):
        found = []
        for path in AI_ROOT.rglob("*.py"):
            rel = path.relative_to(AI_ROOT).as_posix()
            if path.name == "temperature_policy.py" or any(rel.startswith(d + "/") or f"/{d}/" in f"/{rel}" for d in EXEMPT_DIRS):
                continue
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                if LITERAL.search(line):
                    found.append(f"{rel}:{number}: {line.strip()}")
        self.assertEqual(found, [], "use temperature_for(<purpose>) instead of a number")


class BuildOptionsTemperatureTests(TestCase):
    def _temperature(self, kwargs, user_options):
        with patch("ai.models.AISetting.get", return_value=None):
            return build_options(kwargs, user_options)["temperature"]

    def test_explicit_value_wins_and_zero_is_kept(self):
        self.assertEqual(self._temperature({"temperature": 0}, {"temperature": "0.9"}), 0.0)
        self.assertEqual(self._temperature({"temperature": 0.3}, {}), 0.3)

    def test_unset_follows_the_saved_setting(self):
        self.assertEqual(self._temperature({}, {"temperature": "0.5"}), 0.5)

    def test_unset_and_unsaved_uses_the_policy_fallback_not_0_7(self):
        self.assertEqual(self._temperature({}, {}), 0.2)
