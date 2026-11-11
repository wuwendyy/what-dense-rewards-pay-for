# Four-week research plan (Nov 5 – Dec 1, 2026)

Team 30: Wendy Wu (W), Hanyu Zhou (H). Budget: about 9 hours per week per person; experiments run on Babel while we work. Poster: we plan for **Dec 1 as the hard deadline** (the earlier of the two sessions). Report deadline: not on the project page, confirm on Canvas.

Run counts follow the tiers in `RESEARCH_PLAN.md` §4.3 (P0 = 12 runs, P1 = 32, P2 = 23). Time per run is unknown until test T3 (week 1), so every gate below can cut scope; nothing is promised beyond P0.

## Overview

| Week | Dates | Theme | Gate at the end |
|---|---|---|---|
| 1 | Thu Nov 5 – Wed Nov 11 | Infrastructure, preregistration, reproduce A0 and A1 | **G1 (Nov 11):** infrastructure tests pass; tier cut-off decided |
| 2 | Thu Nov 12 – Wed Nov 18 | Main comparison (P0: 4 arms × 3 seeds) | **G2 (Nov 18):** does the candidate beat outcome-only and the shuffle placebo? |
| 3 | Thu Nov 19 – Wed Nov 25 | Controls, hacking, optimizers, second environment (P1) | **G3 (Nov 25):** stop launching new runs; decide what the story is |
| 4 | Thu Nov 26 – Tue Dec 1 | Finish runs, analysis, poster | **G4 (Dec 1):** results frozen; poster printed or ready |

US Thanksgiving is Nov 26–27: plan no new launches that need attention on those days; long jobs may run through them.

## Week 1 (Nov 5–11): infrastructure and preregistration

Goal: everything needed to launch arms safely, and one honest reproduction of the floor and the treatment.

| Date | W | H |
|---|---|---|
| Thu Nov 5 | Project Hours. Submit the queue probes (T1) and the 7–8B scale-check job (queues in parallel). | Project Hours. Request or confirm Babel access; log in; set up the shared repo. |
| Fri Nov 6 | Smoke test of the 3B GRPO stack (5 steps); test interruption and resume (T2); record seconds per step and peak memory (T3). Check that the veRL build supports DAPO and GSPO. | ScienceWorld and Sokoban environments running; reader for the rollout logs. |
| Sat–Sun Nov 7–8 | **Write and freeze the preregistration** (primary endpoint, evaluation step, split, seeds, kill criteria, hacking metrics). Add the rollout-diversity assertion (earlier lesson: a per-request sampler seed made all 8 rollouts of a prompt identical). | Evaluation harness: held-out success with paired bootstrap by game; per-step dynamics logging (entropy, length, zero-advantage fraction, invalid-action rate). |
| Mon Nov 9 | Reproduce A0 (outcome-only GRPO) once, short run. | Hacking metrics: cycle mass, backtracking, repeated-state rate, length at equal success. |
| Tue Nov 10 | Reproduce A1 (candidate reward) once; check the outcome gap and cycle identities offline. | Plot scripts for learning curves and the arm table. |
| Wed Nov 11 | **G1 review together (30 min):** T1–T3 results, cost per run, queue wait. Fix the P0/P1/P2 cut-off. | Same. |

Deliverables: preregistration file; working launch scripts; T1–T3 table; cost per run. Gate G1 fails if resume is unreliable or a 3B step is too slow: fix resume, or move the study to 1.5B, before launching anything.

## Week 2 (Nov 12–18): main comparison (P0)

Goal: the core evidence for the question "does the candidate reward beat outcome-only, and is it the content of the signal?"

- **Runs:** A0 outcome-only, A1 candidate, A5 shuffled progress, A2 ProCredit-style, each with 3 seeds (12 runs). One job per arm and seed; resumable; submitted in a batch on Nov 12.
- **W:** monitor runs daily (diversity assertion, dynamics logs, preemption count); run evaluation on completed runs; write the Method section skeleton and the related-work text from `RESEARCH_PLAN.md`.
- **H:** evaluation of finished runs; learning-curve and arm-comparison figures; start the hacking casebook (10 sampled trajectories per arm); write the Data section.
- **Nov 15 (mid-week check, 20 min):** any run collapsed or not diverse? If more than a quarter of runs fail for infrastructure reasons, pause and fix before continuing.
- **Gate G2 (Nov 18):** compare A1 with A0 and A5 on held-out games with paired intervals, as preregistered.
  - Candidate beats both: go on to P1 as planned.
  - Candidate does not beat the shuffle or the floor: this is a result. Spend week 3 on the diagnosis (zero-advantage fraction, all-fail groups, the Dark Room check) and on one revision of the reward (v2), then retest A1-v2 against A0 and A5.

