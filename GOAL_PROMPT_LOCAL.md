# Goal prompt — local agent, FluxPO report finishing

Give this to the agent on Wendy's laptop. It has the repo but **not** the cluster: no Slurm, no
`/data/user_data/wendywu2/fluxpo_work`, no GPUs. Everything below is doable from a clone alone.

---

## Your job

Finish the course report in `report/final/` so it compiles, says only what the committed data supports, and
is ready to submit. **You write the report. You do not run experiments** — there is nothing to run on this
machine, and the cluster agent owns anything that touches `results/`.

Course deadline has passed its late window; treat the report as the only deliverable.

## Read these first, in order

1. `report/final/README.md` — how `final/` is assembled and from what.
2. `shared/requests/2026-12-07_final_version_for_wendy.md` — how Hanyu merged the two drafts, what he
   changed in Wendy's version and why, and **§4: four numbers he removed for want of a committed source**.
3. `analysis/babel/FINAL_REPORT.md` — the long-form result write-up every report number comes from.
4. `analysis/babel/STAGE5_REPORT.md` §0 — the sealed, pre-registered primary endpoint. This is the
   strongest thing in the project and the numbers in it are the ones to quote.

## The rule that matters most

**Every number in the report must come from a file in `results/` or from a report in `analysis/babel/`
that cites one, and must carry a `% src:` comment saying which.** This is the project's own rule and the
reason the report is trustworthy. If you cannot find a source for a number, do not keep it and do not
reconstruct it from memory — cut it and say in your handoff that you cut it.

`PYTHONPATH=src python -m analysis.audit_report_numbers` re-checks reports against their JSON and fails on
a mismatch. It needs only the repo. Run it after you touch numbers.

## First task: put back what §4 removed — the data is committed now

Hanyu cut four things on 12-07. All four now have a source in the repo:

| what he cut | where it is now |
|---|---|
| 30%-inert planner's loop-closure **3.16** | `results/babel/stage0/audit_q15_err.json`, key `E1+err0/0.3/0` → `cycle_violation_mean` = 3.1641. **It was always there** — findable, not missing. |
| revisit-penalty 150-step dev **44.5 / 57.8 / 64.8 / 64.1** | `results/babel/longrun/dev_curves.json`, run `h150_C0L_s0`, steps 25/50/75/100 |
| the partial long-run numbers | `results/babel/longrun/windows.json` and `analysis/babel/LONG_HORIZON_PARTIAL.md` |
| seed-1 injected contrast **+4.6** | `results/babel/stage3/seed1.json` → `contrast.seed1` |

**`dev_curves.json` carries more than he asked for and it is better evidence than what the Limitations
currently cite.** It has held-out dev curves for five of the long runs, not just one:

| run | step 25 | 50 | 75 | 100 |
|---|---|---|---|---|
| `h150_C0L_s0` penalty only | .445 | .578 | .648 | .641 |
| `h150_C1L_s0` penalty + progress | .516 | .586 | .609 | **.734** |
| `h150_E3C1_s0` progress only | .156 | .219 | .383 | — |

Two things follow and both belong in the report, replacing the weaker training-task windows currently
quoted in Limitations:

- **C1L is above C0L at step 100 (.734 vs .641).** The progress term is still contributing at 100 updates,
  not only at the 50 the sealed confirmation covers.
- **Progress-only is far behind both at every checkpoint.** The ordering does not reverse with horizon.

State both as **exploratory, single seed, dev split, runs unfinished**. They are not pre-registered and
must not be presented as confirmation.

## What is still true and must not be softened

- The sealed primary endpoint, three seeds, Holm over six comparisons, manifest committed before the
  unseal: C0 .144 → penalty-only .446 → penalty+progress .539 → MVPO .575.
- Our own coupling is **null** against the strongest baseline in its pre-registered family. Report it as
  null; do not let a longer-horizon number quietly replace that.
- **"Gamed within 30 updates" was retracted** and must not come back. The inert-paying arm's excess credit
  is flat from update 0 and its loop reward halves; it pays for loops the base policy already makes. It is
  a mis-specified reward, not learned exploitation. See `FINAL_REPORT.md` Limitations.
- Native GiGPO, a secondary arm cut from the pre-registered family by the Stage 1 rule, **beats** our
  primary arm on the same sealed set. Keep that in Limitations.

## Second task: the GitHub footnote Hanyu asked about

Add one footnote on the first page pointing at the repository, phrased so it stays true after the rename
Wendy is considering (see below). Prefer the repo URL over a bare name. Confirm the final URL with Wendy
before committing it.

## Third task: the things only Wendy can answer

`shared/requests/2026-12-07_final_version_for_wendy.md` §5 lists four. Do not guess any of them:

1. **Team Member Contributions** — two drafts of this section exist and they disagree. Ask her which.
2. **`wang2026darkroom` (arXiv 2607.21273)** — cited in the intro and related work; she needs to confirm it
   says what the sentence claims.
3. Who assembles `final/`.
4. The unit and table choices Hanyu made on both their behalf.

Also still open in `main.tex`: **Hanyu's Andrew ID**, and the title.

## Build

```bash
cd report/final && latexmk -pdf main.tex
```

Body must stay inside the course's 9 pages; Limitations, References, Ethics, Contributions and the
Appendix do not count. Last measured: body 7 pages. If `inconsolata.sty` is missing, that is a local
TeX install gap — install it rather than deleting the line, since Overleaf has it.

## What you must not do

- **Do not touch `results/`, `src/`, or anything under `analysis/babel*/`.** Those are the cluster agent's
  and are the evidence the report cites; changing them here breaks the audit and risks a merge conflict.
- **Do not invent a number, including one you are confident you remember.** Every transcription error this
  project has had came from copying by hand.
- Do not re-run or reinterpret the sealed endpoint. It was unsealed once, by pre-registration, and that is
  the whole point of it.

## Cluster state, as of 2026-12-07 21:23 — context, not something to wait on

No 150-step run has finished and none will in time. Penalty-only is at 113/150, penalty+progress 105,
progress-only 94, the Tev baseline 25, MVPO 39 and GiGPO+TMN 11; the last two are in `REQUEUE_HOLD` after
repeated launch failures and will not resume without an admin release. **The Tev baseline at 25 of 150 is
why "is our null against it real or budget-limited" stays open** — say so in Limitations rather than
implying the long runs settled it.
