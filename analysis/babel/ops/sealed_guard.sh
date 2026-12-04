#!/usr/bin/env bash
# Waits for the nine sealed valid_unseen evaluations; exits when the manifest can be built.
#
# Must be started as a HARNESS-TRACKED background task (run_in_background), never with `&`: this
# script's EXIT is the only signal, and an untracked copy notifies nobody. D137 and D151 are the same
# mistake twice; the check after a wait is "is the tracked task alive", not "is a process running".
#
# It asks `stage5_endpoint` where a sealed file lives instead of globbing for it here. A second copy of
# that path logic is a second thing to get wrong: the first draft of this script globbed
# runs/<r>/rollouts/*valid_unseen* and matched nothing at all, so the guard would have waited for ever
# while the files sat in eval/sealed_<run>_step50.jsonl. Tested against a FINISHED Stage 2 eval, not only
# against the missing ones - a detector only tried on absent files is untested in the direction that matters.
#
# Exits on:
#  (a) all nine sealed files present  -> build the manifest     [the wanted path]
#  (b) a run has no file and no job   -> a failure disguised as queueing (D56)
#  (c) the PREREG_v3 cut passes       -> §6a decides the rest
#
# Never reads a sealed success/reward value: existence only.
cd /data/user_data/wendywu2/FluxPO
source /data/user_data/wendywu2/miniconda3/etc/profile.d/conda.sh && conda activate fluxpo
CUT=$(date -d '2026-12-05 00:00:00' +%s)
while :; do
  q=$(squeue -u "$USER" -h -o '%j|%T' 2>/dev/null)
  read -r missing absent <<<"$(PYTHONPATH=src python - "$q" <<'PY'
import sys, os
sys.path.insert(0, "src")
from analysis.stage5_endpoint import sealed_path, RES
q = sys.argv[1] if len(sys.argv) > 1 else ""
sel = open(f"{RES}/stage5/selection.txt").read().split()
missing, absent = 0, []
for stem in sel:
    for s in (1, 2, 3):
        if sealed_path(stem, s):
            continue
        missing += 1
        if f"fx_ev_sealed_{stem}_s{s}" not in q:
            absent.append(f"{stem}_s{s}")
print(missing, ",".join(absent) or "-")
PY
)"
  if [ "$missing" = "0" ]; then echo "ALL SEALED EVALS PRESENT: the manifest can be built"; exit 0; fi
  if [ "$absent" != "-" ]; then echo "STALLED: no sealed file and no queued eval for: $absent"; exit 0; fi
  if [ "$(date +%s)" -ge "$CUT" ]; then
    echo "CUT PASSED with $missing sealed evals still missing - PREREG_v3 §6a decides the rest"; exit 0; fi
  sleep 240
done
