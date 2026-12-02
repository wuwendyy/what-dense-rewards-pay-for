#!/usr/bin/env bash
#SBATCH --job-name=fx_autopilot
#SBATCH --time=3-00:00:00
#SBATCH --cpus-per-task=1
#SBATCH --mem=4G
#SBATCH --requeue
#SBATCH --open-mode=append
#SBATCH --output=/data/user_data/%u/fluxpo_work/logs/autopilot_%j.out
# Unattended eval submission so finished models never sit idle (the agent session cannot wake itself).
# Every 15 min:
#   1. every run with final_hf and no eval file / queued eval job gets valid_seen + train-probe (unsealed) evals;
#   0. any fx_ job Slurm put in REQUEUE_HOLD (MaxBatchRequeue=5 on Babel: a 6th preemption holds the job forever)
#      is released, so it re-enters the queue and resumes from its checkpoint (D17);
#   2. once EVERY Stage 2 primary run (D13: 6 arms x seeds 1-3) has final_hf, sealed valid_unseen evals are submitted for all
#      Stage 2 runs (PREREG §5.1-5.2: --sealed, sha256 only). Nothing here opens or prints any sealed result; the manifest
#      commit and unsealing stay manual (`analysis.unseal`).
#   3. the same for Stage 5 wave 2 (PREREG_v2 §5.1): only once EVERY selected arm x seed 1-3 has final_hf. The selected
#      arms come from results/babel/stage5/selection.txt, which `python -m analysis.stage5` writes from the frozen rule.
# The eval tag carries the run's REAL step count (counted from fx/traj), not a per-stage guess: Stage 5 wave 1 is
# 30 steps and wave 2 is 50, and a wrong tag would label a step-50 model's eval as step 30.
# Submit: sbatch -p lilab --qos=lilab_qos src/train/autopilot.sbatch     (priority 20000; on preempt_cpu_qos at
# priority 100 it kept being preempted, and an autopilot that is pending is an autopilot that does nothing)
set -u
U=$USER; W=/data/user_data/$U/fluxpo_work; REPO=/data/user_data/$U/FluxPO; EV=$REPO/src/eval
# One autopilot acts at a time. Two instances are submitted on different QoS lanes (lilab_qos has priority
# 20000 but almost no capacity; preempt_cpu_qos has capacity but priority 100), so whichever starts first
# does the work. Without this, both could submit the same eval and two jobs would write one output file.
# The §6a deadline cut as amended by PREREG_v3 (v2 had 2026-12-02, set from the poster-printing date rather
# than the 2026-12-07 report deadline). Kept in ONE place; analysis/stage5_endpoint.py holds the same value
# and a test asserts the two agree (test_stage5_cut_is_single_sourced). Change only via a new PREREG version.
FX_STAGE5_CUT=${FX_STAGE5_CUT:-2026-12-05 00:00:00}
LOCK=$W/autopilot.lock
hold_lock() {
  local owner
  if owner=$(cat $LOCK 2>/dev/null) && [ -n "$owner" ] && [ "$owner" != "$SLURM_JOB_ID" ]; then
    squeue -h -j "$owner" -o %T 2>/dev/null | grep -q RUNNING && return 1      # another instance is live
  fi
  echo "$SLURM_JOB_ID" > $LOCK; return 0
}
PRIMARY="01_C0 04_E3C1 05_E3shufC1 06_E3C2 09_E3C5c05 11_E3C6l025"
queued() { squeue -u $U -h -o "%j" | grep -qx "$1"; }
SKIP=$W/autopilot_skip.txt          # one run-name prefix per line; those runs are never evaluated (D20)
skipped() { [ -f $SKIP ] && grep -v '^#' $SKIP | grep -q . && for p in $(grep -v '^#' $SKIP); do [[ "$1" == $p* ]] && return 0; done; return 1; }
while true; do
  if ! hold_lock; then
    echo "$(date -Is) another autopilot ($(cat $LOCK)) is running; idling"
    sleep 900; continue
  fi
  for id in $(squeue -u $U -h -t RH,SE -o "%i %j" | awk '$2 ~ /^fx_/ {print $1}'); do
    echo "$(date -Is) release held job $id $(squeue -j $id -h -o '%j %r')"; scontrol release $id
  done
  for d in $W/runs/s[1-5]*_*/final_hf; do   # includes s2q3b_*, s5_*
    [ -d "$d" ] || continue
    run=$(basename $(dirname $d)); case $run in s4_*) continue ;; esac   # WebShop has its own dev/test path
    skipped $run && continue
    # The merged final_hf is the actor at the run's LAST step, i.e. the STEPS it was launched with (fx/config.json).
    # Do not count fx/traj dumps: per-trajectory logging was added mid-study (D11), so finished 30-step runs have as
    # few as 5 dumps, and that mislabelled their evals as step5/step20/step25 and burned the QOS submit limit (D34).
    n=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['STEPS'] or '')" $W/runs/$run/fx/config.json 2>/dev/null)
    case "$n" in ''|*[!0-9]*) n=$(case $run in s2*|s5_*_s[123]) echo 50 ;; *) echo 30 ;; esac) ;; esac
    tag="${run}_step${n}"
    for m in seen probe; do
      f=$W/eval/${m}_${tag}.jsonl
      if [ ! -s $f ] && ! queued "fx_ev_${m}_${tag}"; then
        echo "$(date -Is) submit $m $tag $($EV/submit_eval.sh $m $d $tag)"
      fi
    done
  done
  ready=1
  for k in $PRIMARY; do for s in 1 2 3; do [ -d $W/runs/s2_${k}_s$s/final_hf ] || ready=0; done; done
  if [ $ready = 1 ]; then
    for d in $W/runs/s2_*/final_hf; do
      run=$(basename $(dirname $d)); tag=${run}_step50
      skipped $run && continue
      if [ ! -s $W/eval/sealed_${tag}.jsonl ] && ! queued "fx_ev_sealed_${tag}"; then
        echo "$(date -Is) submit sealed $tag $(FLUXPO_UNSEAL=1 $EV/submit_eval.sh sealed $d $tag)"
      fi
    done
  fi
  # Stage 5 wave 2 (PREREG_v2 §5.1): sealed evals only once every selected arm x seed has finished.
  SEL=/data/user_data/$U/FluxPO/results/babel/stage5/selection.txt
  if [ -s $SEL ]; then
    ready5=1; have5=0
    for k in $(cat $SEL); do for s in 1 2 3; do
      if [ -d $W/runs/${k}_s$s/final_hf ]; then have5=$((have5+1)); else ready5=0; fi
    done; done
    # PREREG_v2 §6a: past the cut, evaluate what finished instead of waiting for a run that never will.
    # Without this the gate below would deadlock on a run short of step 50, and NO sealed eval would be
    # submitted at all. Runs short of 50 are excluded by their eval tag carrying the real step count.
    CUT=$(date -d "$FX_STAGE5_CUT" +%s 2>/dev/null || echo 0)
    if [ $ready5 = 0 ] && [ "$CUT" != 0 ] && [ "$(date +%s)" -ge "$CUT" ] && [ $have5 -gt 0 ]; then
      echo "$(date -Is) stage5 sealed: past the §6a cut with $have5/9 runs finished; proceeding on those"
      ready5=1
    fi
    if [ $ready5 = 1 ]; then
      for k in $(cat $SEL); do for s in 1 2 3; do
        run=${k}_s$s; d=$W/runs/$run/final_hf; [ -d "$d" ] || continue
        skipped $run && continue
        # Same reason as the unsealed block above: dump count != step count, because _dump_traj failures are
        # swallowed. A run that really did 50 steps but lost one dump was recorded as "step 49" here and its
        # sealed eval would NEVER have been submitted. STEPS from fx/config.json is authoritative, and
        # final_hf only exists when the last checkpoint equals STEPS.
        n=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['"'"'STEPS'"'"'] or '"'"''"'"')" $W/runs/$run/fx/config.json 2>/dev/null)
        case "$n" in ''|*[!0-9]*) n=50 ;; esac
        if [ "$n" -lt 50 ]; then
          echo "$(date -Is) stage5 sealed: SKIP $run, configured for $n steps, not 50"
          continue
        fi
        # PREREG_v2 §6a applies to TIME, not just to the step count: a run that reaches step 50 after the cut
        # is excluded "whatever step it reached". Without this check the autopilot would keep submitting
        # sealed evals after the cut and those runs would silently enter the primary comparison.
        fin=$(stat -c %Y "$d" 2>/dev/null || echo 0)
        if [ "$CUT" != 0 ] && [ "$fin" -gt "$CUT" ]; then
          echo "$(date -Is) stage5 sealed: SKIP $run, finished after the §6a cut ($(date -d @$fin -Is))"
          continue
        fi
        tag=${run}_step${n}
        if [ ! -s $W/eval/sealed_${tag}.jsonl ] && ! queued "fx_ev_sealed_${tag}"; then
          echo "$(date -Is) submit sealed $tag $(FLUXPO_UNSEAL=1 $EV/submit_eval.sh sealed $d $tag)"
        fi
      done; done
    else
      echo "$(date -Is) stage5 sealed: waiting, not every selected arm x seed has final_hf yet"
    fi
  fi
  # D65: build AND COMMIT the Stage 5 sealed manifest as soon as every sealed eval exists.
  # This is the one step whose ordering carries the whole sealing guarantee - the commit is the evidence
  # that the hashes were fixed before anyone saw a number - and it is safe to automate because `manifest`
  # reads *.meta.json and file bytes for sha256 only and never parses a success field. It is also the step
  # most likely to be done late, or after someone peeks, if it waits for a human.
  # Hard gates: only when manifest reports zero missing, only the manifest file is staged, and the unseal
  # is NEVER run here - that one stays manual (STAGE5_FINISH_RUNBOOK.md).
  if [ -s $SEL ] && [ "${FX_AUTO_MANIFEST:-1}" = 1 ]; then
    MANF=$REPO/results/babel/stage5/sealed_manifest.json
    if ! git -C $REPO ls-files --error-unmatch results/babel/stage5/sealed_manifest.json >/dev/null 2>&1; then
      # The per-run existence loop that used to live here duplicated what `manifest` already decides, and
      # the two disagreed on the one case that matters: a seed EXCLUDED by the §6a cut never gets a
      # merged actor or a sealed eval, so this gate could never open and the manifest was never built -
      # a silent stall whose symptom is identical to "still training". `manifest` reads only *.meta.json
      # and file bytes for sha256, never a success field, so it is safe to run at any time; it now
      # separates `missing` (block) from `excluded` (proceed), and that is the only gate we need.
      need=0
      if [ $need = 0 ]; then
        echo "$(date -Is) stage5: every sealed eval exists -> building the manifest"
        ( cd $REPO && PYTHONPATH=src python -m analysis.stage5_endpoint manifest ) 2>&1 | sed 's/^/  /'
        miss=$(python3 -c "import json;print(len(json.load(open('$MANF'))['missing']))" 2>/dev/null || echo 99)
        if [ "$miss" = 0 ]; then
          export GIT_SSH_COMMAND="env -u SSH_AUTH_SOCK ssh -o IdentitiesOnly=yes -i $HOME/.ssh/id_ed25519"
          ( cd $REPO && git pull --rebase -q \
            && git add results/babel/stage5/sealed_manifest.json \
            && git -c user.name="$(git config user.name)" -c user.email="$(git config user.email)" \
                 commit -q -m "[stage5] sealed manifest committed by the autopilot before any unseal (D65)" \
            && git push -q ) \
            && echo "$(date -Is) stage5: MANIFEST COMMITTED AND PUSHED - the unseal is now unblocked (manual)" \
            || echo "$(date -Is) stage5: manifest built but commit/push failed; commit it by hand before unsealing"
          # verify is read-only (sha256 of file bytes, no success field parsed), so confirming the hashes
          # now means whoever picks this up starts from a checked chain rather than taking it on trust.
          ( cd $REPO && PYTHONPATH=src python -m analysis.stage5_endpoint verify ) 2>&1 | sed 's/^/  /'
          echo "$(date -Is) stage5: READY TO UNSEAL - run FLUXPO_UNSEAL=1 python -m analysis.stage5_endpoint unseal (see STAGE5_FINISH_RUNBOOK.md)"
        else
          echo "$(date -Is) stage5: manifest still lists $miss missing file(s); not committing"
        fi
      fi
    fi
  fi
  sleep 900
done
