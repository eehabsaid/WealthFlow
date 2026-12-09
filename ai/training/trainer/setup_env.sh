#!/usr/bin/env bash
# One-time (safe to repeat): a private Python environment with the training tools, inside WSL2.
set -e
VENV="$HOME/ai_training_venv"
CUDA="cu134"   # CUDA 13.4 build of PyTorch. To change the CUDA version, change only this word: the environment is rebuilt once.
WANT="${CUDA#cu}"   # cu134 -> 134
# ready only if the marker matches AND the installed PyTorch really has this CUDA (a marker alone can be wrong)
[ -f "$VENV/.ready" ] && [ "$(cat "$VENV/.ready")" = "$CUDA" ] && "$VENV/bin/python" -c "import sys, torch; sys.exit(0 if torch.version.cuda.replace('.', '') == sys.argv[1] else 1)" "$WANT" 2>/dev/null && echo "training environment already prepared ($CUDA)" && exit 0
[ -d "$VENV" ] && echo "removing the old training environment (not $CUDA) and building a new one" && rm -rf "$VENV"
command -v uv >/dev/null 2>&1 || curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
export UV_HTTP_TIMEOUT=900 UV_HTTP_RETRIES=10   # big downloads on a slow line
[ -x "$VENV/bin/python" ] || uv venv --python 3.12 "$VENV"
. "$VENV/bin/activate"
uv pip install torch torchvision --index-url "https://download.pytorch.org/whl/$CUDA"
# lock PyTorch: the next install must not swap it for another build from PyPI (that happened before and gave CUDA 13.0).
# --override also lets this exact PyTorch pass Unsloth's own version cap (torch<2.15); check_env.py below proves it really works
python -c "import importlib.metadata as m; print('torch==' + m.version('torch')); print('torchvision==' + m.version('torchvision'))" > "$VENV/lock.txt"
uv pip install --override "$VENV/lock.txt" unsloth unsloth_zoo "transformers>=5" trl datasets accelerate peft bitsandbytes flash-linear-attention
python -c "import sys, torch; w = sys.argv[1]; got = torch.version.cuda.replace('.', ''); sys.exit(0 if got == w else 'PyTorch has CUDA ' + torch.version.cuda + ', not the wanted ' + w)" "$WANT"
[ -n "$WF_REPO" ] && python "$WF_REPO/ai/training/trainer/check_env.py"   # the real test: nothing is marked ready if it fails
echo "$CUDA" > "$VENV/.ready"
echo "training environment ready"
