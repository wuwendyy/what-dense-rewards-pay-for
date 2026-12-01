#!/usr/bin/env bash
# Teammate-track environment on Babel. Run ON A COMPUTE NODE (/data/user_data is mounted only there). CPU-only jobs
# on `preempt` rarely start (DECISIONS P1), so a short 1-GPU host job is the practical place to run it.
# Idempotent: each step skips work that is already done.
#   1. Miniconda at /data/user_data/$USER/miniconda3 (the path the main-line job scripts hard-code)
#   2. this repo at /data/user_data/$USER/FluxPO
#   3. the main line's installer (src/env/install_babel.sh), then the track's two deviations from it:
#      - TextWorld pinned to the main line's 1.7.0 (the installer leaves it unpinned; P5)
#      - verl-agent's critic syntax fix (src/prm_track/fix_verl_agent.sh; P7)
#   4. model weights into HF_HOME   5. all tests (main line + prm_track)
set -eo pipefail
D=/data/user_data/$USER; W=$D/fluxpo_work; R=$D/FluxPO
mkdir -p $W/logs
# keep any home Miniconda and user site-packages out of the way
export PATH=$(printf '%s' "$PATH" | tr ':' '\n' | grep -v "$HOME/miniconda3" | paste -sd: -)
unset CONDA_PREFIX CONDA_DEFAULT_ENV CONDA_EXE CONDA_PYTHON_EXE CONDA_SHLVL _CE_CONDA _CE_M PYTHONPATH
export PYTHONNOUSERSITE=1
step() { echo; echo "=== $(date -Is) $*"; }

step "1. Miniconda at $D/miniconda3"
if [ ! -x $D/miniconda3/bin/conda ]; then
  curl -fsSL https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh -o /tmp/mc_$$.sh
  bash /tmp/mc_$$.sh -b -p $D/miniconda3 && rm -f /tmp/mc_$$.sh
fi
export PATH=$D/miniconda3/condabin:$D/miniconda3/bin:$PATH
source $D/miniconda3/etc/profile.d/conda.sh
for ch in main r; do conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/$ch >/dev/null 2>&1 || true; done

step "2. repo at $R"
[ -d $R/.git ] || git clone git@github.com:wuwendyy/FluxPO.git $R
git -C $R pull --ff-only && git -C $R log --oneline -1

step "3. main-line installer, then the track's deviations"
cd $R && bash src/env/install_babel.sh
conda activate fluxpo
pip install -q "textworld==1.7.0"
bash $R/src/prm_track/fix_verl_agent.sh
# the installer writes the main line's versions file; record ours in our own partition and leave theirs untouched
mkdir -p results/babel_prm/env && python src/env/record_versions.py > results/babel_prm/env/versions.json
git checkout -- results/babel/env/versions.json

step "4. model weights into HF_HOME"
HF_HOME=$D/hf_home python -c "from huggingface_hub import snapshot_download as s; print(s('Qwen/Qwen2.5-1.5B-Instruct'))"

step "5. tests"
cd $R/src && python -m pytest -q tests prm_track 2>&1 | tail -3
python -c "import verl.workers.critic.dp_critic, textworld; print('critic import OK; textworld', textworld.__version__)"
step "SETUP DONE"
