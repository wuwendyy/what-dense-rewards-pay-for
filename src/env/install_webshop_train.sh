#!/usr/bin/env bash
# WebShop (verl-agent's bundled web_agent_site) inside a CLONE of the training env, so
# verl-agent can train on WebShop with the fluxpo stack (py3.12, torch 2.8.0+cu128,
# vllm 0.11.0, transformers 4.57.3, ray 2.50, numpy 2.2.6, spacy 3.8 / thinc 8.3).
# Unlike install_webshop.sh (separate py3.10 env, torch 2.6 / vllm 0.8.5) this script
# NEVER touches the training stack: every step below is purely additive (verified by
# diffing `pip freeze` before/after on 2026-11-11 -- no package was up/downgraded).
#
# Gotchas hit (2026-11-11, babel-y9-30):
#  * The source env `fluxpo` is never modified; we `conda create --clone` it (~16 min on NFS).
#  * WebShop's requirements.txt pins (torch 2.6, numpy 1.26, spacy 3.7.2, transformers
#    4.51, pandas 2.2, Flask 2.1.2, requests 2.27, rich 12 ...) are NOT installed; the
#    training env's newer versions are kept. Only the missing runtime deps are added.
#  * spacy is 3.8.x in fluxpo -> needs en_core_web_sm 3.8.0 (not the 3.7.1 wheel used in
#    the py3.10 env). Only en_core_web_sm is loaded by web_agent_site (engine/goal.py);
#    en_core_web_lg is skipped.
#  * pyserini 0.17.0 installed with --no-deps (its deps would pull nmslib/lightgbm/Cython
#    builds). But `pyserini.search.lucene` transitively imports faiss and onnxruntime at
#    module import time, so faiss-cpu and onnxruntime ARE installed (both have py3.12 /
#    numpy-2 wheels, no pin conflicts). nmslib, lightgbm, Cython skipped (HNSW / LTR
#    paths only; `pip check` will list them as missing -- harmless for LuceneSearcher).
#  * selenium 4.2.0 is imported by web_agent_site.envs (WebAgentSiteEnv) even for the
#    text env. Its pip deps would downgrade urllib3 2.x -> 1.26, so it is installed with
#    --no-deps plus trio/trio-websocket; selenium is never used at runtime here.
#  * Java 11 for pyserini/Lucene: conda-forge openjdk=11 wanted to bump openssl
#    (pkgs/main 3.5.9 -> conda-forge 3.6.5); pinning openssl=3.5.9 avoids any change.
#    conda's activation hook sets JAVA_HOME=$CONDA_PREFIX/lib/jvm -- always `conda activate`.
#  * python-Levenshtein added so thefuzz doesn't fall back to slow pure-python matching.
#  * gym 0.24 prints numpy-2 / unmaintained warnings; reset/step/buy verified OK anyway.
#  * Data + Lucene index are reused from the existing webshop dir (fetched by
#    install_webshop.sh from HF mirror HongbangYuan/webshop since gdown is blocked).
#    Only if missing does this script re-download / re-index.
#  * web_agent_site defaults to items_shuffle_1000.json (utils.DEFAULT_FILE_PATH) --
#    that is verl-agent's own default, left unchanged.
#  * Don't `pkill -f install_webshop...` -- it matches your own shell; kill by PID.
set -euo pipefail
SRC_ENV=${SRC_ENV:-fluxpo}
ENV_NAME=${ENV_NAME:-fluxpo-wst}
WORK=${WORK:-/data/user_data/$USER/fluxpo_work}
REPO=$(cd "$(dirname "$0")/../.." && pwd)
source "$(conda info --base)/etc/profile.d/conda.sh"
export PIP_CACHE_DIR=$WORK/pip_cache HF_HOME=/data/user_data/$USER/hf_home
WS=$WORK/verl-agent/agent_system/environments/env_package/webshop/webshop

# 1. clone (idempotent)
conda env list | awk '{print $1}' | grep -qx "$ENV_NAME" || conda create -y -n "$ENV_NAME" --clone "$SRC_ENV"
conda activate "$ENV_NAME"

