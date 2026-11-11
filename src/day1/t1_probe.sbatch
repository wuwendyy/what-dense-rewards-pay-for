#!/usr/bin/env bash
#SBATCH --job-name=fx_t1probe
#SBATCH --time=00:05:00
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=32G
#SBATCH --output=/data/user_data/%u/fluxpo_work/day1/t1_%x_%j.out
# T1 queue-wait probe: prints hardware and exits. Wait = Start - Submit (read via sacct).
echo "job=$SLURM_JOB_ID node=$(hostname) part=$SLURM_JOB_PARTITION start=$(date -Is)"
nvidia-smi --query-gpu=index,name,memory.total,driver_version --format=csv
