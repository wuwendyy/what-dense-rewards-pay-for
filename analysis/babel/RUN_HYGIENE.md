# Run hygiene and cost record (Babel)

Stages 1–4 through 2026-11-23 below; **Stage 5 has its own section at the end** (2026-12-01), because that is where most of the failure modes of this study actually appeared.

The GOAL_PROMPT §5 run-hygiene requirements, and how each was met:
- **One job = one arm × seed:** every job is one run, `src/train/submit_arm.sh`.
- **Resumable:** `trainer.resume_mode=auto` from checkpoints saved every 5 steps. The environment game schedule continues from the restored step (`fluxpo_verl/envs.py`).
- **Finished resume checkpoints deleted:** this happens automatically after the end-of-run merge (`run_arm.sbatch`). `fluxpo_work` stays at about 115 GB, well under the 500 GB quota.

## Preemption and restarts (all `s1_*`–`s4_*` runs, from `runs/*/launches.log`)

| | count |
|---|---|
| runs | 72 |
| job launches (incl. restarts) | 189 |
| preemption warnings (USR1, `preempt` partition) | 80 |
| automatic requeues after a crash (D12, at most 3 per run) | 17 |
| manual requeues of stalled runs (pre-D16 h* search) | 4 |

So a run launched about 2.6 times on average before finishing.

## Step time (seconds per training step, console `timing_s/step`)

| stage | steps logged | median | p90 | max |
|---|---|---|---|---|
| Stage 1 (ALFWorld 1.5B, 16×8, ≤50 turns, 2 GPU) | 456 | 1101 | 1965 | 33721 |
| Stage 2 (same, 50 steps) | 1091 | 931 | 2450 | 42370 |
| Stage 3 | 248 | 1113 | 1610 | 4131 |
| Stage 4 (WebShop 1.5B, 16×8, 15 turns) | 241 | 466 | 1250 | 6956 |

Two causes of the extreme maxima, both since fixed:
- the uncapped h* search: one step stuck for 9–12 h (D16)
- preemption during a step

A 50-step ALFWorld run takes about 13 h of GPU time at the median. In practice it takes 1–2 days of wall time.

## Failure modes found, in order (details in DECISIONS)

| decision | failure | fix |
|---|---|---|
| D9 | vLLM sleep-mode pool vs `expandable_segments` | dropped `expandable_segments` |
| D11 | `ray stop --force` in the job script killed other runs' Ray clusters on the same node | removed |
| D12 | Ray object store sized from node RAM (host OOM) | object store capped |
| D12 | WebShop: one product index per rollout slot (~330 GB) | slots share one server per worker |
| D12 | NCCL first-broadcast hangs and NVML errors on specific nodes | `NCCL_P2P_DISABLE=1`; those nodes excluded |
| D16 | h* breadth-first search without a state cap: one env worker grew to ~190 GB | search capped |

## Unattended operation

- `src/train/autopilot.sbatch` (D15) submits unsealed evaluations for every finished model, and the sealed ones once PREREG §5.1 holds.
- `fluxpo_work/watch.sh` flags runs that have ended or stalled (no log progress for 3 h).

## Stage 5 (2026-11-26 → 2026-12-01, `s5_*`, from `runs/*/launches.log` and the job logs)

| | count |
|---|---|
| runs (wave 1 screen + wave 2 + the exploratory arm) | 23 |
| job launches, including restarts | 52 |
| launches that were a restart (`restart>0`) | 26 |
| automatic requeues after a crash (`run_arm.sbatch`, ≤3 per job) | 12 |
| preemption / signal terminations | 2 |

**Half of all launches were restarts, and almost none of that was preemption.** Stage 1–4's restarts were
dominated by `preempt`-partition preemption; Stage 5's were dominated by **single-node faults that
auto-requeue disguised as queueing**:

| fault | logs affected | what it looks like from outside | decision |
|---|---|---|---|
| node resolves the torch distributed backend to Ascend **HCCL**, so any multi-GPU job dies at worker init | 6 | `PENDING (Priority)` at step 0/50, indistinguishable from waiting behind 510 jobs | D56, D57 |
| node-local **`/tmp` full** while extracting the planner shared library | 2 | run crashes at a mid-training step and requeues | D29 |
| **`TMPDIR` on NFS** — `datasets` worker cleanup raises `OSError: Errno 39`, which propagates as a fatal Ray error | 2 | job dies within a minute of starting, repeatedly | D37, self-inflicted by the fix for the row above |

**The node that runs landed on most often was the broken one.** `babel-m5-32` received 10 of the 52 launches,
more than any healthy node, because auto-requeue prefers an idle node and that node is reliably idle
*precisely because everyone's jobs fail on it*. That is a self-sustaining loop, and it is the quantitative
form of the lesson in D56: the signal to watch is the restart count and which node the requeues land on, not
the queue state. `analysis.stage5_status` now prints exactly that for every run.

Both faulty nodes (`babel-m5-32`, `babel-u9-20`) are in the training **and** evaluation exclude lists.
`src/train/launch_stage5_wave2.sh` now also checks every `sbatch` result and exits non-zero on a refusal,
because a QOS submit-limit rejection had silently dropped a whole arm from wave 2 once (D28, fixed in D68).
