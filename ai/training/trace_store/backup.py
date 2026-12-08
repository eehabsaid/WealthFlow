"""The trace file inside a `.wfbackup`: written as `files/agent_trace_store.jsonl`, merged back by `restore_data`.

Database ids differ between servers, so every run carries `__owner__username` and is matched to the local user by username on restore.
A run already in the file (same owner, source, question key, attempt, time and question) is skipped, or replaced with --overwrite; a run
that is new gets a fresh id. Older backups hold the same runs as the table entry `79_agenttrace.json`; it is read the same way."""

from __future__ import annotations

import json

from django.contrib.auth import get_user_model

from ai.training.trace_store import file_io

ENTRY = "files/agent_trace_store.jsonl"
LEGACY_TABLE_ENTRY = "79_agenttrace.json"


def _signature(row: dict, owner_id) -> tuple:
    return (owner_id, row.get("source"), row.get("case_key"), row.get("attempt"), row.get("created_at"), row.get("question"))


def export_bytes() -> tuple[bytes, int]:
    names = dict(get_user_model().objects.values_list("pk", "username"))
    rows = [{**row, "__owner__username": names.get(row.get("owner_id"))} for row in file_io.read_rows()]
    return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8"), len(rows)


def parse_entry(name: str, data: bytes) -> list[dict]:
    text = data.decode("utf-8")
    if name == LEGACY_TABLE_ENTRY:
        return json.loads(text).get("rows", [])
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def restore_rows(rows: list[dict], *, overwrite: bool = False, dry_run: bool = False) -> dict:
    """Merges backed-up runs into the trace file. Returns {"added", "skipped", "no_user"}."""
    users = {name: pk for pk, name in get_user_model().objects.values_list("pk", "username")}
    result = {"added": 0, "skipped": 0, "no_user": 0}
    prepared = []
    for row in rows:
        username = row.get("__owner__username")
        owner_id = users.get(username) if username else row.get("owner_id")
        if owner_id is None or (username and username not in users):
            result["no_user"] += 1
            continue
        prepared.append(({k: v for k, v in row.items() if not k.startswith("__")}, owner_id))
    if dry_run:
        result["added"] = len(prepared)
        return result

    def merge(current):
        seen = {_signature(r, r.get("owner_id")): i for i, r in enumerate(current)}
        next_id = max((r["id"] for r in current), default=0) + 1
        for row, owner_id in prepared:
            key = _signature(row, owner_id)
            if key in seen:
                if overwrite:
                    current[seen[key]] = {**row, "id": current[seen[key]]["id"], "owner_id": owner_id}
                    result["added"] += 1
                else:
                    result["skipped"] += 1
                continue
            current.append({**row, "id": next_id, "owner_id": owner_id})
            seen[key] = len(current) - 1
            next_id += 1
            result["added"] += 1
        return current

    file_io.change_rows(merge)
    return result
