#!/usr/bin/env bash
# One-time (safe to repeat): a private Python environment with the training tools, inside WSL2.
set -e
VENV="$HOME/ai_training_venv"
CUDA="cu134"   # CUDA 13.4 build of PyTorch. To change the CUDA version, change only this word: the environment is rebuilt once.
[ -f "$VENV/.ready" ] && [ "$(cat "$VENV/.ready")" = "$CUDA" ] && echo "training environment already prepared ($CUDA)" && exit 0
[ -d "$VENV" ] && echo "removing the old training environment (not $CUDA) and building a new one" && rm -rf "$VENV"
command -v uv >/dev/null 2>&1 || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
export UV_HTTP_TIMEOUT=900 UV_HTTP_RETRIES=10   # big downloads on a slow line
[ -x "$VENV/bin/python" ] || uv venv --python 3.12 "$VENV"
. "$VENV/bin/activate"
uv pip install torch torchvision --index-url "https://download.pytorch.org/whl/$CUDA"
uv pip install unsloth unsloth_zoo "transformers>=5" trl datasets accelerate peft bitsandbytes flash-linear-attention
echo "$CUDA" > "$VENV/.ready"
echo "training environment ready"
