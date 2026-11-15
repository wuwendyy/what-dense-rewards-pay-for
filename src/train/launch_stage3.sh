#!/usr/bin/env bash
# Stage 3 per PREREG_v1 §3: 1.5B, 30 steps, seed 0. Error-type doses on E1·C1(.25) and beta sweep on E3·C1.
# S1-01/02/04 are reused as the C0 / E1 dose-0 / E3 beta=.25 points.
set -u
# ONLY="01_C0 02_E1C1" resubmits just those arms (resume from their checkpoints).
cd "$(dirname "$0")"
M=Qwen/Qwen2.5-1.5B-Instruct
export VAL_N=128 TEST_FREQ=10 SAVE_FREQ=5 VAL_BEFORE=False TIME=2-00:00:00
sub() { [ -n "${ONLY:-}" ] && ! [[ " $ONLY " == *" $1 "* ]] && return 0; CKW="$4" ./submit_arm.sh "s3_$1" $M "$2" "$3" 0 30 2; }
sub E1err_fn75     "E1+err0.75/0/0"     C1 "beta=0.25"
sub E1err_fpi30    "E1+err0/0.3/0"      C1 "beta=0.25"
sub E1err_fpb30    "E1+err0/0/0.3"      C1 "beta=0.25"
sub E1state1       "E1+state1"          C1 "beta=0.25"
sub E1flip95_25    "E1+flip0.95/0.25"   C1 "beta=0.25"
sub E3C1b010       E3                   C1 "beta=0.1"
sub E3C1b050       E3                   C1 "beta=0.5"
sub E3C1b075       E3                   C1 "beta=0.75"
