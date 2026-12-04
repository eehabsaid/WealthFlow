"""How the human journey splits screen sizes between parallel browsers."""

import os
from unittest import mock

from django.test import SimpleTestCase

from tests.human.journey import _shards, _workers


class HumanJourneyShardingTests(SimpleTestCase):
    def test_every_screen_size_lands_in_exactly_one_shard(self):
        names = ["a", "b", "c", "d", "e", "f", "g"]
        for count in range(1, 9):
            shards = _shards(names, count)
            self.assertEqual(sorted(sum(shards, [])), sorted(names))
            self.assertTrue(all(shards))

    def test_no_more_browsers_than_screen_sizes(self):
        with mock.patch.dict(os.environ, {"WEALTHFLOW_HUMAN_WORKERS": "9"}):
            self.assertEqual(_workers(3), 3)

    def test_explicit_worker_count_is_respected(self):
        with mock.patch.dict(os.environ, {"WEALTHFLOW_HUMAN_WORKERS": "2"}):
            self.assertEqual(_workers(7), 2)

    def test_default_follows_the_cores_between_two_and_four(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("WEALTHFLOW_HUMAN_WORKERS", None)
            with mock.patch("os.cpu_count", return_value=24):
                self.assertEqual(_workers(7), 4)
            with mock.patch("os.cpu_count", return_value=2):
                self.assertEqual(_workers(7), 2)
            with mock.patch("os.cpu_count", return_value=1):
                self.assertEqual(_workers(7), 2)
