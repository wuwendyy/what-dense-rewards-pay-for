#!/usr/bin/env bash
#SBATCH --job-name=fx_autopilot
#SBATCH --time=3-00:00:00
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/data/user_data/%u/fluxpo_work/logs/autopilot_%j.out
# Unattended eval submission so finished models never sit idle (the agent session cannot wake itself).
# Every 15 min:
#   1. every run with final_hf and no eval file / queued eval job gets valid_seen + train-probe (unsealed) evals;
#   0. any fx_ job Slurm put in REQUEUE_HOLD (MaxBatchRequeue=5 on Babel: a 6th preemption holds the job forever)
#      is released, so it re-enters the queue and resumes from its checkpoint (D17);
#   2. once EVERY Stage 2 primary run (D13: 6 arms x seeds 1-3) has final_hf, sealed valid_unseen evals are submitted for all
#      Stage 2 runs (PREREG §5.1-5.2: --sealed, sha256 only). Nothing here opens or prints any sealed result; the manifest
#      commit and unsealing stay manual (`analysis.unseal`).
# Submit: sbatch -p preempt --qos=preempt_cpu_qos src/train/autopilot.sbatch
set -u
U=$USER; W=/data/user_data/$U/fluxpo_work; EV=/data/user_data/$U/FluxPO/src/eval
PRIMARY="01_C0 04_E3C1 05_E3shufC1 06_E3C2 09_E3C5c05 11_E3C6l025"
queued() { squeue -u $U -h -o "%j" | grep -qx "$1"; }
SKIP=$W/autopilot_skip.txt          # one run-name prefix per line; those runs are never evaluated (D20)
skipped() { [ -f $SKIP ] && grep -v '^#' $SKIP | grep -q . && for p in $(grep -v '^#' $SKIP); do [[ "$1" == $p* ]] && return 0; done; return 1; }
while true; do
  for id in $(squeue -u $U -h -t RH,SE -o "%i %j" | awk '$2 ~ /^fx_/ {print $1}'); do
    echo "$(date -Is) release held job $id $(squeue -j $id -h -o '%j %r')"; scontrol release $id
  done
  for d in $W/runs/s[1-5]*_*/final_hf; do   # includes s2q3b_*, s5_*
    [ -d "$d" ] || continue
    run=$(basename $(dirname $d)); case $run in s4_*) continue ;; esac   # WebShop has its own dev/test path
    skipped $run && continue
    tag="${run}_step$(case $run in s2*) echo 50 ;; *) echo 30 ;; esac)"
    for m in seen probe; do
      f=$W/eval/${m}_${tag}.jsonl
      if [ ! -s $f ] && ! queued "fx_ev_${m}_${tag}"; then
        echo "$(date -Is) submit $m $tag $($EV/submit_eval.sh $m $d $tag)"
      fi
    done
  done
  ready=1
  for k in $PRIMARY; do for s in 1 2 3; do [ -d $W/runs/s2_${k}_s$s/final_hf ] || ready=0; done; done
  if [ $ready = 1 ]; then
    for d in $W/runs/s2_*/final_hf; do
      run=$(basename $(dirname $d)); tag=${run}_step50
      skipped $run && continue
      if [ ! -s $W/eval/sealed_${tag}.jsonl ] && ! queued "fx_ev_sealed_${tag}"; then
        echo "$(date -Is) submit sealed $tag $(FLUXPO_UNSEAL=1 $EV/submit_eval.sh sealed $d $tag)"
      fi
    done
  fi
  sleep 900
done
