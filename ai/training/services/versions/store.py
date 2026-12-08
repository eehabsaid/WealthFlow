"""The saved examples (approved.jsonl): they stay even if the trace file is emptied to save space.

Sources: Agent runs that passed the code judges (approved), real chats and dev-agent task logs (you approve each one)."""

from __future__ import annotations

import hashlib
import json
import os
from collections import Counter
from typing import Callable

from ai.services.coding.training import ledger_review, ledger_traj
from ai.training.models import AgentTrace
from ai.training.services import export

APPROVED, REJECTED, PENDING = "approved", "rejected", "pending"
SHOWN_CHARS = 1500


def line_key(example: dict) -> str:
    """Same conversation, same key: used to skip examples already saved or already trained."""
    return hashlib.sha256(json.dumps(example["messages"], sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def store_path(folder: str) -> str:
    return os.path.join(folder, "approved.jsonl")


def load_store(folder: str) -> dict[str, dict]:
    rows = {}
    if os.path.isfile(store_path(folder)):
        with open(store_path(folder), encoding="utf-8") as fh:
            for line in fh:
                if line.strip():
                    row = json.loads(line)
                    rows[row["key"]] = row
    return rows


def save_store(folder: str, rows: dict[str, dict]) -> None:
    os.makedirs(folder, exist_ok=True)
    temporary = store_path(folder) + ".tmp"
    with open(temporary, "w", encoding="utf-8") as fh:
        for row in rows.values():
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    os.replace(temporary, store_path(folder))


def _trace_candidates(user):
    for trace in export.kept_traces(user):
        yield "judged", APPROVED, {"messages": export.to_messages(trace), "tools": trace.tools}, ""
    chats = AgentTrace.objects.filter(owner=user, source=AgentTrace.SOURCE_CHAT, verdict=AgentTrace.PENDING).order_by("id")
    for trace in chats:
        if trace.answer.strip():
            yield "chat", PENDING, {"messages": export.to_messages(trace), "tools": trace.tools}, ""


def _task_candidates(log: Callable[[str], None]):
    decided, found = ledger_review.load_rows("traj"), ledger_traj.extract()
    stats = found.get("stats") or {}
    unused = ", ".join(f"{key.split(':', 1)[1]} x{count}" for key, count in sorted(stats.items()) if key.startswith("dropped:"))
    log(f"Dev-agent tasks: {stats.get('tasks', 0)} found, {len(found['candidates'])} usable examples." + (f" Not used: {unused}." if unused else ""))
    for example in found["candidates"]:
        old = decided.get(example["key"])
        line = {"messages": example["messages"], **({"tools": example["tool_specs"]} if "tool_specs" in example else {})}
        yield "task", old["decision"] if old else PENDING, line, example["task_kind"]


def collect(user, folder: str, log: Callable[[str], None] = print) -> dict:
    rows, added = load_store(folder), Counter()
    for source, decision, example, kind in [*_trace_candidates(user), *_task_candidates(log)]:
        key = line_key(example)
        if key not in rows:
            rows[key] = {"key": key, "source": source, "decision": decision, "example": example}
            added[source] += 1
        if kind:
            rows[key]["task_kind"] = kind
    save_store(folder, rows)
    totals = Counter(row["decision"] for row in rows.values())
    log(f"New: {added['judged']} judged runs, {added['chat']} chats, {added['task']} task logs. "
        f"Saved in total: {totals[APPROVED]} approved, {totals[PENDING]} waiting for you, {totals[REJECTED]} rejected.")
    return dict(totals)


def approve_checked(folder: str, log: Callable[[str], None] = print) -> int:
    """Approves the waiting dev-agent examples of code changes whose checks PASSED. Answers to questions have no such proof: they stay for `review`."""
    rows = load_store(folder)
    ready = [row for row in rows.values() if row["decision"] == PENDING and row.get("task_kind") == "patch"]
    for row in ready:
        row["decision"] = APPROVED
    save_store(folder, rows)
    left = sum(1 for row in rows.values() if row["decision"] == PENDING)
    log(f"Approved {len(ready)} dev-agent examples whose checks passed. Still waiting for you: {left}.")
    return len(ready)


def _preview(row: dict) -> str:
    messages = row["example"]["messages"]
    question = next((m.get("content", "") for m in messages if m["role"] == "user"), "")
    tools = sum(1 for m in messages if m["role"] == "tool" or str(m.get("content", "")).startswith("TOOL RESULT"))
    return (f"\n--- {row['source']} ({tools} tool results)\nQUESTION: {question[:SHOWN_CHARS]}\n"
            f"ANSWER: {str(messages[-1].get('content') or messages[-1].get('tool_calls', ''))[:SHOWN_CHARS]}")


def review(folder: str, ask: Callable[[str], str] = input, log: Callable[[str], None] = print) -> None:
    """One by one: y = use it for training, n = never use it, Enter = decide later, q = stop. Every answer is saved at once."""
    rows = load_store(folder)
    waiting = [row for row in rows.values() if row["decision"] == PENDING]
    for number, row in enumerate(waiting, 1):
        log(_preview(row))
        reply = ask(f"[{number}/{len(waiting)}] Use for training? y / n / Enter = later / q = stop: ").strip().lower()
        if reply == "q":
            break
        if reply in ("y", "n"):
            row["decision"] = APPROVED if reply == "y" else REJECTED
            save_store(folder, rows)
