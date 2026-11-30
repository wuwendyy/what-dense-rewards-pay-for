#!/usr/bin/env bash
# Stage 5 wave 2 (PREREG_v2 §2-3): CONFIRMATION of the arms the frozen selection rule picked from the wave-1 screen.
#   selection = top 3 by valid_seen vs C0  ->  B3_MVPO (+31.2), N4_C1L (+28.9), N7_C0L (+28.6)
#   no extra fusion qualifies (next fusion N3 is +10.5, far outside one bootstrap SE of the best).
# Seeds 1,2,3 x 50 steps, dev at 10/20/30/40/50. C0 and E3·C1 references are REUSED from Stage 2, not re-run.
#
# D27: pinned to L40S. Wave 1 showed the per-step cost is node-bound, not algorithm-bound
# (B3_MVPO on an A6000: timing_s/adv 0.4s but update_actor 1377s + gen 766s = 48 min/step, vs N7 on an
# L40S at 13.4 min/step).  At 48 min/step a 50-step run needs 40h and misses the deadline; on L40S it is ~12-18h.
# ONLY="N4_C1L" and SEEDS="1" restrict the launch.
set -u
cd "$(dirname "$0")"
M=Qwen/Qwen2.5-1.5B-Instruct
export VAL_N=128 TEST_FREQ=10 SAVE_FREQ=5 VAL_BEFORE=False TIME=${TIME:-1-20:00:00}
# D35: per-step cost is node contention, not card type, so allow every reported card type and rely on the
# slow-node exclude list in submit_arm.sh instead of narrowing the card pool (which only starves scheduling).
export CONSTRAINT=${CONSTRAINT:-L40S|L40|A6000|6000Ada|A100_80GB}
STEPS=${STEPS:-50}
sub() { [ -n "${ONLY:-}" ] && ! [[ " $ONLY " == *" $1 "* ]] && return 0
  for s in ${SEEDS:-1 2 3}; do
    CKW="$4" ./submit_arm.sh "s5_$1_s$s" $M "$2" "$3" $s $STEPS 2 ${S5_SBATCH:-}
  done; }
sub B3_MVPO  E3 MVPO ""
sub N4_C1L   E3 C1L  "beta=0.25,kappa=0.15"
sub N7_C0L   E3 C1L  "beta=0.0,kappa=0.15"
