"""The generated user guide must document Expense Categories where the live app
shows it: a Settings tab between Languages and Companies (EN and AR guides)."""
import os
import sys
import unittest

sys.path.insert(
    0,
    os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "scripts"),
)

from generate_user_guide_lib.content import SECTIONS
from generate_user_guide_ar_lib.content import SECTIONS as AR_SECTIONS


def _titles(sections):
    return [s["title"] for s in sections]


def _numbers(sections):
    return [int(s["number"]) for s in sections]


class UserGuideOrderTests(unittest.TestCase):
    def _check_category_position(self, sections, category, before, after):
        titles = _titles(sections)
        self.assertEqual(titles.count(category), 1)
        idx = titles.index(category)
        self.assertEqual(titles[idx - 1], before)
        self.assertEqual(titles[idx + 1], after)

    def test_en_expense_categories_is_a_settings_tab_between_languages_and_companies(self):
        self._check_category_position(SECTIONS, "Expense Categories", "Languages", "Companies")

    def test_ar_expense_categories_is_a_settings_tab_between_languages_and_companies(self):
        self._check_category_position(AR_SECTIONS, "فئات المصروفات", "اللغات", "الشركات")

    def test_section_numbers_stay_sequential(self):
        for sections in (SECTIONS, AR_SECTIONS):
            self.assertEqual(_numbers(sections), list(range(1, len(sections) + 1)))


if __name__ == "__main__":
    unittest.main()
