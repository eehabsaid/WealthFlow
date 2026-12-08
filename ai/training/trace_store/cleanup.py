"""A deleted user's recorded runs (their questions and the tool results with their figures) are removed from the trace file too."""

from __future__ import annotations

import logging

logger = logging.getLogger("ai.pipeline")


def delete_user_traces(sender, instance, **kwargs):
    from ai.training.trace_store import AgentTrace, file_io

    try:
        if file_io.read_rows():
            AgentTrace.objects.filter(owner=instance.pk).delete()
    except Exception:   # a locked or unreadable trace file must never stop deleting an account
        logger.exception("[AI-TRACE] could not remove the runs of a deleted user")