# 2. Java 11 (openssl pinned to the clone's version so nothing else moves)
if [ ! -x "$CONDA_PREFIX/bin/java" ]; then
  OSSL=$(conda list -n "$ENV_NAME" '^openssl$' | awk '$1=="openssl"{print $2}')
  conda install -y -c conda-forge openjdk=11 "openssl=$OSSL"
  conda deactivate; conda activate "$ENV_NAME"   # pick up JAVA_HOME activation hook
fi

# 3. python deps (additive only)
pip install gym==0.24.0 cleantext==1.1.4 thefuzz==0.19.0 rank_bm25==0.2.2 \
            beautifulsoup4==4.11.1 pyjnius trio trio-websocket python-Levenshtein \
            faiss-cpu onnxruntime
pip install --no-deps selenium==4.2.0 pyserini==0.17.0
python -c "import en_core_web_sm" 2>/dev/null || pip install \
  https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl

# 4. data / index (reuse; fallback mirrors install_webshop.sh)
cd "$WS"
need=0
for f in items_shuffle.json items_ins_v2.json items_shuffle_1000.json items_ins_v2_1000.json items_human_ins.json; do
  [ -s "data/$f" ] || need=1
done
if [ $need = 1 ]; then
  pip install huggingface_hub
  mkdir -p data
  python - <<'PY'
from huggingface_hub import hf_hub_download
import shutil
for f in ["items_shuffle.json", "items_ins_v2.json", "items_shuffle_1000.json",
          "items_ins_v2_1000.json", "items_human_ins.json"]:
    shutil.copy(hf_hub_download("HongbangYuan/webshop", f, repo_type="dataset"), f"data/{f}")
    print("got", f, flush=True)
PY
fi
if ! ls search_engine/indexes/segments_* >/dev/null 2>&1; then
  (cd search_engine && mkdir -p resources resources_100 resources_1k resources_100k indexes \
     && python convert_product_file_format.py && bash run_indexing.sh)
fi

# 5. smoke tests
python -c "import gym; from web_agent_site.envs import WebAgentTextEnv; e=gym.make('WebAgentTextEnv-v0', observation_mode='text', num_products=None); print(e.reset(session=1600)[0][:200])"
cd "$WORK/verl-agent"
PYTHONPATH=$WORK/verl-agent python -c "import torch, vllm, verl; from agent_system.environments.env_package.webshop import build_webshop_envs; print('torch', torch.__version__, 'vllm', vllm.__version__, 'verl', verl.__version__)"

# 6. versions record
mkdir -p "$REPO/results/babel/env"
python - "$REPO/results/babel/env/versions_wst.json" "$ENV_NAME" "$SRC_ENV" <<'PY'
import json, sys, platform, subprocess
from importlib.metadata import version, PackageNotFoundError
def v(p):
    try: return version(p)
    except PackageNotFoundError: return None
import torch
java = subprocess.run(["java", "-version"], capture_output=True, text=True).stderr.splitlines()[0]
out = {"env": sys.argv[2], "cloned_from": sys.argv[3], "python": platform.python_version(),
       "torch": torch.__version__, "cuda": torch.version.cuda, "java": java,
       **{p: v(p) for p in ["vllm", "transformers", "numpy", "spacy", "thinc", "gym", "pyserini",
                            "ray", "flash_attn", "verl", "en_core_web_sm", "faiss-cpu",
                            "onnxruntime", "pyjnius", "selenium", "thefuzz", "rank-bm25"]},
       "skipped": ["nmslib", "lightgbm", "Cython", "en_core_web_lg",
                   "webshop requirements.txt pins (torch 2.6, numpy 1.26, spacy 3.7.2, transformers 4.51, ...)"]}
json.dump(out, open(sys.argv[1], "w"), indent=1); print(json.dumps(out, indent=1))
PY
echo WEBSHOP TRAIN-ENV INSTALL OK
