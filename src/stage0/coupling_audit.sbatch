#!/usr/bin/env bash
#SBATCH --job-name=fx_s0_caudit
#SBATCH --time=12:00:00
#SBATCH --cpus-per-task=8
#SBATCH --mem=96G
#SBATCH --output=/data/user_data/%u/fluxpo_work/logs/s0caudit_%j.out
# Usage: sbatch src/stage0/audit.sbatch <rollouts.jsonl[,..]> <out.json> [specs]
source /data/user_data/$USER/miniconda3/etc/profile.d/conda.sh && conda activate fluxpo
cd /data/user_data/$USER/FluxPO/src
python -m stage0.coupling_audit --rollouts "$1" --out "$2"
