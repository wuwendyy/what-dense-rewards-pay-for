"""Print a JSON record of the installed stack (used by install_babel.sh)."""
import importlib, json, platform, subprocess, sys

def ver(mod):
    try:
        m = importlib.import_module(mod)
        return getattr(m, "__version__", "present")
    except Exception as e:  # noqa: BLE001
        return f"MISSING ({type(e).__name__})"

def git(path):
    try:
        return subprocess.check_output(["git", "-C", path, "rev-parse", "HEAD"], text=True).strip()
    except Exception:
        return None

import os
work = os.environ.get("WORK", f"/data/user_data/{os.environ.get('USER')}/fluxpo_work")
out = {
    "python": sys.version.split()[0],
    "platform": platform.platform(),
    "packages": {m: ver(m) for m in [
        "torch", "vllm", "transformers", "flash_attn", "ray", "verl", "alfworld",
        "textworld", "gymnasium", "numpy", "scipy", "pandas"]},
    "verl_agent_commit": git(f"{work}/verl-agent"),
}
try:
    import torch
    out["cuda"] = torch.version.cuda
except Exception:
    pass
print(json.dumps(out, indent=2))
