#!/usr/bin/env bash
# GENERATED for the teammate track from src/train/submit_arm.sh at commit 922c659: identical except that it submits
# src/prm_track/run_arm_prm.sbatch. Same node excludes and the same CKW guard (D42).
# submit_arm.sh RUN_ID MODEL EST COUPLING SEED STEPS NGPU [extra sbatch args...]
# Card types we report on, as an explicit allow-list (CONSTRAINT): L40S/L40/A6000/6000Ada/A100-80.
# A bare VRAM filter would also match cards outside that set, so the default names the types instead.
# GPU type is logged per launch; GRESSPEC/CONSTRAINT override it (D29: per-step cost is node-bound).
# Other knobs via env: CKW="beta=0.25,measure=token", TP, MICRO, SAVE_FREQ, TRAIN_N, GROUP_N, ...
set -u
RUN_ID=$1 MODEL=$2 EST=$3 COUPLING=$4 SEED=$5 STEPS=$6 NGPU=$7; shift 7
# D42: CKW must NOT be named in sbatch's --export list. That list is comma-separated, and CKW's value
# contains commas ("beta=0.25,kappa=0.15"), so naming it truncates the value at the first comma and
# silently drops every kwarg after it. It reaches the job through --export=ALL, which handles it correctly.
# The truncation happens before the job starts, so no check inside the job can catch it: this is the check.
if grep -qE '^[[:space:]]*--export=.*[,=]CKW=' "$0"; then
  echo "REFUSING: --export names CKW. sbatch cuts that comma-separated list at the first comma, so a" >&2
  echo "multi-kwarg CKW such as beta=0.25,kappa=0.15 silently loses every kwarg after the first." >&2
  echo "Let CKW travel through --export=ALL instead. See D42." >&2
  exit 1
fi
sbatch -p preempt --qos=preempt_qos -J "fx_$RUN_ID" --gres=${GRESSPEC:-gpu:$NGPU} --constraint="${CONSTRAINT:-L40S|L40|A6000|6000Ada|A100_80GB}" \
  --cpus-per-task=$(( NGPU * 6 + 4 )) --mem=$(( NGPU * 128 ))G --time=${TIME:-2-00:00:00} \
  --exclude=${EXCLUDE:-babel-w9-18,babel-p5-16,babel-p5-24,babel-p5-28,babel-s5-16,babel-t5-16,babel-u5-16,babel-s9-24,babel-t9-24,babel-v9-32,babel-t9-16,babel-m5-32,babel-u9-20} \
  --export=ALL,RUN_ID=$RUN_ID,MODEL=$MODEL,EST=$EST,COUPLING=$COUPLING,SEED=$SEED,STEPS=$STEPS,NGPU=$NGPU \
  "$@" "$(dirname "$0")/run_arm_prm.sbatch"
