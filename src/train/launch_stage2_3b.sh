#!/usr/bin/env bash
# PREREG_v1 §3 "3B confirmation (secondary)": Qwen2.5-3B-Instruct, 50 steps, seeds 1-2.
# Arms: C0, E3·C1, best surviving Stage 1 baseline (E3·C6 λ=.25), plus native GiGPO(1) as a labelled secondary arm (D13).
# 4 GPUs: the Day-1 2-GPU 3B test ran out of GPU memory in update_actor at 12288 tokens/GPU (D14).
set -u
cd "$(dirname "$0")"
M=Qwen/Qwen2.5-3B-Instruct
export VAL_N=128 TEST_FREQ=10 SAVE_FREQ=5 VAL_BEFORE=False TIME=3-00:00:00 MAXTOK=${MAXTOK:-8192} MICRO=${MICRO:-4}
sub() { [ -n "${ONLY:-}" ] && ! [[ " $ONLY " == *" $1 "* ]] && return 0
  for s in ${SEEDS:-1 2}; do
    CKW="$4" ADV="${ADV:-grpo}" GIGPO_W="${GIGPO_W:-1.0}" ./submit_arm.sh "s2q3b_$1_s$s" $M "$2" "$3" $s 50 4 --nice=${NICE:-50}
  done; }
sub 01_C0        E1 C0     ""
sub 04_E3C1      E3 C1     "beta=0.25"
sub 11_E3C6l025  E3 C6     "lam=0.25"
ADV=gigpo GIGPO_W=1.0 sub 13_GiGPOw1 E1 native ""
