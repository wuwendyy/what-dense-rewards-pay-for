#!/usr/bin/env bash
# Reproducible install of the FluxPO training stack on CMU Babel.
# Usage: bash src/env/install_babel.sh   (run on a compute node, not the login node)
# Creates conda env $ENV_NAME, clones verl-agent at a pinned commit into $WORK,
# installs vLLM/torch/flash-attn, ALFWorld (+ fast-downward planner) and our src/.
set -euo pipefail
ENV_NAME=${ENV_NAME:-fluxpo}
WORK=${WORK:-/data/user_data/$USER/fluxpo_work}
VERL_AGENT_COMMIT=${VERL_AGENT_COMMIT:-20bd331bdbc9026a5668e11362178e10ab7400c8}
REPO=$(cd "$(dirname "$0")/../.." && pwd)
CONDA_BASE=$(conda info --base)
source "$CONDA_BASE/etc/profile.d/conda.sh"

mkdir -p "$WORK"
export PIP_CACHE_DIR=${PIP_CACHE_DIR:-$WORK/pip_cache}
if ! conda env list | awk '{print $1}' | grep -qx "$ENV_NAME"; then
  conda create -y -n "$ENV_NAME" python=3.12
fi
conda activate "$ENV_NAME"
python -m pip install -U pip wheel setuptools

# 1. inference/training core (versions from verl-agent README, pinned)
pip install "vllm==0.11.0"
TORCH_VER=$(python -c 'import torch;print(torch.__version__.split("+")[0])')
FA_WHL="flash_attn-2.8.3+cu12torch${TORCH_VER%.*}cxx11abiTRUE-cp312-cp312-linux_x86_64.whl"
pip install "https://github.com/Dao-AILab/flash-attention/releases/download/v2.8.3/${FA_WHL}" \
  || pip install flash-attn==2.8.3 --no-build-isolation --no-cache-dir

# 2. verl-agent (veRL fork with multi-turn env rollout, GiGPO)
if [ ! -d "$WORK/verl-agent/.git" ]; then
  git clone https://github.com/langfengQ/verl-agent.git "$WORK/verl-agent"
fi
git -C "$WORK/verl-agent" fetch -q origin || true
git -C "$WORK/verl-agent" checkout -q "$VERL_AGENT_COMMIT"
pip install -e "$WORK/verl-agent"

# 3. ALFWorld + PDDL planner
pip install gymnasium==0.29.1 stable-baselines3==2.6.0
pip install "alfworld[full]" || pip install alfworld
pip install fast-downward-textworld || true
export ALFWORLD_DATA=${ALFWORLD_DATA:-$WORK/alfworld_data}
if [ ! -d "$ALFWORLD_DATA/json_2.1.1/train" ]; then
  alfworld-download --data-dir "$ALFWORLD_DATA" || ALFWORLD_DATA=$ALFWORLD_DATA alfworld-download
fi

# 4. analysis / tests
pip install pytest scipy pandas pyarrow matplotlib

# 5. record versions
python "$REPO/src/env/record_versions.py" > "$REPO/results/babel/env/versions.json"
echo "INSTALL OK -> $REPO/results/babel/env/versions.json"
