#!/usr/bin/env bash
# Waits for the eight 150-step long-horizon runs (D152) and exits when they are done or stuck.
#
# Must be started as a HARNESS-TRACKED background task: the exit is the only signal (D137, D151).
#
# Exits on:
#  (a) every arm has a merged actor            -> the long-horizon comparison can be computed
#  (b) an arm is neither finished nor queued   -> a failure disguised as queueing (D56)
#  (c) 2026-12-08 00:00                        -> a hard backstop; these are exploratory, not a deadline
#
# These runs are exploratory and outside every pre-registered family. Nothing here unseals anything.
W=/data/user_data/wendywu2/fluxpo_work
# C0 and FPI30 moved to Hanyu's account (her queue priority is ~5x ours); see her request file.
ARMS="E3C1 C0L C1L MVPO GiGPOTMN E3C6"
STOP=$(date -d '2026-12-08 00:00:00' +%s)
cd /data/user_data/wendywu2/FluxPO
while :; do
  q=$(squeue -u "$USER" -h -o '%j|%T' 2>/dev/null)
  short=0; absent=""
  for a in $ARMS; do
    r="h150_${a}_s0"
    [ -d "$W/runs/$r/final_hf" ] && continue
    short=$((short+1))
    grep -q "^fx_$r|" <<<"$q" || absent="$absent $a"
  done
  if [ "$short" -eq 0 ]; then echo "ALL 150-STEP RUNS COMPLETE (6 arms on this account): $ARMS"; exit 0; fi
  if [ -n "$absent" ]; then echo "STALLED: no actor and no job for:$absent  ($short of 6 still short)"; exit 0; fi
  if [ "$(date +%s)" -ge "$STOP" ]; then echo "BACKSTOP 12-08: $short of 6 still short"; exit 0; fi
  sleep 600
done
