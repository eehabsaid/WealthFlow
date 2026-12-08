"""Moves the recorded Agent runs from the ai_training_agenttrace table into the trace file, then drops the table.

The copy runs first and the table is only dropped after every row is in the file (the file is read back and counted); a failed copy stops
the migration with the table untouched. Running it again is safe: runs already in the file are skipped by id."""

from django.db import migrations


def copy_rows_to_file(apps, schema_editor):
    from ai.training.trace_store import file_io

    model = apps.get_model("ai_training", "AgentTrace")
    rows = []
    for t in model.objects.using(schema_editor.connection.alias).order_by("id").iterator():
        rows.append({"id": t.pk, "owner_id": t.owner_id, "source": t.source, "case_key": t.case_key, "attempt": t.attempt, "question": t.question,
                     "hint": t.hint, "language": t.language, "model_name": t.model_name, "system_prompt": t.system_prompt, "tools": t.tools,
                     "steps": t.steps, "answer": t.answer, "reason": t.reason, "expected": t.expected, "verdict": t.verdict,
                     "drop_reasons": t.drop_reasons, "elapsed_s": t.elapsed_s, "created_at": t.created_at.isoformat() if t.created_at else None})
    if not rows:
        return
    file_io.merge_rows(rows)
    stored = {r["id"] for r in file_io.read_rows()}
    missing = [r["id"] for r in rows if r["id"] not in stored]
    if missing:
        raise RuntimeError(f"{len(missing)} recorded runs were not written to {file_io.store_path()}; the table was kept.")


class Migration(migrations.Migration):

    dependencies = [
        ("ai_training", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(copy_rows_to_file, migrations.RunPython.noop),
        migrations.DeleteModel(
            name="AgentTrace",
        ),
    ]
