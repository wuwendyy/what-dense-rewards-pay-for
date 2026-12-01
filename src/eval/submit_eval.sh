#!/usr/bin/env bash
# Evaluate one trained actor (merged HF dir) or a base model.
# submit_eval.sh MODE MODEL_PATH TAG [extra sbatch args...]      (e.g. --test-only for a real dry run)
#   MODE=probe   : Q4 train-probe, fixed 128 rl_train games (seed 7), 2 attempts, T=0.4   (PREREG_v1 §4 secondary)
#   MODE=seen    : valid_seen, all games, 4 attempts, T=0.4                                (secondary, unsealed)
#   MODE=sealed  : valid_unseen, all games, 4 attempts, T=0.4, --sealed (sha256 only)      (primary; only after §5.1 holds)
set -eu
MODE=$1; M=$2; TAG=$3; shift 3
O=/data/user_data/$USER/fluxpo_work/eval; mkdir -p $O
case $MODE in
  probe)  ARGS=(--split rl_train --seed 7 --temperature 0.4); N=128; G=2 ;;
  seen)   ARGS=(--split valid_seen --all-games --temperature 0.4); N=0; G=4 ;;
  sealed) [ "${FLUXPO_UNSEAL:-0}" = 1 ] || { echo "sealed eval needs FLUXPO_UNSEAL=1 (PREREG §5.1)"; exit 1; }
          ARGS=(--split valid_unseen --all-games --temperature 0.4 --sealed); N=0; G=4 ;;
  *) echo "bad mode"; exit 1 ;;
esac
sbatch --parsable -p preempt --qos=preempt_qos -J "fx_ev_${MODE}_$TAG" --gres=gpu:1 --constraint="${CONSTRAINT:-L40S|L40|A6000|6000Ada|A100_80GB}" \
  --exclude=${EXCLUDE:-babel-s5-16,babel-t5-16,babel-u5-16,babel-m5-32,babel-s9-24,babel-u9-20} \
  --cpus-per-task=32 --mem=160G --time=12:00:00 --export=ALL "$@" \
  "$(dirname "$0")/../stage0/collect.sbatch" "$M" $N $G 50 "$O/${MODE}_${TAG}.jsonl" "${ARGS[@]}"
