#!/usr/bin/env bash
# WebShop anti-loop control (EXPLORATORY) — Hanyu's request of 2026-12-04, review §2 of
# shared/requests/2026-12-03_review_from_hanyu.md.
#
# Why: the report's Limitations say the anti-loop term was only ever tested on ALFWorld, and that is the
# single largest generalisation gap in the study. Hanyu's account has no WebShop environment
# (`fluxpo-wst`), so this one has to run here.
#
# Arm: N7 on WebShop — C1L with beta=0, kappa=.15, i.e. the anti-loop penalty with NO progress term, the
# same construction as the ALFWorld control arm. Reference is the existing `s4_C0_s0`; settings are
# Stage 4's exactly (40 steps, seed 0, 15 turns, 16x8, dev every 10) so the two are comparable.
#
# ONE THING TO CHECK EARLY: on WebShop `state_keys` falls back to the normalised observation text, since
# these trajectories carry no `state_hash`. If page text does not repeat the way ALFWorld states do, the
# penalty fires on nothing and the run is a silent no-op rather than a result. The coupling logs
# `loop_rate` per step, so check it at step 1-2:
#   python -c "import json;print([json.loads(l).get('coupling_diag',{}).get('loop_rate') for l in open('$W/runs/s6_N7ws_s0/fx/fx_steps.jsonl')][:3])"
# A loop_rate of 0.0 means the arm is not testing what it is meant to test.
set -u
cd "$(dirname "$0")"
M=Qwen/Qwen2.5-1.5B-Instruct
export CONDA_ENV=fluxpo-wst ENV_NAME=webshop MAX_STEPS=15 PROMPT_LEN=4096 VAL_N=128 TEST_FREQ=10 \
       SAVE_FREQ=5 VAL_BEFORE=False TIME=2-00:00:00
CKW="beta=0.0,kappa=0.15" ADV=grpo GIGPO_W=1.0 \
  ./submit_arm.sh "s6_N7ws_s0" $M W3 C1L 0 40 2 --nice=50
