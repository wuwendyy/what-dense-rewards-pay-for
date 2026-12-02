# ops — the one-shot guard that watches wave 2

`wave2_guard.sh` wakes once, on whichever comes first:

- every selected arm × seed has a merged actor → the sealed-eval gate opens (`PREREG_v2 §5.1`)
- the `PREREG_v3` cut passes → §6a decides the rest
- a selected run is neither finished nor queued → a hard failure disguised as queueing (D56)

The Stage 3 replication jobs are **no longer released from here**: they carry a Slurm dependency
(`afterany` on the four decisive wave-2 jobs), so Slurm releases them whether or not this guard, or the
session that started it, is still alive. A session-bound process must never be the only thing between a
queued job and its window (D120). Set one the same way if you ever hold a job again:

```bash
DEC=$(squeue -u $USER -h -o '%i|%j' | awk -F'|' '$2 ~ /^fx_s5_.*_s[123]$/ {printf "%s%s", s, $1; s=":"}')
scontrol update JobId=<held> Dependency=afterany:$DEC && scontrol release <held>
```
 Run it from the repo root:

```bash
nohup bash analysis/babel/ops/wave2_guard.sh >> "$FX_WORK/logs/wave2_guard.log" 2>&1 &
```

**Why the release condition also requires `absent` to be empty.** A run that falls out of the queue drops
`waiting` to zero just as surely as all four starting does — and that is precisely when the replication must
*not* be released, because the missing run needs resubmitting and the replication would compete with it for
the window. The first version checked only `waiting`, and would have released at the worst moment. Found by
dry-running the condition against live queue state, not by it going wrong.

**Silence must never mean "fine".** Each of the three exits prints a line saying which one fired. A guard
that only reports success is indistinguishable from a guard that died.

**`pkill -f wave2_guard.sh` kills the shell that runs it**, because that command line contains the pattern.
Kill it by PID.
