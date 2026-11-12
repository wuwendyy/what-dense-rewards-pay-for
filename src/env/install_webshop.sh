#!/usr/bin/env bash
# WebShop env for verl-agent (separate conda env, Python 3.10, per verl-agent README).
# Data: the original Google-Drive links refuse automated download (gdown rate limit,
# 2026-11-11), so the same file set is taken from the HF dataset mirror
# HongbangYuan/webshop (items_shuffle, items_ins_v2, *_1000, items_human_ins); sizes and
# product counts are logged to results/babel/env/webshop_data.json.
set -euo pipefail
ENV_NAME=${ENV_NAME:-fluxpo-webshop}
WORK=${WORK:-/data/user_data/$USER/fluxpo_work}
REPO=$(cd "$(dirname "$0")/../.." && pwd)
source "$(conda info --base)/etc/profile.d/conda.sh"
conda env list | awk '{print $1}' | grep -qx "$ENV_NAME" || conda create -y -n "$ENV_NAME" python=3.10
conda activate "$ENV_NAME"
export PIP_CACHE_DIR=$WORK/pip_cache HF_HOME=/data/user_data/$USER/hf_home
WS=$WORK/verl-agent/agent_system/environments/env_package/webshop/webshop
cd "$WS"
pip install -r requirements.txt
pip install "numpy<2" "spacy>=3.7,<3.8" "thinc>=8.2,<8.3" huggingface_hub
# faiss/mkl skipped: the conda solve pulled numpy 2 into the env (BM25 search uses Lucene/Java only)
conda install -y -c conda-forge openjdk=11 "numpy=1.26.4" || true
mkdir -p data
python - <<'PY'
from huggingface_hub import hf_hub_download
import shutil
for f in ["items_shuffle.json", "items_ins_v2.json", "items_shuffle_1000.json",
          "items_ins_v2_1000.json", "items_human_ins.json"]:
    p = hf_hub_download("HongbangYuan/webshop", f, repo_type="dataset")
    shutil.copy(p, f"data/{f}")
    print("got", f, flush=True)
PY
pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_lg-3.7.1/en_core_web_lg-3.7.1-py3-none-any.whl \
            https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.7.1/en_core_web_sm-3.7.1-py3-none-any.whl
cd search_engine
mkdir -p resources resources_100 resources_1k resources_100k indexes
python convert_product_file_format.py
bash run_indexing.sh
cd "$WORK/verl-agent"
pip install torch==2.6.0 --index-url https://download.pytorch.org/whl/cu124
pip install "https://github.com/Dao-AILab/flash-attention/releases/download/v2.7.4.post1/flash_attn-2.7.4.post1+cu12torch2.6cxx11abiFALSE-cp310-cp310-linux_x86_64.whl" || true
pip install -e .
pip install vllm==0.8.5 pytest scipy "numpy<2"   # 0.8.2 needs xgrammar==0.1.16, no longer installable
python - <<PY
import json, os
d = "$WS/data"
out = {f: os.path.getsize(os.path.join(d, f)) for f in os.listdir(d)}
out["n_products_full"] = len(json.load(open(os.path.join(d, "items_shuffle.json"))))
out["source"] = "hf:HongbangYuan/webshop"
json.dump(out, open("$REPO/results/babel/env/webshop_data.json", "w"), indent=1)
print(out)
PY
echo WEBSHOP INSTALL OK
