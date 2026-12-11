from datetime import date, datetime, timedelta, timezone

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase

from core.models import GoldPriceHistory
from core.services.financial_advisor.performance_series import calendar_moving_average, period_impact, trend_pct
from core.services.financial_advisor.performance_service import PerformanceService

TODAY = date(2026, 12, 9)


class SeriesMathTests(SimpleTestCase):
    def test_moving_average_uses_calendar_days_and_waits_for_a_full_window(self):
        days = [TODAY - timedelta(days=d) for d in (9, 8, 5, 2, 0)]  # gaps: rows are not one per day
        values = [10.0, 20.0, 30.0, 40.0, 50.0]
        ma = calendar_moving_average(days, values, 7)
        self.assertIsNone(ma[0])        # history starts inside the window: no truncated early average
        self.assertEqual(ma[3], 30.0)   # window now fully covered: rows of the last 7 calendar days only (20, 30, 40)
        self.assertEqual(ma[-1], 40.0)  # rows inside the last 7 calendar days: 30, 40, 50
        short = calendar_moving_average(days[3:], values[3:], 7)
        self.assertEqual(short, [None, None])  # history shorter than the window: no truncated "average"

    def test_trend_uses_the_nearest_earlier_snapshot_and_is_none_when_history_is_short(self):
        days = [TODAY - timedelta(days=d) for d in (12, 3, 0)]
        values = [100.0, 110.0, 120.0]
        self.assertEqual(trend_pct(days, values, 7, TODAY), 20.0)   # nearest snapshot at or before 7 days ago = day -12
        self.assertIsNone(trend_pct(days, values, 30, TODAY))        # nothing that old: n/a, never 0.0
        self.assertIsNone(trend_pct([], [], 7, TODAY))

    def test_exposure_impact_is_value_minus_value_before_the_move(self):
        self.assertEqual(period_impact(1200.0, 20.0), 200.0)    # worth 1200 after +20%: it was 1000
        self.assertEqual(period_impact(900.0, -10.0), -100.0)   # worth 900 after -10%: it was 1000
        self.assertIsNone(period_impact(1200.0, None))


class PerformanceServiceTests(TestCase):
    def test_short_gold_history_gives_n_a_trends_and_no_truncated_moving_average(self):
        user = get_user_model().objects.create_user("perf_u", password="x")
        for back in range(10):
            row = GoldPriceHistory.objects.create(carat_24k=1000 + back, carat_21k=875 + back, carat_18k=750 + back)
            GoldPriceHistory.objects.filter(pk=row.pk).update(  # timestamp is auto_now_add
                timestamp=datetime(2026, 12, 9, 12, tzinfo=timezone.utc) - timedelta(days=9 - back)
            )
        gold = PerformanceService(user, today=TODAY).payload()["gold"]
        self.assertIsNotNone(gold["trend_7d"])
        self.assertIsNone(gold["trend_30d"])
        self.assertIsNone(gold["trend_90d"])
        self.assertIsNone(gold["ma_long"])           # 10 days of history cannot support a 30-day average
        self.assertIsNotNone(gold["ma_short"])
        self.assertTrue(all(row["ma_long"] is None for row in gold["timeseries"]))
