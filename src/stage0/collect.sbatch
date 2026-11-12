#!/usr/bin/env bash
#SBATCH --job-name=fx_s0_collect
#SBATCH --time=12:00:00
#SBATCH --cpus-per-task=32
#SBATCH --mem=160G
#SBATCH --gres=gpu:1
#SBATCH --output=/data/user_data/%u/fluxpo_work/logs/s0collect_%j.out
# Usage: sbatch --gres=gpu:L40S:1 src/stage0/collect.sbatch <model> <n_games> <group> <max_steps> <out>
set -eo pipefail
source /data/user_data/$USER/miniconda3/etc/profile.d/conda.sh && conda activate fluxpo
export ALFWORLD_DATA=/data/user_data/$USER/fluxpo_work/alfworld_data HF_HOME=/data/user_data/$USER/hf_home
export VLLM_WORKER_MULTIPROC_METHOD=spawn TOKENIZERS_PARALLELISM=false
cd /data/user_data/$USER/FluxPO/src
nvidia-smi --query-gpu=name,memory.total --format=csv
python -m stage0.collect_rollouts --model "$1" --n-games "$2" --group "$3" --max-steps "$4" --out "$5" "${@:6}"
