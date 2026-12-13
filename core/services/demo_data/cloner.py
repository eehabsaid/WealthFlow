"""Copies rows with bulk_create, so no balance signal or side effect fires twice."""

from collections import Counter

from django.db import models

from core.services.demo_data.scrub import MONEY_FIELDS, Scrubber


class Cloner:
    def __init__(self, source, target, scrubber: Scrubber):
        self.source, self.target, self.scrub = source, target, scrubber
        self.ids: dict[type, dict[int, int]] = {}
        self.counts: Counter = Counter()

    def copy(self, model, rows, label: str, change=None) -> list:
        """Copies `rows`; `change(old, values)` may override any field before saving."""
        mapping = self.ids.setdefault(model, {})
        created = []
        for old in rows.order_by("pk"):
            values = self._values(model, old)
            if change:
                change(old, values)
            new = model.objects.bulk_create([model(**values)])[0]
            stamps = {f.attname: getattr(old, f.attname) for f in model._meta.fields
                      if getattr(f, "auto_now", False) or getattr(f, "auto_now_add", False)}
            if stamps:  # keep the source history dates
                model.objects.filter(pk=new.pk).update(**stamps)
            mapping[old.pk] = new.pk
            created.append(new)
        self.counts[label] += len(created)
        return created

    def _values(self, model, old) -> dict:
        values = {}
        for field in model._meta.concrete_fields:
            if field.primary_key:
                continue
            value = getattr(old, field.attname)
            if field.is_relation and value is not None:
                if field.name in ("owner", "user", "uploaded_by"):
                    value = self.target.pk
                elif field.related_model in self.ids:
                    value = self.ids[field.related_model].get(value)
            elif field.name in MONEY_FIELDS and isinstance(field, models.DecimalField):
                value = self.scrub.money(value)
            elif isinstance(field, models.TextField) and field.name != "params":
                value = ""  # free text is personal; callers set a safe replacement when needed
            elif isinstance(field, models.CharField) and value:
                value = self.scrub.text(value)
            values[field.attname] = value
        return values

    def match_or_copy(self, model, key_fields: tuple, label: str) -> None:
        """Reuses the target's own lookup rows (same key) and copies only the missing ones."""
        def key(row):
            return tuple(str(getattr(row, f)).lower() for f in key_fields)

        have = {key(row): row.pk for row in model.objects.filter(owner=self.target)}
        mapping = self.ids.setdefault(model, {})
        missing = []
        for row in model.objects.filter(owner=self.source):
            if key(row) in have:
                mapping[row.pk] = have[key(row)]
            else:
                missing.append(row.pk)
        self.copy(model, model.objects.filter(pk__in=missing), label)
