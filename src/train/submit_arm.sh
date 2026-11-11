#!/usr/bin/env bash
# submit_arm.sh RUN_ID MODEL EST COUPLING SEED STEPS NGPU GRES [extra sbatch args...]; other knobs via env (CKW, TP, ...)
set -u
RUN_ID=$1 MODEL=$2 EST=$3 COUPLING=$4 SEED=$5 STEPS=$6 NGPU=$7 GRES=$8; shift 8
mem=$(( NGPU * 60 ))G; cpus=$(( NGPU * 8 + 8 ))
sbatch -p preempt --qos=preempt_qos -J "fx_$RUN_ID" --gres=gpu:$GRES:$NGPU --cpus-per-task=$cpus --mem=$mem \
  --time=${TIME:-2-00:00:00} --export=ALL,RUN_ID=$RUN_ID,MODEL=$MODEL,EST=$EST,COUPLING=$COUPLING,SEED=$SEED,STEPS=$STEPS,NGPU=$NGPU \
  "$@" "$(dirname "$0")/run_arm.sbatch"
