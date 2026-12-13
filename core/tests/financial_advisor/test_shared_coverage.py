"""P2 regression: every advisor tab uses the ONE shared liquid-assets definition.

Shared definition (see core/services/financial_advisor/shared/coverage.py):
    liquid = cash + banks + certificates (gold excluded)
    coverage = liquid / expense baseline
"""

from django.test import TestCase

from core.services.financial_advisor.shared.coverage import coverage_months


class SharedCoverageMathTests(TestCase):
    def test_coverage_months_rounds_to_one_decimal(self):
        self.assertEqual(coverage_months(6511976.67, 12868.80), 506.0)

    def test_coverage_months_zero_expenses_is_none(self):
        self.assertIsNone(coverage_months(100000.0, 0.0))


class ScenarioPlannerBaselineUsesSharedDefinitionTests(TestCase):
    def test_baseline_coverage_uses_liquid_cash_certificates_not_cash_only(self):
        from unittest import mock

        from django.contrib.auth import get_user_model

        from core.services.financial_advisor.scenario_planner_service import (
            payload_baseline,
        )

        user = get_user_model().objects.create_user("sp_cov", password="x")
        with mock.patch(
            "core.services.financial_advisor.risk_analysis_service.RiskAnalysisService.payload",
            return_value={"risk_score": {"score": 50.0}},
        ):
            service = self._mock_service(
                user=user,
                liquid_cash_certificates_base=900000.0,
                avg_monthly_expenses=30000.0,
            )
            baseline, _ctx = payload_baseline.build_baseline(service)
            # 900,000 / 30,000 = 30.0 — the shared liquid definition, not the cash-only figure.
            self.assertEqual(baseline["cash_coverage_months"], 30.0)

    def _mock_service(self, user, **comp):
        from types import SimpleNamespace

        return SimpleNamespace(
            _net_worth_service=SimpleNamespace(
                certificate_forecast_payload=lambda today=None: {
                    "monthly_salary": 0.0,
                    "monthly_certificate_income": 0.0,
                    "monthly_rental_income": 0.0,
                    "total_monthly_income": 0.0,
                    "avg_monthly_expenses": comp["avg_monthly_expenses"],
                    "cash_balance": 100000.0,
                },
                advisor_components=lambda: {
                    "net_worth_base": 1000000.0,
                    "gold_value_base": 0.0,
                    "liquid_cash_certificates_base": comp[
                        "liquid_cash_certificates_base"
                    ],
                },
            ),
            _get_current_real_debt=lambda: 0.0,
            _forecast_service=SimpleNamespace(
                forecast_with_overrides=lambda *_a, **_k: {
                    "points": [{"month_end": "2027-01-01", "net_worth": 1000000.0}]
                },
            ),
            _goal_service=SimpleNamespace(payload=lambda: {"goals": []}),
            _compute_retirement_readiness=lambda *a, **k: {},
            user=user,
            today=None,
        )


class WhatIfBaselineUsesSharedDefinitionTests(TestCase):
    def test_baseline_cash_coverage_uses_liquid_base_from_current_values(self):
        from core.services.financial_advisor.what_if_simulator_service import (
            payload_phases,
        )

        ctx = self._ctx(liquid_base=900000.0, avg_monthly_expenses=30000.0)
        payload_phases.compute_baseline(ctx)
        self.assertEqual(ctx.baseline_cash_coverage, 30.0)

    def _ctx(self, **values):
        from types import SimpleNamespace

        return SimpleNamespace(
            service=SimpleNamespace(
                _current_values=lambda: None,
                _compute_net_worth_series=lambda *_a: {"points": []},
                _compute_risk_score=lambda *_a: 50.0,
                _baseline_goal_capacity=lambda: 0.0,
            ),
            current={"liquid_base": values["liquid_base"]},
            avg_monthly_expenses=values["avg_monthly_expenses"],
            total_net_worth=1000000.0,
        )
