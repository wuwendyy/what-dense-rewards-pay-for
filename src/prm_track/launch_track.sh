#!/usr/bin/env bash
# Teammate track launches (shared/specs/teammate/07_TRACK_PLAN_v1.md B2). Run from a compute node that has
# /data/user_data mounted (the fx_host job), with the repo at /data/user_data/$USER/FluxPO.
#   ONLY="PPO E6C1"  restricts the launch;  DRY=1 prints the commands instead of submitting.
# Screen setting = Stage 1 / Stage 5 wave 1: Qwen2.5-1.5B-Instruct, seed 0, 30 steps, 16 x 8, dev 128 games every 10.
set -u
cd "$(dirname "$0")"
M=Qwen/Qwen2.5-1.5B-Instruct
export VAL_N=128 TEST_FREQ=10 SAVE_FREQ=5 VAL_BEFORE=False WANDB_PROJECT=fluxpo-prm-track
# Critic for the PPO rungs: same base model as the actor, lr 10x the actor's (Turn-PPO; verl-agent's ALFWorld PPO
# example). Parameters and optimiser are offloaded to CPU because a second trainable 1.5B model does not fit next to
# the actor and vLLM on a 48 GB card (plan B3 risk (a)).
CRITIC="critic.model.path=$M critic.optim.lr=1e-5 critic.model.use_remove_padding=True \
critic.model.enable_gradient_checkpointing=True critic.ppo_micro_batch_size_per_gpu=16 \
critic.ppo_max_token_len_per_gpu=16384 critic.model.fsdp_config.param_offload=True \
critic.model.fsdp_config.optimizer_offload=True"

want() { [ -z "${ONLY:-}" ] || [[ " $ONLY " == *" $1 "* ]]; }
W=/data/user_data/$USER/fluxpo_work
# The critic rungs die in critic_init_model if verl-agent's dp_critic.py does not import (DECISIONS P7). Check that
# here, on the submitting node, rather than finding out after a queue wait.
if { want PPO || want TurnPPO; } && [ "${DRY:-0}" != 1 ]; then
  /data/user_data/$USER/miniconda3/envs/fluxpo/bin/python -c "import verl.workers.critic.dp_critic" 2>/dev/null \
    || { echo "verl-agent critic does not import: run src/prm_track/fix_verl_agent.sh first" >&2; exit 1; }
fi
# Submit one training run, then (EVALS=1, default) its end-of-run valid_seen and train-probe evals, held by
# --dependency=afterok so they start only once training exits 0. run_arm.sbatch requeues itself (same job id) on
# preemption and crashes, so the dependency waits through those; a run that finally fails leaves the evals
# DependencyNeverSatisfied, which is visible in squeue. Never a sealed eval (05_RULES).
run() {   # run RUN_ID STEPS -- submit-command...
  local run_id=$1 steps=$2; shift 3
  echo "+ $*"
  [ "${DRY:-0}" = 1 ] && return 0
  local out id; out=$("$@") || { echo "SUBMIT FAILED: $out" >&2; return 1; }
  echo "$out"; id=$(printf '%s\n' "$out" | awk '/Submitted batch job/ {print $4}' | tail -1)
  [ -n "$id" ] || { echo "no job id in sbatch output: $out" >&2; return 1; }
  [ "${EVALS:-1}" = 1 ] || return 0
  for m in seen probe; do
    echo "  eval $m ${run_id}_step${steps} after job $id: $(../eval/submit_eval.sh $m $W/runs/$run_id/final_hf \
      ${run_id}_step${steps} --dependency=afterok:$id)"
  done
}

# rung 1: E6 ridge value refit online every step on the policy's own data, as the potential in C1 (beta .25 = E3·C1's)
want E6C1   && CKW="beta=0.25" run p5_E6C1_s0 30 -- ../train/submit_arm.sh p5_E6C1_s0 $M E6 C1 0 30 2
# rung 2: verl-agent's PPO as shipped (whole outcome on every turn, GAE inside each turn row, gamma = lam = 1)
want PPO    && ADV=gae FX_EXTRA="$CRITIC" run p5_PPO_s0 30 -- ../train/submit_arm.sh p5_PPO_s0 $M E3 native 0 30 2
# rung 3: Turn-PPO, turn-level GAE over the trajectory (gamma .99, lam .9), through prm_track.main
want TurnPPO && ADV=gae FX_EXTRA="$CRITIC +fx.prm=turn_gae +fx.prm_gamma=0.99 +fx.prm_lam=0.9" \
                run p5_TurnPPO_s0 30 -- ./submit_prm.sh p5_TurnPPO_s0 $M E3 native 0 30 2
exit 0
