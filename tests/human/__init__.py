"""Human-like E2E journey: a real browser driven only by clicks and typing.

Rules :
- actions are real mouse/keyboard input; no scripted navigation, no forced clicks;
- page scripts are only used in ``checks.py`` and only to READ the screen;
- any finding is a FAIL, which makes the suite exit non-zero.
- it writes data, so it only runs against the disposable copy made by scripts/run_full_e2e.py.
"""

from tests.human.journey import test_human_journey

__all__ = ["test_human_journey"]
