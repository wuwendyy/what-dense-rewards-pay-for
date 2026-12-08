# Goal: finish the report in `report/final/`

You have the repo, not the cluster — no Slurm, no GPUs, no `fluxpo_work`. Everything below works from a clone.

**Do the work: edit the `.tex`, build, read the PDF, fix what you see, repeat until it is submit-ready.** Don't hand back a plan. The report is the only deliverable left.

## The rule

Every number carries a `% src:` comment naming the file it came from, and that file is in `results/` or is a report in `analysis/babel/` that cites one. No source → cut it and say you cut it. After touching numbers run `PYTHONPATH=src python -m analysis.audit_report_numbers` — verified to run from a
bare clone (24 numbers checked, 0 off), so it needs nothing off the cluster and a failure from it is real.

## 1. Put back the four numbers Hanyu cut

He cut them 12-07 for want of a committed source (`shared/requests/2026-12-07_final_version_for_wendy.md` §4). All four have one now:

| cut | source |
|---|---|
| 30%-inert loop-closure **3.16** | `results/babel/stage0/audit_q15_err.json` → `E1+err0/0.3/0` → `cycle_violation_mean` = 3.1641 — it was always there |
| 150-step dev **44.5 / 57.8 / 64.8 / 64.1** | `results/babel/longrun/dev_curves.json` → `h150_C0L_s0`, steps 25/50/75/100 |
| the partial long-run numbers | `results/babel/longrun/windows.json` |
| seed-1 injected contrast **+4.6** | `results/babel/stage3/seed1.json` → `contrast.seed1` |

## 2. Swap the Limitations long-run sentence for the dev curves

`dev_curves.json` holds held-out dev for five long runs — better evidence than the training-task windows quoted there now:

| run | 25 | 50 | 75 | 100 |
|---|---|---|---|---|
| C0L penalty only | .445 | .578 | .648 | .641 |
| C1L penalty + progress | .516 | .586 | .609 | **.734** |
| E3C1 progress only | .156 | .219 | .383 | — |

Two claims, both **exploratory — one seed, dev split, runs unfinished**: the progress term is still contributing at 100 updates (.734 vs .641), and the ordering does not reverse with horizon. The Tev baseline reached 25 of 150, so whether our null against it is real or budget-limited stays open — say so rather than implying the long runs settled it.

## 3. Footnote the repo URL on page 1

`https://github.com/wuwendyy/what-dense-rewards-pay-for` — renamed from FluxPO on 12-07, so use this and
not the old name. GitHub redirects the old URL, but a footnote in a submitted report should not rest on a
redirect.

## Do not soften these

- Sealed primary endpoint, 3 seeds, Holm over 6 comparisons, hash manifest committed before the unseal: C0 .144 → penalty .446 → penalty+progress .539 → MVPO .575.
- Our coupling is **null** against the strongest baseline in its pre-registered family. A longer-horizon number does not quietly replace that.
- **"Gamed within 30 updates" is retracted.** The inert-paying arm's excess credit is flat from update 0 and its loop reward halves: it pays for loops the base policy already makes. Mis-specified reward, not learned exploitation.
- Native GiGPO, cut from the family by the Stage 1 rule, **beats** our primary arm on the same sealed set. Keep it in Limitations.

## Ask Wendy — do not guess

Same file, §5: which Team Member Contributions version; whether `wang2026darkroom` (arXiv 2607.21273) says what the citation claims; the unit and table choices Hanyu made for both of them. Also open in `main.tex`: Hanyu's Andrew ID, and the title.

## Build

`cd report/final && latexmk -pdf main.tex`, or `pdflatex -interaction=nonstopmode main.tex` three times if
`latexmk` is absent. Verified to build from a bare clone of this repo with nothing but `pdflatex`: 16 pages,
**body 8** — Limitations starts on p9 and it, References, Ethics, Contributions and the Appendix don't count
against the 9-page body limit, so there is one page of room. `\vdir` is why the paths work both from `report/`
and from `report/final/`; leave it alone.

## Off limits

`results/`, `src/`, `analysis/babel*/` — the cluster side owns them and they are the evidence this report cites; editing them here breaks the audit and invites a conflict. Never type a number from memory. Never re-unseal the endpoint.
