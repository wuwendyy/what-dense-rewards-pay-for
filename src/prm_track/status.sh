#!/usr/bin/env bash
# One status line per teammate-track run (default prefix p5_): queue state, logged steps, error lines since the
# latest launch, merged final model, and the two end-of-run eval files. Reads only training logs and unsealed eval
# files; never a sealed one.
#
# /data/user_data is mounted only on compute nodes, so run this inside any running job of yours:
#   srun --jobid=$(squeue -u $USER -h -t R -o %i | head -1) --overlap -n1 -c1 --mem=1G \
#        bash /data/user_data/$USER/FluxPO/src/prm_track/status.sh [prefix]
# (Compute-node sshd was unreliable on 12/1; `srun --overlap` goes through Slurm instead.)
P=${1:-p5_}
W=/data/user_data/$USER/fluxpo_work
[ -d "$W/runs" ] || { echo "no $W/runs here: run this inside a job on a compute node (see header)"; exit 1; }
printf "%-16s %-10s %6s %5s %6s %-22s %s\n" run state steps err final "eval seen/probe lines" job
for d in "$W"/runs/${P}*/; do
  r=$(basename "$d")
  j=$(squeue -u "$USER" -h -n "fx_$r" -o %i 2>/dev/null | head -1)
  st=$( [ -n "$j" ] && squeue -h -j "$j" -o %T 2>/dev/null )
  L=$(ls -t "$W"/logs/arm_fx_${r}_*.out 2>/dev/null | head -1)
  [ -z "$j" ] && [ -n "$L" ] && j=$(basename "$L" .out | sed "s/^arm_fx_${r}_//") && st=$(sacct -j "$j" -X -n -o State 2>/dev/null | head -1 | tr -d ' ')
  n=$(cat "$d/fx/fx_steps.jsonl" 2>/dev/null | wc -l | tr -d ' ')
  err=0
  if [ -n "$L" ]; then
    s=$(grep -n "\[launch\] 20" "$L" | tail -1 | cut -d: -f1)
    err=$(tail -n +"${s:-1}" "$L" | grep -cE "Traceback|OutOfMemory|out of memory|Error executing job")
  fi
  f=$([ -d "$d/final_hf" ] && echo yes || echo no)
  steps=$(python3 -c "import json,sys; print(json.load(open(sys.argv[1])).get('STEPS') or '')" "$d/fx/config.json" 2>/dev/null)
  es=$(cat "$W/eval/seen_${r}_step${steps}.jsonl" 2>/dev/null | wc -l | tr -d ' ')
  ep=$(cat "$W/eval/probe_${r}_step${steps}.jsonl" 2>/dev/null | wc -l | tr -d ' ')
  printf "%-16s %-10s %6s %5s %6s %-22s %s\n" "$r" "${st:-?}" "$n/${steps:-?}" "$err" "$f" "$es/$ep" "${j:-?}"
done
