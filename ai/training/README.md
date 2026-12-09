# ai_training

Everything for teaching the local model lives here. There is one way to train: the **next version** of the model you use.

## Next version (`python manage.py ai_next_version`)

Each version is `<model name>-vN` (for example `qwen3.8:27b-wealthflow-v3`) and needs no new profile or code.

```powershell
python manage.py ai_next_version                      # collect, review, train
python manage.py ai_next_version --stages collect     # only save new examples
python manage.py ai_next_version --stages evaluate    # test the new version against the one in Settings (hours)
```
- **collect** saves into `<work_dir>\wealthflow_versions\approved.jsonl`: Agent runs that passed the code judges (approved), real chats and
  dev-agent task logs (waiting for you). Once collected, the trace file can be emptied.
- **review** shows each waiting example: `y` use, `n` never use, Enter later, `q` stop.
- **train** continues from the model selected in Settings > AI Advisor, replays that version's `train.jsonl`, needs at least `min_traces`
  new approved examples, and registers `qwen3.8:27b-wealthflow-vN`. Nothing is overwritten and Settings is never switched.
- Keep the `run-wealthflow...` folder of the version you use. Settings: `profiles/next.json`.
- An example that states a figure without any lookup (and is not about code) is never trained; see `removed_figures.jsonl`.
- `evaluate` writes `eval_report.txt`, never switches the model, and uses its own larger frozen test set (`eval_per_category` in `profiles/next.json`), kept in `<work_dir>\wealthflow_versions\benchmark`.
- AI memory notes are not training data: the app looks them up at question time.
- The new model always gets `PARAMETER num_gpu 99`. After it is created the command prints `Checked: ...`, or a `WARNING` with the command to check it.

## Asking new questions (`python manage.py ai_training`)

Builds questions from the live app and your data, asks the model (twice each), judges every run with code and writes `output/agent_traces.jsonl`,
`agent_runs.xlsx` and `report.txt`. It never trains; `ai_next_version --stages collect` picks up the proven answers.

Options: `--limit N`, `--user NAME`, `--fresh`, `--category overview,cash_flow,ambiguous`, `--stages collect,rejudge`.

## What is asked and how it is judged

Questions come from the live app and your data, never from a fixed list: `services/tables.py` (every table the Agent may read: count, total, per currency, last 3,
month total; test kinds: highest, lowest, average, last 5, count in a year) and `services/families/` (net worth and its parts, Cash Flow projection, certificate
principal and interest, bank balances and interest, transfers and currency exchanges, salary/per-diem/rent income and expenses, asset equity and furniture costs,
expense categories and subcategories, month and year comparisons, budgets and goals, numeric what-ifs, explanations with their records, data-quality counts, vague
questions). Relational totals keep amounts in their recorded currency or use the app's base-currency fields/services; uncomparable amounts are skipped.
Training and evaluation families use disjoint keys and frozen test wording is blocked from training. Wording: frames in
`services/frames_en|ar|fr|de.py`, every noun from the app's own translation files (`phrasing.py`); a label the app cannot translate gives no question.
`taxonomy.py` maps tables to the 16 categories and lists what the app cannot do (no reconciliation function, no general debts/installments module, no
income table besides salary/per diem/rent, no anomaly screen). Near-duplicate wording is removed. Each case carries category, language, level and judge.

Judges (code only): figures from real rows, tool use, no leaked reasoning, language (Arabic by script; French/German/English by the app's own translation
words, French/German answers must be CONFIRMED), and for vague questions the "clarify" judge (answer asks a question and states no figure of its own).
Not provable by code: the quality of explanations and what-if reasoning, whether a clarifying question is a good one, anomalies the model did not mention.

The test questions are frozen and never appear in training (own kinds, wording blocked). Figures are recomputed from live data every run.

Privacy: everything stays on your PC. `output/` is git-ignored; reports and logs contain counts only (no figures); the dataset and the Excel files hold your real
wording and figures, so never share them.

## Real dev-agent tasks

