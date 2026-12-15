"""Guard: pyright type checking must stay real for the Financial Advisor code.

pyrightconfig.json once disabled ~20 rules with "none", which made the
"0 errors" result meaningless. These tests fail if the target rules are
switched off again or the mode is lowered.
"""

import json
from pathlib import Path

from django.test import SimpleTestCase

REPO_ROOT = Path(__file__).resolve().parents[3]
CONFIG = REPO_ROOT / "pyrightconfig.json"

# Rules that must never be disabled in the project config. reportUnknown*
# and reportMissingTypeStubs are off in "basic" mode anyway and are not
# guarded here.
TARGET_RULES = [
    "reportAttributeAccessIssue",
    "reportArgumentType",
    "reportCallIssue",
    "reportReturnType",
    "reportOptionalMemberAccess",
    "reportIndexIssue",
    "reportGeneralTypeIssues",
    "reportOptionalSubscript",
    "reportOperatorIssue",
    "reportAssignmentType",
    "reportSelfClsParameterName",
    "reportConstantRedefinition",
    "reportIncompatibleMethodOverride",
]

REQUIRED_INCLUDES = [
    "core/services/financial_advisor",
    "core/ai_pack",
    "ai/services",
]


class PyrightConfigGuardTests(SimpleTestCase):
    def test_config_exists_and_uses_basic_mode(self):
        self.assertTrue(CONFIG.exists(), "pyrightconfig.json is missing")
        cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
        self.assertEqual(cfg.get("typeCheckingMode"), "basic")

    def test_target_rules_are_not_disabled(self):
        cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
        for rule in TARGET_RULES:
            value = cfg.get(rule)
            self.assertNotIn(
                value,
                ("none", "off", False),
                f"pyright rule {rule} was disabled; type checking is not real anymore",
            )

    def test_all_advisor_folders_are_checked(self):
        cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
        includes = cfg.get("include", [])
        for folder in REQUIRED_INCLUDES:
            self.assertIn(folder, includes, f"{folder} is no longer type-checked")

    def test_venv_resolution_is_configured(self):
        # Without this pyright resolves imports against the wrong interpreter
        # (user site-packages) and Django stubs are ignored.
        cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
        self.assertEqual(cfg.get("venvPath"), ".")
        self.assertEqual(cfg.get("venv"), "venv")
