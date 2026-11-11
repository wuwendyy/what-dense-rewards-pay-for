#!/usr/bin/env bash
#SBATCH --job-name=fx_hstar_val
#SBATCH --time=06:00:00
#SBATCH --cpus-per-task=32
#SBATCH --mem=96G
#SBATCH --output=/data/user_data/%u/fluxpo_work/logs/hstar_val_%j.out
source /data/user_data/$USER/miniconda3/etc/profile.d/conda.sh && conda activate fluxpo
export ALFWORLD_DATA=/data/user_data/$USER/fluxpo_work/alfworld_data
cd /data/user_data/$USER/FluxPO/src
for s in 0 1; do python -m envs.validate_hstar --n-games 160 --states-per-game 5 --walk-len 25 --procs 32 --seed $s \
  --out /data/user_data/$USER/FluxPO/results/babel/env/hstar_validation_v2_seed$s.json; done
