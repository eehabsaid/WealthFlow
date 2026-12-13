"""API client, date helpers and the ids shared between the demo data steps."""

import json
from collections import Counter
from datetime import date

from dateutil.relativedelta import relativedelta
from django.test import Client


class DemoDataError(Exception):
    """A request the application refused; the whole run is rolled back."""


class DemoContext:
    def __init__(self, user, today: date | None = None):
        self.user = user
        self.today = today or date.today()
        self.client = Client(HTTP_HOST="localhost")
        self.client.force_login(user)
        self.counts: Counter = Counter()
        self.ids: dict = {}

    def day(self, months_ago: int, day: int = 1) -> date:
        """A day in the month `months_ago` before today's month (negative = future)."""
        return self.today + relativedelta(months=-months_ago, day=day)

    def iso(self, months_ago: int, day: int = 1) -> str:
        return self.day(months_ago, day).isoformat()

    def ahead(self, days: int) -> str:
        return (self.today + relativedelta(days=days)).isoformat()

    def call(self, method: str, url: str, payload=None, label: str = ""):
        send = getattr(self.client, method)
        response = send(url, data=json.dumps(payload or {}), content_type="application/json")
        return self._result(response, url, label)

    def post(self, url: str, payload=None, label: str = ""):
        return self.call("post", url, payload, label)

    def put(self, url: str, payload=None, label: str = ""):
        return self.call("put", url, payload, label)

    def upload(self, url: str, fields: dict, label: str):
        return self._result(self.client.post(url, data=fields), url, label)

    def _result(self, response, url: str, label: str):
        if response.status_code >= 300:
            raise DemoDataError(f"{url} -> {response.status_code}: {response.content[:300]!r}")
        if label:
            self.counts[label] += 1
        return response.json()
