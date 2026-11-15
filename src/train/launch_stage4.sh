#!/usr/bin/env bash
# Stage 4 (WebShop, exploratory; DECISIONS D10): 1.5B, 40 steps, 16 goals x 8 rollouts, 15 turns, seeds 0-1.
# Dev = WebShop sessions 500-627 every 10 steps. --nice keeps Stage 1-3 jobs ahead in the queue.
# ONLY="C0 W3C1" restricts arms; SEEDS="0 1" by default.
set -u
cd "$(dirname "$0")"
M=Qwen/Qwen2.5-1.5B-Instruct
export CONDA_ENV=fluxpo-wst ENV_NAME=webshop MAX_STEPS=15 PROMPT_LEN=4096 VAL_N=128 TEST_FREQ=10 SAVE_FREQ=5 \
       VAL_BEFORE=False TIME=2-00:00:00
sub() { [ -n "${ONLY:-}" ] && ! [[ " $ONLY " == *" $1 "* ]] && return 0
  for s in ${SEEDS:-0 1}; do
    CKW="$4" ADV="${ADV:-grpo}" GIGPO_W="${GIGPO_W:-1.0}" FX_EXTRA="${FXX:-}" ./submit_arm.sh "s4_$1_s$s" $M "$2" "$3" $s 40 2 --nice=100
  done; }
sub C0          W3          C0     ""
FXX="+fx.outcome=score" sub C0graded W3 C0 ""
sub W3C1        W3          C1     "beta=0.25"
sub W3chronoC1  "W3~chrono" C1     "beta=0.25"
sub W3shufC1    "W3~shuffle" C1    "beta=0.25"
ADV=gigpo GIGPO_W=1.0 sub GiGPOw1 W3 native ""
