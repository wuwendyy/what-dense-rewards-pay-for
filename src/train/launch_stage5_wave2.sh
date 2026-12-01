#!/usr/bin/env bash
# Stage 5 wave 2 (PREREG_v2 §2-3): CONFIRMATION of the arms the frozen selection rule picked from the wave-1 screen.
#   selection = top 3 by valid_seen vs C0  ->  B3_MVPO (+31.2), N4_C1L (+28.9), N7_C0L (+28.6)
#   no extra fusion qualifies (next fusion N3 is +10.5, far outside one bootstrap SE of the best).
# Seeds 1,2,3 x 50 steps, dev at 10/20/30/40/50. C0 and E3·C1 references are REUSED from Stage 2, not re-run.
#
# D29, corrected by D35 and confirmed by D51: the per-step cost is node-bound, not algorithm-bound. The
# same-node evidence is N3 vs N4 on babel-u9-28 agreeing to 2% (22.0 vs 21.5 min/step) while two A6000
# nodes differ 2.2x; D51 adds that two co-located runs do not split a node evenly (training passes take a
# 2x per-token hit, generation does not). So this does NOT pin one card type - narrowing the pool only
# starves scheduling. It allows every reported card type and relies on submit_arm.sh's slow-node excludes.
# ONLY="N4_C1L" and SEEDS="1" restrict the launch.
set -u
cd "$(dirname "$0")"
M=Qwen/Qwen2.5-1.5B-Instruct
export VAL_N=128 TEST_FREQ=10 SAVE_FREQ=5 VAL_BEFORE=False TIME=${TIME:-1-20:00:00}
# D35: per-step cost is node contention, not card type, so allow every reported card type and rely on the
# slow-node exclude list in submit_arm.sh instead of narrowing the card pool (which only starves scheduling).
export CONSTRAINT=${CONSTRAINT:-L40S|L40|A6000|6000Ada|A100_80GB}
STEPS=${STEPS:-50}
# D68: every sbatch result is checked. submit_arm.sh does propagate a rejection (exit 1), but this loop
# used to ignore it, so a QOS submit-limit refusal printed one error line and the launch carried on - which
# is exactly how the N7 arm was silently dropped from wave 2 on 11-28 (D28). The launcher now reports the
# refusals and exits non-zero, so a caller or a log reader cannot miss it.
OK="" ; BAD=""
sub() { [ -n "${ONLY:-}" ] && ! [[ " $ONLY " == *" $1 "* ]] && return 0
  for s in ${SEEDS:-1 2 3}; do
    if CKW="$4" ./submit_arm.sh "s5_$1_s$s" $M "$2" "$3" $s $STEPS 2 ${S5_SBATCH:-}; then
      OK="$OK s5_$1_s$s"
    else
      BAD="$BAD s5_$1_s$s"
    fi
  done; }
sub B3_MVPO  E3 MVPO ""
sub N4_C1L   E3 C1L  "beta=0.25,kappa=0.15"
sub N7_C0L   E3 C1L  "beta=0.0,kappa=0.15"

if [ -n "$BAD" ]; then
  echo "" >&2
  echo "SUBMISSION REFUSED for:$BAD" >&2
  echo "  accepted:${OK:- none}" >&2
  echo "  most likely the preempt_qos submit limit (100 jobs per user). Check with:" >&2
  echo "    squeue -u \$USER -h -o '%q' | grep -c preempt_qos" >&2
  echo "  Do NOT assume these arms are queued - they are not (D28, D68)." >&2
  exit 1
fi
echo "all submissions accepted:${OK:- none}"
