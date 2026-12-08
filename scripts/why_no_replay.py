"""Counts WHY coding task phases fail the replay check (read only, changes nothing). Run: python scripts\\why_no_replay.py"""
import importlib
import re
from collections import Counter

importlib.import_module("agent_cli")  # sets up Django
from ai.dev_agent.ledger.ledger import Ledger
from ai.dev_agent.service import trajectory
from ai.services.coding.training import ledger_examples as le
from ai.services.coding.training import ledger_traj_check as check

proj = le.project()
why, think, phases_total, bad_tasks = Counter(), 0, 0, Counter()
for task_id in Ledger.list_ids(proj):
    try:
        ledger = Ledger.load(proj, task_id)
    except FileNotFoundError:
        continue
    phases = trajectory.phases(trajectory.read_events(ledger.dir / "events.jsonl"))
    for phase in phases:
        if not phase["clean"]:
            continue
        phases_total += 1
        messages = [{"role": m["role"], "content": m["content"]} for m in trajectory.conversation(phase)]
        if any(m["role"] == "assistant" and "<think>" in m["content"] for m in messages):
            think += 1
        problems = check.replay(messages)
        for p in problems:
            why[re.sub(r"message \d+: ", "", p)[:90]] += 1
        if problems:
            bad_tasks[task_id] += 1
print("clean phases looked at:", phases_total)
print("phases with <think> inside an answer:", think)
print("phases failing replay:", sum(bad_tasks.values()))
for text, n in why.most_common(8):
    print(f"  {n:4}  {text}")
