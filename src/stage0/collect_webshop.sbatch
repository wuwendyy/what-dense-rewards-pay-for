#!/usr/bin/env bash
#SBATCH --job-name=fx_ws_collect
#SBATCH --time=08:00:00
#SBATCH --output=/data/user_data/%u/fluxpo_work/logs/wscollect_%j.out
source /data/user_data/$USER/miniconda3/etc/profile.d/conda.sh && conda activate fluxpo-webshop
export HF_HOME=/data/user_data/$USER/hf_home VLLM_WORKER_MULTIPROC_METHOD=spawn TOKENIZERS_PARALLELISM=false
export PYTHONPATH=/data/user_data/$USER/FluxPO/src:/data/user_data/$USER/fluxpo_work/verl-agent
cd /data/user_data/$USER/FluxPO/src
python -m stage0.collect_webshop --model "$1" --n-goals "$2" --group "$3" --out "$4"
