#!/usr/bin/env bash
# Long-horizon check (EXPLORATORY, outside the pre-registration).
#
# Why this exists: every claim in the study is at a 30-50 step budget, and PREREG_v2 says in writing that
# "the ranking may differ at convergence". That sentence is a liability until someone tests it. These runs
# test it directly: the same arms at 150 steps, so the 50-step ordering can be compared with a 150-step one.
#
# Fresh runs, not resumed. The step-50 checkpoints were deleted under the disk quota and only `final_hf`
# survives; restarting from those weights would reset the optimizer state and the LR schedule, which is a
# confound on exactly the quantity being measured. A fresh run costs ~1.7x more and has no such confound.
#
# One seed each: this answers "does the ordering survive", not "how big is the effect at 150".
# Label every result from these runs EXPLORATORY. They are not in any pre-registered family.
set -u
cd "$(dirname "$0")"
M=Qwen/Qwen2.5-1.5B-Instruct
export VAL_N=128 TEST_FREQ=25 SAVE_FREQ=25 VAL_BEFORE=False
export TIME=${TIME:-2-12:00:00}          # 150 steps x ~17 min = ~43 h; 60 h leaves margin for preemption
SEED=${SEED:-0}; STEPS=${STEPS:-150}
# nice: these must never outrank the wave-2 confirmation runs in the queue.
sub() { [ -n "${ONLY:-}" ] && ! [[ " $ONLY " == *" $1 "* ]] && return 0
  CKW="$4" FX_EXTRA="${FXX:-}" ./submit_arm.sh "h150_$1_s$SEED" $M "$2" "$3" $SEED $STEPS 2 --nice=200; }

# The reference. Without it "gain" is undefined at this horizon.
sub C0        E3  C0   ""
# The arm that carried the pre-registered confirmation (task-stage rules, no planner).
sub E3C1      E3  C1   "beta=0.25"
# The decisive control: anti-loop only, no progress term. At 50 steps it was within .3 of the full arm;
# if that still holds at 150, the progress term is doing nothing and we should say so louder.
sub C0L       E3  C1L  "beta=0.0,kappa=0.15"
# The hacked arm. Does paying inert steps stay fatal with three times the budget, or does the agent
# train out of the loop? This is the one result that could genuinely flip.
sub FPI30     "E1+err0/0.3/0"  C1  "beta=0.25"

# ---- the arms that actually worked, at the long horizon ----------------------------------------
# Wendy, 12-03: the diagnostic set above answers "does the ordering survive", but the question people
# will ask is "do the signals that worked keep working". These four are the ones that gained:
#   N4_C1L  our headline arm (the pre-registered confirmation ran C1 without the anti-loop term; C1L is
#           the Stage 5 arm and the one the report leads with)
#   MVPO    highest in the wave-1 screen (+31.2)
#   GiGPO   highest on the sealed held-out set, and it uses no progress signal at all
#   E3C6    the Tev-style baseline the poster calls "strongest"; our arm is null against it at 50 steps,
#           so whether that stays null at 150 is the single most load-bearing open question
sub C1L       E3  C1L  "beta=0.25,kappa=0.15"
sub MVPO      E3  MVPO ""
ADV=gigpo FXX="+fx.tmn=True" sub GiGPOTMN E3 native ""
sub E3C6      E3  C6   "lam=0.25"
