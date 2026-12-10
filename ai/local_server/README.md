# Local model server (PyTorch, no Ollama)

Runs your trained model with PyTorch inside WSL and answers on an OpenAI-compatible address, so WealthFlow AI and the coding agent
use it like any other provider (choose **Local model (PyTorch)** in the provider list, set URL and model name).

Only `ai/` is needed (standard library for HTTP; `torch`, `transformers`, `peft`, `bitsandbytes` are the training environment's).

## Run
1. Copy `server.example.json` somewhere (e.g. `D:\AI-Models\server.json`) and set `model_dir` (the model folder as WSL sees it, `/mnt/d/...`).
   Add `adapter_dir` to load a trained add-on on top, or point `model_dir` at an already merged model.
2. PowerShell, from the project folder: `.\ai\local_server\start.ps1 -Config D:\AI-Models\server.json` (add `-Python <path of the training Python in WSL>` if `python3` is not that one).
   Linux/WSL: `python -m ai.local_server --config server.json`.
3. Check: open `http://127.0.0.1:8000/health`.

The model loads on the first question (it takes a while) and is freed from the graphics card after `idle_unload_s` idle seconds.

## What the server does for you (what Ollama did)
| Job | Here |
|---|---|
| Shrinks the model | `load_in_4bit` (default on) |
| Formats the conversation | the model's own chat template, including `enable_thinking` |
| Tool calls | reads `<tool_call>` JSON and the Coder `<function=...>` layout into standard `tool_calls` |
| Loads / frees memory | load on first use, unload after `idle_unload_s` |

## Settings keys (`server.json`)
`model_dir` (required), `adapter_dir`, `served_name` (the model name clients use), `host`, `port`, `load_in_4bit`, `enable_thinking`,
`max_context`, `default_max_tokens`, `idle_unload_s` (0 = never), `api_key` (optional; clients then send it as the key).
Unknown keys are refused.

## Limits
- Answers come back whole (no streaming); one question is answered at a time.
- The server listens on `127.0.0.1` only by default; set an `api_key` before changing `host`.
- 4-bit PyTorch is slower and less memory-efficient than Ollama's GGUF models; this is the price of running exactly the trained weights.

## In the apps
- **WealthFlow AI**: Settings > AI Advisor > Provider = *Local model (PyTorch)*; Server URL `http://127.0.0.1:8000/v1`, Model = `served_name`; Test connection; Save. Switch back to any provider the same way.
- **Coding agent**: provider `local` (web UI / VS Code picker, or `python -m ai.dev_agent settings set provider local`), model = `served_name`; the base URL is in its settings file (`providers.local.base_url`).

Tests: `python -m pytest ai/local_server` (a fake model; no GPU needed) and `python manage.py test ai.tests.test_ai_local_provider`.
