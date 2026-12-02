#!/usr/bin/env bash
# Second seed for the two Stage 3 error-injection arms that carry the headline contrast.
#
# WHY ONLY THESE TWO, AND WHY NO NEW C0: the claim is "two false-positive rates of the same size, opposite
# consequences" — a contrast BETWEEN the two arms (gain, cycle mass, proxy-true gap), not either arm's
# absolute gain over C0. Replicating the contrast therefore needs these two arms on a second seed and
# nothing else, which is 2 runs instead of 4.
#
# NOT PRE-REGISTERED. Stage 3 is exploratory (PREREG_v1 §3, single seed by design). This adds a replication
# seed to an exploratory result; it must never enter P1/P2 and must be reported as a replication of an
# exploratory finding, with n=2 stated.
#
# Submitted HELD so it cannot take the scheduling window from the four wave-2 runs that decide whether the
# pre-registered confirmation has three seeds or one. Release with:
#   scontrol release <jobid>        # once those four are RUNNING
# TIME is set from measured need (30 steps x ~20 min = 10h) rather than left wide: a long limit is what
# kept backfill from ever slotting a job (D86).
set -u
cd "$(dirname "$0")"
M=Qwen/Qwen2.5-1.5B-Instruct
export VAL_N=128 TEST_FREQ=10 SAVE_FREQ=5 VAL_BEFORE=False TIME=16:00:00
sub() { CKW="beta=0.25" ./submit_arm.sh "s3_$1_s1" $M "$2" C1 1 30 2 --hold; }
sub E1err_fpi30    "E1+err0/0.3/0"      # pays for steps where nothing changes  — the fatal one
sub E1err_fpb30    "E1+err0/0/0.3"      # over-pays genuine backward steps      — the tolerated one
