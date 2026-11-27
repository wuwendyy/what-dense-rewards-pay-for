# Run hygiene and cost record (Babel, through 2026-11-23)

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

## Hardware provenance for course reporting

A November 26 check matched the available FluxPO Slurm job logs to accounting records, including preempted attempts. No H100 allocation appeared in the Stage 1–4 training launch logs. The only H100 allocation identified in the FluxPO job records was an interrupted Stage 1 `valid_seen` evaluation (job 11197900). The evaluation restarted from scratch on an RTX A6000 and wrote the retained result after completing on that GPU.
