#!/usr/bin/env bash
# Tiers 1-2 of the 12/4 run plan (analysis/babel_prm/REVIEW_2026-12-03.md): what the anti-loop term removes, whether
# targeting matters, and two long-horizon references. Exploratory, outside every pre-registered family; each run is
# followed by valid_seen (140 x 4) and train-probe evals held by afterok, never a sealed eval. Run from a compute node
# with /data/user_data mounted.   ONLY="C1Lself_s0 C1Lret_s0" restricts;  DRY=1 prints the commands.
#
# tier 1 (nice 0)
#   C1Lself_s0     anti-loop on unchanged-state steps only, seed 0, 30 st    vs s5_N7_C0L_s0, s1_01_C0
#   C1Lret_s0      anti-loop on genuine returns only (main line D55), 30 st  vs the same; C1Lself + C1Lret = C1L exactly
#   h150C0_s0      C0 at 150 steps: the reference Wendy's D152 set lacks      (replaces her queued fx_h150_C0_s0)
#   h150FPI30_s0   E1 + 30% inert false positives at 150 steps               (replaces her queued fx_h150_FPI30_s0)
#   E1fpi019_s1    1.9% inert, seed 1, 30 st                                 vs s3_E1err_fp{b,i}30_s1 (main line)
# tier 2 (nice 100, so tier 1 starts first)
#   C1Lself_s1     seed 1, 50 steps                                          vs s5_N7_C0L_s1, s5_N4_C1L_s1, s2_01_C0_s1
#   C1Lret_s1      seed 1, 50 steps                                          (all step 50, valid_seen)
#   C1Lshuf_s0     placebo: C1L's indicators permuted within the group, 30 st vs s5_N7_C0L_s0, s1_01_C0
# tier 3 (12/5, after the seed-0 split: unchanged-state only +9.5, returns only -7.7, full anti-loop +28.6)
#   C1Lself_s2     seed 2, 50 steps                                          vs s5_N7_C0L_s2, s2_01_C0_s2 (step 50)
#   C1Lret_s2      seed 2, 50 steps                                          (with seed 1: two seeds at 50 steps)
#   C1Lrn_s0       returns + "Nothing happens" only, 30 st: C1L without its   vs s5_N7_C0L_s0, s1_01_C0
#                  information-gathering penalty (look/examine/clean/cool)
#
# Settings match the references: 30/50-step runs as Stage 1/5 (dev 128 games every 10 steps); 150-step runs as
# src/train/launch_horizon.sh (dev every 25 steps, same arms and kwargs) except SAVE_FREQ 5 instead of 25, which changes
# only how much a preemption loses, not the training.
set -u
cd "$(dirname "$0")"
M=Qwen/Qwen2.5-1.5B-Instruct
export VAL_N=128 VAL_BEFORE=False WANDB_PROJECT=fluxpo-prm-track SAVE_FREQ=5
want() { [ -z "${ONLY:-}" ] || [[ " $ONLY " == *" $1 "* ]]; }
W=/data/user_data/$USER/fluxpo_work
run() {   # run RUN_ID STEPS -- submit-command...   (same helper as launch_track.sh / launch_controls.sh)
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
AL="beta=0.0,kappa=0.15"        # N7's anti-loop setting (beta 0: no progress term)
# Per-run settings go as prefix assignments: they reach submit_prm.sh (and sbatch --export=ALL) through the function.

# ---------------- tier 1
want C1Lself_s0   && TEST_FREQ=10 TIME=20:00:00 CKW=$AL \
                     run p7_C1Lself_s0 30 -- ./submit_prm.sh p7_C1Lself_s0 $M E3 C1Lself 0 30 2
want C1Lret_s0    && TEST_FREQ=10 TIME=20:00:00 CKW=$AL \
                     run p7_C1Lret_s0 30 -- ./submit_prm.sh p7_C1Lret_s0 $M E3 C1Lret 0 30 2
want h150C0_s0    && TEST_FREQ=25 TIME=2-12:00:00 CKW= \
                     run p7_h150C0_s0 150 -- ./submit_prm.sh p7_h150C0_s0 $M E3 C0 0 150 2
want h150FPI30_s0 && TEST_FREQ=25 TIME=2-12:00:00 CKW="beta=0.25" \
                     run p7_h150FPI30_s0 150 -- ./submit_prm.sh p7_h150FPI30_s0 $M "E1+err0/0.3/0" C1 0 150 2
want E1fpi019_s1  && TEST_FREQ=10 TIME=20:00:00 CKW="beta=0.25" \
                     run p7_E1fpi019_s1 30 -- ./submit_prm.sh p7_E1fpi019_s1 $M "E1+err0/0.019/0" C1 1 30 2
# ---------------- tier 2
want C1Lself_s1   && TEST_FREQ=10 TIME=1-12:00:00 CKW=$AL \
                     run p7_C1Lself_s1 50 -- ./submit_prm.sh p7_C1Lself_s1 $M E3 C1Lself 1 50 2 --nice=100
want C1Lret_s1    && TEST_FREQ=10 TIME=1-12:00:00 CKW=$AL \
                     run p7_C1Lret_s1 50 -- ./submit_prm.sh p7_C1Lret_s1 $M E3 C1Lret 1 50 2 --nice=100
want C1Lshuf_s0   && TEST_FREQ=10 TIME=20:00:00 CKW=$AL \
                     run p7_C1Lshuf_s0 30 -- ./submit_prm.sh p7_C1Lshuf_s0 $M E3 C1Lshuf 0 30 2 --nice=100
# ---------------- tier 3 (nice 0: these now carry the mechanism section)
want C1Lself_s2   && TEST_FREQ=10 TIME=1-12:00:00 CKW=$AL \
                     run p7_C1Lself_s2 50 -- ./submit_prm.sh p7_C1Lself_s2 $M E3 C1Lself 2 50 2
want C1Lret_s2    && TEST_FREQ=10 TIME=1-12:00:00 CKW=$AL \
                     run p7_C1Lret_s2 50 -- ./submit_prm.sh p7_C1Lret_s2 $M E3 C1Lret 2 50 2
want C1Lrn_s0     && TEST_FREQ=10 TIME=20:00:00 CKW=$AL \
                     run p7_C1Lrn_s0 30 -- ./submit_prm.sh p7_C1Lrn_s0 $M E3 C1Lrn 0 30 2
exit 0
