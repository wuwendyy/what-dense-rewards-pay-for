#!/usr/bin/env bash
# Stage 1 per PREREG_v1 §3: 1.5B, 30 steps, seed 0; dev eval at 10/20/30 on 128 dev games.
set -u
# ONLY="01_C0 02_E1C1" resubmits just those arms (resume from their checkpoints).
cd "$(dirname "$0")"
M=Qwen/Qwen2.5-1.5B-Instruct
export VAL_N=128 TEST_FREQ=10 SAVE_FREQ=5 VAL_BEFORE=False TIME=2-00:00:00
sub() { [ -n "${ONLY:-}" ] && ! [[ " $ONLY " == *" $1 "* ]] && return 0; CKW="$4" ADV="${ADV:-grpo}" GIGPO_W="${GIGPO_W:-1.0}" ./submit_arm.sh "s1_$1" $M "$2" "$3" 0 30 2; }
sub 01_C0            E1          C0     ""
sub 02_E1C1          E1          C1     "beta=0.25"
sub 03_E1shufC1      E1~shuffle  C1     "beta=0.25"
sub 04_E3C1          E3          C1     "beta=0.25"
sub 05_E3shufC1      E3~shuffle  C1     "beta=0.25"
sub 06_E3C2          E3          C2     "eta=0.25"
sub 07_E3C8          E3          C8     "eta=0.25,beta_mixed=0.1"
sub 08_E2C1          E2          C1     "beta=0.25"
sub 09_E3C5c05       E3          C5     "c=0.5"
sub 10_E3C5c025      E3          C5     "c=0.25"
sub 11_E3C6l025      E3          C6     "lam=0.25"
sub 12_E3C6l01       E3          C6     "lam=0.1"
ADV=gigpo GIGPO_W=1.0 sub 13_GiGPOw1  E1 native ""
ADV=gigpo GIGPO_W=0.5 sub 14_GiGPOw05 E1 native ""
