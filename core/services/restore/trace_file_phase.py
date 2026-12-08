"""
NOTE: Part of the restore package split (see __init__.py for the 200-line-per-file convention).

trace_file_phase.py: the recorded Agent runs are a file (ai/training/output/agent_trace_store.jsonl), not a table. A backup holds them as
`files/agent_trace_store.jsonl` (older backups as the table entry `79_agenttrace.json`); this phase merges them into the local trace file.
"""

from __future__ import annotations

from core.services.restore.context import RestoreRunContext


def restore_trace_file(zf, names: list[str], ctx: RestoreRunContext) -> None:
    from ai.training.trace_store import backup

    if ctx.tables_filter and "agenttrace" not in ctx.tables_filter:
        return
    entry = backup.ENTRY if backup.ENTRY in names else (backup.LEGACY_TABLE_ENTRY if backup.LEGACY_TABLE_ENTRY in names else None)
    if entry is None:
        return
    rows = backup.parse_entry(entry, zf.read(entry))
    result = backup.restore_rows(rows, overwrite=ctx.overwrite, dry_run=ctx.dry_run)
    detail = f"added={result['added']:>5}  skipped={result['skipped']:>5}  no_user={result['no_user']:>5}"
    ctx.stdout.write(f"  OK    {'AgentTrace (file)'.ljust(35)}  {detail}")
