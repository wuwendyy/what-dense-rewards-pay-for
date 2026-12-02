#!/bin/bash
#SBATCH --job-name=fx_host
#SBATCH --partition=preempt
#SBATCH --qos=preempt_qos
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=6
#SBATCH --mem=48G
#SBATCH --time=6:00:00
#SBATCH --requeue
#SBATCH --output=/home/%u/fluxpo_setup/host_gpu_%j.out
# Setup host for the teammate track (DECISIONS P1). /data/user_data is mounted only on compute nodes, and CPU-only
# jobs on `preempt` only land on two nodes that were full for days, so the practical host is a short 1-GPU job.
# It runs the idempotent environment recipe, then stays up so the environment can be inspected and training
# submitted from a node with /data mounted. Cancel it (scancel) as soon as that is done: it holds a GPU.
#
# One-time use on a fresh account (home is visible from the login node; /data is not):
#   mkdir -p ~/fluxpo_setup && cp src/prm_track/{host_gpu.sbatch,setup_babel.sh} ~/fluxpo_setup/
#   sbatch --exclude=<the default exclude list in src/train/submit_arm.sh> ~/fluxpo_setup/host_gpu.sbatch
#   tail -f ~/fluxpo_setup/host_gpu_<jobid>.out          # setup prints "=== ... SETUP DONE"
# Then `ssh <node>` (or `srun --jobid=<jobid> --overlap --pty bash`) and run src/prm_track/launch_track.sh there.
echo "fx_host(gpu) $SLURM_JOB_ID on $(hostname) $(date -Is)"; nvidia-smi --query-gpu=name --format=csv,noheader
bash "${SETUP:-$HOME/fluxpo_setup/setup_babel.sh}"
echo "setup exit $? $(date -Is)"
sleep infinity
