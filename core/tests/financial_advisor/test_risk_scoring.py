from django.test import SimpleTestCase

from core.services.financial_advisor import advisor_config
from core.services.financial_advisor.shared import concentration_score, piecewise


class RiskScoringTests(SimpleTestCase):
    def test_liquidity_curve_has_no_cliff_at_the_target(self):
        points = advisor_config.get_points("RISK_LIQUIDITY_POINTS")
        just_below = piecewise(5.999, points)
        at_target = piecewise(6.0, points)
        self.assertAlmostEqual(just_below, at_target, delta=0.1)
        self.assertEqual(piecewise(0.0, points), 100.0)
        self.assertEqual(piecewise(12.0, points), at_target)

    def test_liquidity_curve_is_monotonic(self):
        points = advisor_config.get_points("RISK_LIQUIDITY_POINTS")
        values = [piecewise(m / 2, points) for m in range(0, 25)]
        self.assertEqual(values, sorted(values, reverse=True))

    def test_concentration_is_continuous_at_the_threshold(self):
        threshold, good = 0.33, 10.0
        self.assertEqual(concentration_score(threshold, threshold, good), good)
        self.assertAlmostEqual(concentration_score(threshold + 0.001, threshold, good), good, delta=0.2)
        self.assertEqual(concentration_score(1.0, threshold, good), 100.0)

    def test_weights_add_up_to_one(self):
        self.assertAlmostEqual(sum(advisor_config.get_dict("RISK_WEIGHTS").values()), 1.0, places=6)

    def test_env_override_is_applied(self):
        import os
        os.environ["WEALTHFLOW_ADVISOR_RISK_LEVEL_LOW_MAX"] = "20"
        try:
            self.assertEqual(advisor_config.get_float("RISK_LEVEL_LOW_MAX"), 20.0)
        finally:
            del os.environ["WEALTHFLOW_ADVISOR_RISK_LEVEL_LOW_MAX"]