New task logs are what `ai_next_version` learns coding from.

    .\scripts\traj_run.ps1 --dry-run        # what would run (nothing is run)
    .\scripts\traj_run.ps1 --count 5        # first test
    .\scripts\traj_run.ps1                  # everything not done yet; Ctrl+C is safe, run again to continue

`scripts/traj_tasks.json` is made by `python scripts/traj_make_tasks.py` from the code itself: files no earlier task used, patches only in files whose checks can
reach VERIFIED and never in money, salary, billing or login code. Each task runs through the real `python -m ai.dev_agent run` with the model of your Settings, in a
throw-away copy of the repo (`<work_dir>\traj_batch`), so your files never change; the finished task folder is copied into `coding_agent/tasks`.

A task phase becomes an example only if it finished cleanly, passed its checks, touched no protected file, fits the trainer's length and the repo still matches
what the task saw. Settings: `coding_agent/traj_training.json`.

## Vision export and image smoke test

The base model is a vision-language model. Training keeps its vision layers frozen; export requires both the merged model GGUF and Unsloth's `mmproj` GGUF.
Ollama registration imports them as separate `FROM` layers ([GGUF import format](https://docs.ollama.com/import)). If the projector or processor files are
missing, registration is blocked instead of creating a text-only model, and an existing model name is never overwritten.

After a version is registered, test it with a local image:

```powershell
$imagePath = "C:\path\to\image.png"
$image = [Convert]::ToBase64String([IO.File]::ReadAllBytes($imagePath))
$body = @{
    model = "qwen3.8:27b-wealthflow-v3"
    stream = $false
    messages = @(@{
        role = "user"
        content = "Describe what is visible in this image."
        images = @($image)
    })
} | ConvertTo-Json -Depth 6
Invoke-RestMethod -Uri "http://localhost:11434/api/chat" -Method Post -ContentType "application/json" -Body $body
```

## Folders

- `trace_store/` AgentTrace (recorded runs, kept in `output/agent_trace_store.jsonl`, one run per line; replaces the old `ai_training_agenttrace` table)  `models/` (re-export)  `migrations/`  `management/commands/` `ai_next_version` and `ai_training`
- `services/` (Windows side) recorder, judges, generator, runner, export, inspect_file, preflight, train_stage, ollama_stage, wsl, pipeline, testset, evaluate, versions, eval_report, ollama_ctl
- `trainer/` (runs inside WSL2, no Django) render, train, export_gguf, setup_env.sh (builds the CUDA 13.4 environment, then runs check_env.py), check_env.py  `tests/`  `output/` (git-ignored)

Hook into the app: one call in `ai/views/ai_chat/chat_pipeline/agent_pipeline.py`. Real chats are recorded only if the
sysadmin setting `ai_trace_recording` is true.

## Where the recorded runs live

Every recorded Agent run (AgentTrace) is one line of `ai/training/output/agent_trace_store.jsonl`; there is no database table any more. New runs
(the training questions, the model test, real chats when `ai_trace_recording` is on) are appended to the same file. `python manage.py migrate`
copies the runs that were in the old table into the file first and only then drops the table. Set `WEALTHFLOW_TRACE_STORE` to use another path.
The file is written under a lock file and rewritten through a temporary file, so a stop in the middle never corrupts it. A backup (`backup_data`)
includes the file as `files/agent_trace_store.jsonl`; `restore_data` merges it back (and also reads the `79_agenttrace.json` table entry of older backups).
Deleting a user also removes that user's runs from the file.

## Net worth, cash flow, dev-agent runs and training a version again

- `python manage.py ai_training --stages collect --category overview,cash_flow,ambiguous` asks only those categories (it never trains).
- `python manage.py ai_next_version --stages collect,approve-checked` reads the dev agent's logs (native tool calls or text protocol), then approves the
  code changes whose checks passed. Answers to questions stay for `--stages review`.
- `python manage.py ai_next_version --stages train --redo 3` trains version 3 again from the model in Settings; the earlier one is kept as `-previous`.
