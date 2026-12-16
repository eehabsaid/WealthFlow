"""Static budget guard: the number of justified type-ignore lines may not grow.

pyright is gate-clean (0 errors) on both the Windows and the Linux platform
target, so every remaining ignore is a deliberate stubs/platform workaround.
This test fails if another ignore is added instead of fixing the type error.
"""
import pathlib

from django.test import SimpleTestCase

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCAN_DIRS = ("core", "ai", "tests", "scripts", "wealthflow")
# Built by concatenation so this file does not count its own marker lines.
MARKER = "# type: " + "ignore"
# Justified baseline at the 2026-12 advisor-issues task: 5 in
# core/services/financial_advisor/advisor_config/__init__.py, 1 in
# core/ai_pack/knowledge/data_flows.py, 3 in ai/services/exports/arabic_digits.py,
# 1 in ai/services/runtime_capabilities/hardware.py, 1 in
# ai/services/exports/builders/pdf_contents.py.
BUDGET = 11


def _ignore_lines():
    for name in SCAN_DIRS:
        for path in (ROOT / name).rglob("*.py"):
            for line in path.read_text(encoding="utf-8").splitlines():
                if MARKER in line:
                    yield path.relative_to(ROOT).as_posix(), line.strip()


class TypeIgnoreBudgetTest(SimpleTestCase):
    def test_type_ignore_budget(self):
        lines = list(_ignore_lines())
        self.assertLessEqual(
            len(lines),
            BUDGET,
            f"type: ignore budget exceeded ({len(lines)} > {BUDGET}): {lines}",
        )