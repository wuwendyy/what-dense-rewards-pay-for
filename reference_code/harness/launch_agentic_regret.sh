#!/usr/bin/env bash
# Launch one exact-regret ALFWorld arm without touching the shared sdar tree.
# Usage:
#   SMOKE=1 bash launch_agentic_regret.sh <worker> rank_safe
#   bash launch_agentic_regret.sh <worker> shuffled
#   bash launch_agentic_regret.sh <worker> progress_mass_loo

set -u

NODE=${1:?worker id required}
VARIANT=${2:?variant required}
case "$NODE" in
  1018223|1018195|1018194|1018193)
    echo "REFUSE: worker $NODE is reserved by the user"
    exit 2
    ;;
esac
case "$VARIANT" in
  rank_safe|shuffled|naive_std|turn_loo|progress_loo|progress_loo_shuffled|turn_mass_loo|progress_mass_loo|progress_mass_loo_shuffled|progress_mass_loo_complete|progress_mass_loo_complete_shuffled|progress_flux_complete|progress_flux_complete_shuffled|progress_flux_global_complete|progress_flux_global_complete_shuffled|progress_flux_global_regretshield|progress_gmloo_complete|progress_gmloo_complete_shuffled) ;;
  *)
    echo "REFUSE: unknown variant $VARIANT"
    exit 3
    ;;
esac

ROOT=/mnt/bn/themis/wyy/new_idea
RUNNER=${RUNNER_OVERRIDE:-$ROOT/harness/run_agentic.sh}
case "$RUNNER" in
  "$ROOT"/harness/run_agentic*.sh) ;;
  *)
    echo "REFUSE: runner override must stay inside $ROOT/harness"
    exit 9
    ;;
esac
MODEL=Qwen/Qwen2.5-3B-Instruct
BETA=${REGRET_BETA:-0.25}
BETA_TAG=$(printf '%s' "$BETA" | tr -d '.')
MODE=full
if [ "${SMOKE:-0}" = "1" ]; then
  MODE=smoke
fi
TAG=agentic_alfworld_exactregret_${VARIANT}_b${BETA_TAG}_q3i_${MODE}_n${NODE}
if [ -n "${RUN_ATTEMPT:-}" ]; then
  case "$RUN_ATTEMPT" in
    *[!A-Za-z0-9_-]*)
      echo "REFUSE: RUN_ATTEMPT may contain only letters, digits, _ and -"
      exit 8
      ;;
  esac
  TAG=${TAG}_${RUN_ATTEMPT}
fi

exec 9>/tmp/wyy_new_idea_launch.lock
flock -n 9 || {
  echo "REFUSE: another launcher holds the lock"
  exit 4
}
if pgrep -af 'run_agentic|main_ppo|main_ppo_regret' >/dev/null 2>&1; then
  echo "REFUSE: an experiment already exists"
  pgrep -af 'run_agentic|main_ppo|main_ppo_regret' | head -n 8
  exit 5
fi
busy=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits \
  | awk '$1 > 1000 { n += 1 } END { print n + 0 }')
if [ "$busy" -gt 0 ]; then
  echo "REFUSE: $busy GPU(s) hold more than 1 GB"
  exit 6
fi
if ls "$ROOT"/logs/"$TAG"_*.log >/dev/null 2>&1; then
  echo "REFUSE: a log already exists for $TAG"
  exit 7
fi

EXTRA=()
if [ "${SMOKE:-0}" = "1" ]; then
  # Eight prompts keep the global batch divisible by eight GPUs.  Four
  # sibling trajectories and eight turns are enough to exercise grouping,
  # planner metadata, actor update, and a second independent rollout.
  EXTRA=(TRAIN_N=8 VAL_N=8 GROUP_N=4 MAX_STEPS=8)
fi

setsid env \
  ADV=grpo \
  ENVNAME=alfworld/AlfredTWEnv \
  AGENT_MODEL="$MODEL" \
  TAG="$TAG" \
  EXACT_REGRET=1 \
  REGRET_VARIANT="$VARIANT" \
  REGRET_ALGO_MODULE="$(
    if [ "$VARIANT" = "progress_flux_global_regretshield" ]; then
      printf '%s' agentic_regretshield_algo
    else
      printf '%s' agentic_regret_algo
    fi
  )" \
  REGRET_BETA="$BETA" \
  REGRET_COST_CAP=2.0 \
  REGRET_PLANNER_TIMEOUT_S="${REGRET_PLANNER_TIMEOUT_S:-5}" \
  RUN_SEED="${RUN_SEED:-0}" \
  SMOKE="${SMOKE:-0}" \
  EVIDENCE_SMOKE="${EVIDENCE_SMOKE:-0}" \
  "${EXTRA[@]}" \
  bash "$RUNNER" >/dev/null 2>&1 < /dev/null &

PID=$!
echo "LAUNCH_PID=$PID NODE=$NODE TAG=$TAG VARIANT=$VARIANT BETA=$BETA MODE=$MODE SEED=${RUN_SEED:-0}"
sleep 25
echo "--- processes"
pgrep -af 'run_agentic|main_ppo|main_ppo_regret' | head -n 8
echo "--- log"
LOG=$(ls -t "$ROOT"/logs/"$TAG"_*.log 2>/dev/null | head -n 1)
echo "$LOG"
tail -n 18 "$LOG" 2>/dev/null
