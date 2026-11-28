#!/usr/bin/env bash
# Stage 5 wave 1 (shared/specs/STAGE5_PLAN_v1.md §3): single-seed screen of 2025-26 credit-assignment baselines and our
# fusions. Same settings as Stage 1 (1.5B, 30 steps, seed 0, 16x8 rollouts, dev every 10 steps) so Stage 1's C0, E3·C1,
# GiGPO(1), E3·C5, E3·C6 seed-0 runs are the references. ONLY="B1_GRAFT N1_GRAFTE3" restricts arms.
# Every run logs to WandB project fluxpo-babel (run_arm.sbatch, D21).
set -u
cd "$(dirname "$0")"
M=Qwen/Qwen2.5-1.5B-Instruct
export VAL_N=128 TEST_FREQ=10 SAVE_FREQ=5 VAL_BEFORE=False TIME=${TIME:-1-12:00:00}
SEED=${SEED:-0}; STEPS=${STEPS:-30}
sub() { [ -n "${ONLY:-}" ] && ! [[ " $ONLY " == *" $1 "* ]] && return 0
  CKW="$4" ADV="${ADV:-grpo}" GIGPO_W="${GIGPO_W:-1.0}" FX_EXTRA="${FXX:-}" AGG="${AGG_:-seq-mean-token-sum-norm}" \
    CLIP_HIGH="${CLIP_HIGH_:-0.2}" ./submit_arm.sh "s5_$1_s$SEED" $M "$2" "$3" $SEED $STEPS 2 ${S5_SBATCH:-}; }
# ---- 2025-26 baselines
sub B1_GRAFT      E3      GRAFT  ""
sub B2_GACA       E3      GACA   ""
sub B3_MVPO       E3      MVPO   ""
sub B4_TRCA       E3      TRCA   ""
ADV=gigpo FXX="+fx.tmn=True" sub B5_GiGPOTMN E3 native ""
AGG_=token-mean CLIP_HIGH_=0.28 FXX="+fx.dapo_rescale=True" sub B6_DAPO E3 C0 "outcome_norm=std"
# ---- our fusions
sub N1_GRAFTE3    E3      GRAFT  "prior_kappa=0.5"
sub N2_C1g        E3      C1g    "beta=0.2"
ADV=gigpo FXX="+fx.native_plus_beta=0.25 +fx.tmn=True" sub N3_GiGPOE3TMN E3 native ""
sub N4_C1L        E3      C1L    "beta=0.25,kappa=0.15"
sub N5_C6C1       E3      C6C1   "lam=0.25,beta=0.25"
sub N6_E3maxC1    "E3+max" C1    "beta=0.25"
# N7 (D25): the decisive mechanism control for N4 — the anti-loop term with NO progress term.
# C1L with beta=0 is exactly C0 + the centred anti-loop penalty (verified in tests/test_stage5.py).
sub N7_C0L        E3      C1L    "beta=0.0,kappa=0.15"
