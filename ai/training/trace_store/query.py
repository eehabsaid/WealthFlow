"""A small query layer over the trace file with the calls the training code uses (filter / exclude / order_by / get / first / count /
delete / bulk_update / create). It reads the file once per query and filters in memory: equality and `__in` lookups, `owner` and `pk` aliases."""

from __future__ import annotations

from ai.training.trace_store import file_io


class DoesNotExist(Exception):
    pass


class MultipleObjectsReturned(Exception):
    pass


def _field(name: str) -> str:
    return {"pk": "id", "owner": "owner_id"}.get(name, name)


def _value(name: str, value):
    return getattr(value, "pk", value) if name in ("owner", "pk") else value


def _matches(trace, lookups: dict) -> bool:
    for key, wanted in lookups.items():
        name, _, op = key.partition("__")
        actual, wanted = getattr(trace, _field(name)), _value(name, wanted)
        if op == "in":
            wanted = [getattr(w, "pk", w) if name == "owner" else w for w in wanted]
            if actual not in wanted:
                return False
        elif op:
            raise ValueError(f"Unsupported trace lookup: {key}")
        elif actual != wanted:
            return False
    return True


class TraceQuery:
    def __init__(self, model, traces: list, order: tuple = ()):
        self.model, self._traces, self._order = model, traces, order

    def _new(self, traces):
        return TraceQuery(self.model, traces, self._order)

    def filter(self, **lookups):
        return self._new([t for t in self._traces if _matches(t, lookups)])

    def exclude(self, **lookups):
        return self._new([t for t in self._traces if not _matches(t, lookups)])

    def all(self):
        return self._new(list(self._traces))

    def order_by(self, *names):
        return TraceQuery(self.model, self._traces, names)

    def _ordered(self) -> list:
        out = list(self._traces)
        for name in reversed(self._order or ("-id",)):
            field = _field(name.lstrip("-"))
            out.sort(key=lambda t: (getattr(t, field) is None, getattr(t, field)), reverse=name.startswith("-"))
        return out

    def __iter__(self):
        return iter(self._ordered())

    def __len__(self):
        return len(self._traces)

    def __getitem__(self, index):
        return self._ordered()[index]

    def count(self) -> int:
        return len(self._traces)

    def exists(self) -> bool:
        return bool(self._traces)

    def first(self):
        ordered = self._ordered()
        return ordered[0] if ordered else None

    def get(self, **lookups):
        found = self.filter(**lookups)._traces if lookups else self._traces
        if not found:
            raise DoesNotExist("AgentTrace matching query does not exist.")
        if len(found) > 1:
            raise MultipleObjectsReturned(f"get() returned {len(found)} AgentTrace runs.")
        return found[0]

    def delete(self) -> int:
        ids = {t.id for t in self._traces}
        if ids:
            file_io.change_rows(lambda rows: [r for r in rows if r["id"] not in ids])
        return len(ids)


class TraceManager:
    def __init__(self, model):
        self.model = model

    def _query(self) -> TraceQuery:
        return TraceQuery(self.model, [self.model.from_row(dict(r)) for r in file_io.read_rows()])

    def all(self):
        return self._query()

    def filter(self, **lookups):
        return self._query().filter(**lookups)

    def exclude(self, **lookups):
        return self._query().exclude(**lookups)

    def order_by(self, *names):
        return self._query().order_by(*names)

    def get(self, **lookups):
        return self._query().get(**lookups)

    def first(self):
        return self._query().first()

    def count(self) -> int:
        return len(file_io.read_rows())

    def create(self, **values):
        trace = self.model(**values)
        trace.save()
        return trace

    def bulk_update(self, traces, fields=None) -> int:
        """Replaces the stored line of each run (only `fields` when given) with ONE rewrite of the file."""
        by_id = {t.id: t for t in traces}

        def update(rows):
            for i, row in enumerate(rows):
                if (trace := by_id.get(row["id"])) is not None:
                    new = trace.to_row()
                    rows[i] = {**row, **{f: new[_field(f)] for f in fields}} if fields else new
            return rows

        file_io.change_rows(update)
        return len(by_id)
