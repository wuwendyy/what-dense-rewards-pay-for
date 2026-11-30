#!/usr/bin/env bash
#SBATCH --job-name=fx_submitter
#SBATCH --time=2-00:00:00
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/data/user_data/%u/fluxpo_work/logs/submitter_%j.out
# Submit a launcher's jobs as soon as the QOS per-user submit limit allows (D28).
#
# Babel's preempt_qos caps submitted jobs per user at 100.  When that cap is full of other work, `sbatch` fails with
# QOSMaxSubmitJobPerUserLimit and the launch is silently lost -- that is how the N7 wave-2 arm went missing.  This job
# polls every 10 min, and runs the launcher once there is room for all of its jobs.  It exits after a successful launch.
#
# Usage: sbatch -p preempt --qos=preempt_cpu_qos --export=ALL,LAUNCH="ONLY=N7_C0L ./launch_stage5_wave2.sh",NEED=3 \
#          src/train/submit_when_free.sbatch
set -u
U=$USER; T=/data/user_data/$U/FluxPO/src/train; W=/data/user_data/$U/fluxpo_work
LAUNCH=${LAUNCH:?set LAUNCH to the launcher command}; NEED=${NEED:-1}; QOS=${QOS:-preempt_qos}
LIMIT=$(sacctmgr -nP show qos format=MaxSubmitJobsPU where name=$QOS | head -1); LIMIT=${LIMIT:-100}
echo "[submitter] $(date -Is) job=$SLURM_JOB_ID want '$LAUNCH' need=$NEED qos=$QOS limit=$LIMIT"
cd $T
while true; do
  n=$(squeue -u $U -h -o "%q" | grep -cx "$QOS")
  if [ "$n" -le $(( LIMIT - NEED )) ]; then
    echo "[submitter] $(date -Is) $n/$LIMIT used, launching"
    out=$(eval "$LAUNCH" 2>&1); echo "$out" | tee -a $W/logs/stage5_submitted.txt
    if ! grep -q "error" <<< "$out"; then
      echo "[submitter] $(date -Is) launched, exiting"; exit 0
    fi
    echo "[submitter] $(date -Is) launch refused, retrying later"
  fi
  sleep 600
done
