"""One recorded Agent-mode run, kept in the trace file (not in the database) for training-data export.

`steps` is [{"tool", "arguments", "result"}] in call order, with the tool text exactly as the model saw it.
`expected` is what code computed from the owner's rows for a generated question (None for a real chat).
`verdict` is set only by the automatic judges: pending -> kept | dropped (drop_reasons says why).
The app's AI tools can never read it: the file is outside the database and outside every `core` model."""

from __future__ import annotations

from datetime import datetime

from django.utils import timezone

from ai.training.trace_store import file_io
from ai.training.trace_store.query import DoesNotExist, TraceManager

FIELDS = ("id", "owner_id", "source", "case_key", "attempt", "question", "hint", "language", "model_name", "system_prompt", "tools", "steps",
          "answer", "reason", "expected", "verdict", "drop_reasons", "elapsed_s", "created_at")
DEFAULTS = {"owner_id": None, "source": "chat", "case_key": "", "attempt": 1, "question": "", "hint": "", "language": "", "model_name": "",
            "system_prompt": "", "tools": list, "steps": list, "answer": "", "reason": "", "expected": None, "verdict": "pending",
            "drop_reasons": list, "elapsed_s": 0}


class AgentTrace:
    PENDING, KEPT, DROPPED = "pending", "kept", "dropped"
    SOURCE_GENERATED, SOURCE_CHAT, SOURCE_EVAL = "generated", "chat", "eval"   # eval = model test runs: never exported for training
    DoesNotExist = DoesNotExist

    def __init__(self, **values):
        if "owner" in values:
            owner = values.pop("owner")
            values["owner_id"] = getattr(owner, "pk", owner)
        unknown = set(values) - set(FIELDS)
        if unknown:
            raise TypeError(f"AgentTrace got unknown fields: {sorted(unknown)}")
        for name in FIELDS:
            default = DEFAULTS.get(name)
            setattr(self, name, values[name] if name in values else (default() if callable(default) else default))
        if isinstance(self.created_at, str):
            self.created_at = datetime.fromisoformat(self.created_at)

    @property
    def pk(self):
        return self.id

    @property
    def owner(self):
        from django.contrib.auth import get_user_model

        return get_user_model().objects.filter(pk=self.owner_id).first() if self.owner_id is not None else None

    def to_row(self) -> dict:
        row = {name: getattr(self, name) for name in FIELDS}
        row["created_at"] = self.created_at.isoformat() if self.created_at else None
        return row

    @classmethod
    def from_row(cls, row: dict) -> "AgentTrace":
        return cls(**{k: v for k, v in row.items() if k in FIELDS})

    def save(self, update_fields=None):
        """First save adds the run to the file; later saves replace its line (only `update_fields` when given)."""
        if self.id is None:
            self.created_at = self.created_at or timezone.now()
            self.id = file_io.append_row(self.to_row())["id"]
            return
        AgentTrace.objects.bulk_update([self], update_fields)

    def delete(self):
        AgentTrace.objects.filter(pk=self.id).delete()

    def __str__(self):
        return f"AgentTrace#{self.pk} {self.verdict}"

    __repr__ = __str__


AgentTrace.objects = TraceManager(AgentTrace)
