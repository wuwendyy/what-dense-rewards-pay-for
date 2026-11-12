#!/usr/bin/env bash
#SBATCH --job-name=fx_s0_llm
#SBATCH --time=06:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --output=/data/user_data/%u/fluxpo_work/logs/s0llm_%j.out
source /data/user_data/$USER/miniconda3/etc/profile.d/conda.sh && conda activate fluxpo
export HF_HOME=/data/user_data/$USER/hf_home VLLM_WORKER_MULTIPROC_METHOD=spawn
cd /data/user_data/$USER/FluxPO/src
python -m stage0.score_llm --model "$1" --inp "$2" --out "$3"
