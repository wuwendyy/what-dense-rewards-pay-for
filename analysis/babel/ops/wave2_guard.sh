#!/bin/bash
# One wake-up, on whichever comes first. Silence must never mean "fine".
#
# HOW TO START IT MATTERS. This script only echoes and exits; it cannot notify anyone by itself. Started
# with `nohup ... &` it is invisible to the harness, so its exit wakes nobody and the session goes on
# believing it is covered - which is what happened on 2026-12-02, where I told Wendy four times that the
# guard would wake me while it could not have (D137). Start it as a TRACKED background task (the Bash
# tool's run_in_background), which re-invokes the session when it exits. Its exit IS the signal.
#  (a) the four decisive runs are RUNNING or done -> release the two held Stage 3 replication jobs (D87),
#      then keep waiting for (b)/(c)/(d)
#  (b) every selected arm x seed has a merged actor -> the sealed-eval gate opens (PREREG_v2 §5.1)
#  (c) the PREREG_v3 cut passes                    -> §6a decides the rest
#  (d) a selected run is neither finished nor queued -> a hard failure disguised as queueing (D56)
W=/data/user_data/wendywu2/fluxpo_work
HELD="11363137 11363138"
CUT=$(date -d '2026-12-05 00:00:00' +%s)
cd /data/user_data/wendywu2/FluxPO
released=0
while :; do
  q=$(squeue -u "$USER" -h -o '%j|%T' 2>/dev/null)
  sel=$(cat results/babel/stage5/selection.txt 2>/dev/null)
  short=0; absent=""; waiting=0
  for stem in $sel; do for s in 1 2 3; do
    r="${stem}_s${s}"
    [ -d "$W/runs/$r/final_hf" ] && continue
    short=$((short+1))
    st=$(grep "^fx_$r|" <<<"$q" | cut -d'|' -f2)
    [ -z "$st" ] && absent="$absent $r"
    [ "$st" = "PENDING" ] && waiting=$((waiting+1))
  done; done
  # (a) HISTORICAL: the replication used to be released from here. It is now a Slurm dependency
  # (afterany on the four decisive jobs), so Slurm releases it whether or not this guard - or this
  # session - is alive. A session-bound process must not be the only thing standing between a queued
  # job and the window it needs (D120). The block below is harmless if the jobs are already released.
  # `absent` must be empty too: a run that fell out of the queue also drops `waiting` to zero, and that is
  # exactly when NOT to release - that run needs resubmitting and the replication would compete with it.
  # Found by dry-running this condition against live state, not by it going wrong.
  if [ "$released" -eq 0 ] && [ "$waiting" -eq 0 ] && [ -z "$absent" ]; then
    for j in $HELD; do scontrol release "$j" 2>/dev/null; done
    released=1
    echo "RELEASED the two held Stage 3 replication jobs ($HELD): no decisive wave-2 run is queued any more"
  fi
  [ "$short" -eq 0 ] && { echo "ALL COMPLETE: every selected arm x seed has a merged actor - the sealed-eval gate is open"; exit 0; }
  [ -n "$absent" ] && { echo "ATTENTION:$absent neither finished nor queued - resubmit or exclude the node (D56)"; exit 0; }
  # (e) a selected run is one preemption from being held forever. MaxBatchRequeue is 5, so Restarts=5 means
  # the next preemption parks the job and nothing says so: the symptom is a run that simply stops being
  # scheduled. s5_B3_MVPO_s3 reached Restarts=3 on 2026-12-03 after a 1h37 segment, so this is live.
  for stem in $sel; do for s in 1 2 3; do
    jid=$(squeue -u "$USER" -h -o '%i|%j' | grep "|fx_${stem}_s${s}$" | cut -d'|' -f1)
    [ -z "$jid" ] && continue
    rs=$(scontrol show job "$jid" 2>/dev/null | grep -oE 'Restarts=[0-9]+' | cut -d= -f2)
    [ -n "$rs" ] && [ "$rs" -ge 5 ] && { echo "ATTENTION: fx_${stem}_s${s} (job $jid) is at Restarts=$rs - the next preemption holds it forever; resubmit it as a NEW job (it resumes from its checkpoint) or move it off preempt"; exit 0; }
  done; done
  [ "$(date +%s)" -ge "$CUT" ] && { echo "CUT REACHED: 2026-12-05 00:00 ET passed with $short run(s) short of step 50 - PREREG_v3 §6a decides"; exit 0; }
  sleep 600
done