## Week 3 (Nov 19–25): controls, hacking, generalization (P1)

Goal: show the result is not hacking and holds beyond one setting.

| Block | Runs | Owner | Answers |
|---|---|---|---|
| Remaining arms A3 (Tev-style), A4 (GiGPO), A6 (marginal-matched shuffle), A7 (turn index), 3 seeds | 12 | W | content vs position vs rival designs |
| Guard-ablation arms on 1.5B (no cycle guard, β ≥ ½, reward-space coupling), 2 seeds | 6 | W | hacking; the Dark Room check (E-norm) |
| ScienceWorld: A0, A1, best baseline, 2 seeds | 6 | H | second environment |
| Optimizers: A0 and A1 under DAPO and GSPO, 2 seeds | 8 | W | granularity (RQ6) |
| v2 reward (if G2 called for it) | 3 to 6 | W | revised design |

- **H** runs the evaluation and the hacking metrics on everything that finishes, and updates the casebook.
- **Nov 22 (mid-week check):** are P1 jobs started? If the queue is slow, cut: keep A3, A6, A7 and ScienceWorld; drop the optimizer block and the 1.5B guard arms last.
- **Order of work (decided Nov 5):** exact planner progress is the core. **Estimated progress** (planner-free certificate, injected noise) runs only if compute allows after the core arms are launched. **New ideas** start only when the core analysis is complete (held-out comparison, placebos, hacking checks, dynamics); until then no new reward variants beyond the single planned v2.
- **Gate G3 (Nov 25):** no new launches after this point except re-runs of failed jobs. Write the one-paragraph claim: what holds, what does not, with the intervals. The 7–8B check and the noise sweep (P2) run only if nodes are free; they are not required.

## Week 4 (Nov 26–Dec 1): finish, analyze, present

Goal: frozen results, a clear poster, and a report skeleton.

| Date | Work |
|---|---|
| Thu–Fri Nov 26–27 | Let running jobs finish. Collect results; no new launches. Draft the poster layout (problem, approach and setup, results and lessons). |
| Sat Nov 28 | Final evaluation of every finished run with the preregistered protocol. Build the final tables and figures. |
| Sun Nov 29 | **Freeze results.** Anything unfinished is reported as unfinished. Write the poster text. |
| Mon Nov 30 | Poster review together; print (check the print shop turnaround early). Rehearse the 3-minute poster talk. |
| Tue Dec 1 | **Poster session.** This is the last day for the poster; nothing is planned after it. |

After the poster: report in ACL format (6–9 pages) from the section mapping in `RESEARCH_PLAN.md` §9; deadline to be confirmed on Canvas.

## Standing routines

- **Daily (10 minutes, W):** job status, preemptions, diversity assertion, disk use (500 GB quota; delete resume checkpoints of finished runs).
- **Twice a week (30 minutes, W and H):** Tuesday or Wednesday and Saturday: results, blockers, next launches. Every member should be able to explain the whole pipeline (course rule): each runs the full pipeline once on a small case by Nov 11.
- **Results hygiene:** no peeking at held-out numbers during design choices; endpoints and kill criteria fixed in the preregistration; report seed-level numbers next to pooled ones.

## Kill criteria and scope cuts (decided in advance)

| Trigger | Action |
|---|---|
| Resume unreliable or a 3B step is too slow (G1) | Fix first; else move to 1.5B for all arms |
| More than a quarter of runs fail for infrastructure reasons | Pause launches; repair; re-queue |
| Candidate ≤ shuffle placebo at G2 | Report as a finding; diagnose; one v2 attempt; do not add more arms |
| Queue wait for 4-GPU jobs far above plan | Cut P1 from the bottom: optimizers, then guard arms; keep A3, A6, A7 |
| Not enough time in week 4 | Report unfinished arms as unfinished; do not rerun to chase a result |

## Open items to confirm this week

- Report deadline on Canvas.
- Babel: queue wait for 4-GPU jobs, resume reliability, cost per run (tests T1–T3).
- Whether the veRL build supports DAPO and GSPO.
- Whether the WebShop per-turn progress signal is valid (stretch only; skipped if not).
