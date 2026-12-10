"""Quick health check of the training environment (runs inside WSL2, needs the GPU, no Django, about 1 minute).

Run it: wsl -e bash -c "~/ai_training_venv/bin/python /mnt/d/MyApps/WealthFlow/ai/training/trainer/check_env.py"
"""

import importlib

import unsloth  # must be imported before transformers/trl
import torch


def step(name, fn):
    try:
        fn()
        print(f"OK    {name}")
    except Exception as exc:  # report every problem, then fail once at the end
        print(f"FAIL  {name}: {type(exc).__name__}: {exc}")
        return False
    return True


def gpu_math():
    assert torch.cuda.is_available(), "PyTorch does not see the GPU"
    x = torch.randn(1000, 1000, device="cuda")
    assert torch.isfinite((x @ x).sum()).item()


def four_bit_train_step():
    import bitsandbytes as bnb
    layer = bnb.nn.Linear4bit(64, 64, compute_dtype=torch.bfloat16, quant_type="nf4").cuda()
    x = torch.randn(4, 64, device="cuda", dtype=torch.bfloat16, requires_grad=True)
    layer(x).float().sum().backward()
    assert x.grad is not None and torch.isfinite(x.grad).all().item()


def unsloth_api():
    assert hasattr(unsloth, "FastLanguageModel"), "unsloth has no FastLanguageModel"
    for name in ("trl", "peft", "fla"):
        importlib.import_module(name)


if __name__ == "__main__":
    print(f"torch {torch.__version__}, CUDA {torch.version.cuda}, GPU {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'none'}")
    results = [step("GPU maths", gpu_math), step("4-bit (QLoRA) forward + backward", four_bit_train_step), step("Unsloth, trl, peft, fla load", unsloth_api)]
    raise SystemExit(0 if all(results) else "ENVIRONMENT CHECK FAILED")
