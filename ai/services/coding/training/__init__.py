"""Training examples from the dev agent's own runs: the real-task batch (scripts/traj_run.py) and the extractor that turns its logs into examples for
`python manage.py ai_next_version`. Settings of the extractor: coding_agent/traj_training.json (edit it; nothing is hardcoded here)."""

from __future__ import annotations

import json

from ai.services.coding import AGENT_DIR


def settings(name: str = "traj_training.json") -> dict:
    return json.loads((AGENT_DIR / name).read_text(encoding="utf-8"))
