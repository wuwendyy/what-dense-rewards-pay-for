#!/usr/bin/env bash
# WebShop env for verl-agent (separate conda env, Python 3.10, per verl-agent README).
# Usage: bash src/env/install_webshop.sh [small|all]   (default: all = full 1.18M-product index)
set -euo pipefail
DATA=${1:-all}
ENV_NAME=${ENV_NAME:-fluxpo-webshop}
WORK=${WORK:-/data/user_data/$USER/fluxpo_work}
source "$(conda info --base)/etc/profile.d/conda.sh"
conda env list | awk '{print $1}' | grep -qx "$ENV_NAME" || conda create -y -n "$ENV_NAME" python=3.10
conda activate "$ENV_NAME"
export PIP_CACHE_DIR=$WORK/pip_cache
WS=$WORK/verl-agent/agent_system/environments/env_package/webshop/webshop
cd "$WS"
pip install -U pip gdown
yes | bash setup.sh -d "$DATA"
cd "$WORK/verl-agent"
pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cu124
pip install https://github.com/Dao-AILab/flash-attention/releases/download/v2.7.4.post1/flash_attn-2.7.4.post1+cu12torch2.6cxx11abiFALSE-cp310-cp310-linux_x86_64.whl || true
pip install -e .
pip install vllm==0.8.2 pytest scipy
echo WEBSHOP INSTALL OK
