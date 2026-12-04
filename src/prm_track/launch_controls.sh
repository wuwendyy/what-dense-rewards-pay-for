#!/usr/bin/env bash
# Control runs from analysis/babel_prm/REVIEW_2026-12-03.md §8. Not pre-registered: exploratory controls, single seed,
# reported as such. Run from a compute node that has /data/user_data mounted (the fx_host job), repo at
# /data/user_data/$USER/FluxPO.   ONLY="C0inv N7inv" restricts the launch;  DRY=1 prints the commands.
#
# Setting = the seed-0, 30-step references they are compared with (Stage 1 C0, Stage 3 injection, Stage 5 wave-1 N7):
# Qwen2.5-1.5B-Instruct, seed 0, 30 steps, 16 x 8, dev 128 games every 10 steps, then valid_seen 140 x 4 and the train
# probe, held by afterok (never a sealed eval).
#
#   C0inv     C0 + invalid-action penalty, fx path: A_t -= 0.15 (inv_t - group mean)    vs s1_01_C0
#   N7inv     anti-loop (C1L beta 0, kappa .15) + the same penalty                      vs p6_C0inv and s5_N7_C0L_s0
#             -> does the anti-loop gain survive a baseline that already penalises invalid actions?
#             c = kappa = 0.15 so the two penalties differ only in which turns they hit (prm_track/inv_penalty.py).
#   GRPOstd   verl-agent's GRPO as shipped (coupling=native) with its standard -0.1 invalid-action penalty: the
#             literal standard baseline. Differs from C0 in two ways (std-normalised advantages computed over all turn
#             rows, and the penalty), so it measures the baseline level, not the penalty alone.
#   E1fpi019  E1 + 1.9% inert false positives: pays the same share of ALL steps as E1+err0/0/0.3 (0.3 x 5.5% backward =
#             1.65%; 1.65 / 87.3% inert = 1.9%), separating which steps are paid from how many. Each corrupted backward
#             step swings by unit + |d| and each inert one by unit, so this matches the count of paid steps, not their mass.
set -u
cd "$(dirname "$0")"
M=Qwen/Qwen2.5-1.5B-Instruct
export VAL_N=128 TEST_FREQ=10 SAVE_FREQ=5 VAL_BEFORE=False WANDB_PROJECT=fluxpo-prm-track TIME=${TIME:-20:00:00}
want() { [ -z "${ONLY:-}" ] || [[ " $ONLY " == *" $1 "* ]]; }
W=/data/user_data/$USER/fluxpo_work
# Same submit-then-evals helper as launch_track.sh.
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

want C0inv    && FX_EXTRA="+fx.inv_kappa=0.15" \
                 run p6_C0inv_s0 30 -- ./submit_prm.sh p6_C0inv_s0 $M E1 C0 0 30 2
want N7inv    && CKW="beta=0.0,kappa=0.15" FX_EXTRA="+fx.inv_kappa=0.15" \
                 run p6_N7inv_s0 30 -- ./submit_prm.sh p6_N7inv_s0 $M E3 C1L 0 30 2
want GRPOstd  && ADV=grpo IAP=True IAP_COEF=0.1 \
                 run p6_GRPOstd_s0 30 -- ./submit_prm.sh p6_GRPOstd_s0 $M E1 native 0 30 2
want E1fpi019 && CKW="beta=0.25" \
                 run p6_E1fpi019_s0 30 -- ./submit_prm.sh p6_E1fpi019_s0 $M "E1+err0/0.019/0" C1 0 30 2
exit 0
