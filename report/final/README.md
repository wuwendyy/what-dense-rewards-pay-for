# Final report

The submitted report. Self-contained like the version folders (`main.tex`, `sections/`, `figures/` with the scripts
and HTML sources that draw them, `custom.bib`, `acl.sty`, `acl_natbib.bst`, with `\vdir` set for `final/`), so it
compiles locally (`latexmk -pdf main.tex`) and on Overleaf with Menu -> Main document = `final/main.tex`. See
`docs/REPORT_SYNC.md`.

## How this draft was assembled (12/7)

Base: Wendy's `report/wendy/v2_1207/` (framing as a controlled study of what a dense reward should pay for;
Introduction, Related Work, Data, Method, the properties table and Discussion, Conclusion, Ethics). From Hanyu's
`report/hanyu/v2/`: the 150-step results (RQ2, RQ3, Robustness, Discussion, Limitations, Appendix A.7), the compact
example in RQ2 (Figure 3), the seven-estimator count, Dupty et al.'s specifics, and Team Member Contributions.

Corrections to the base: the claims the 150-step runs contradict; the estimator list (group Monte Carlo was missing,
hindsight counted twice; four estimators were trained, not three); "held-out" -> seen split for the task-type
breakdown; the Figure 1 reference; "five of the eight" -> seven; "points" -> % (absolute differences).

Restored 12/7 evening from committed files: the loop credit 3.16 of the 30%-inert planner
(`results/babel/stage0/audit_q15_err.json`), the 150-step dev curves (`results/babel/longrun/dev_curves.json`, now in
Robustness and Limitations), the window averages (`results/babel/longrun/windows.json`, Appendix A) and the seed-1
injected-error contrast (`results/babel/stage3/seed1.json`, RQ2). Removed: the claim that GRPO trained for 150 steps
stays at 15--17% training success, whose only source was hand-written text in `analysis/babel_prm/overview/build.py`;
restore it if the run's log or evaluation is committed under `results/`. Added to Limitations: native GiGPO beats the
primary arm on the sealed set.

Open: Team Member Contributions need Wendy's agreement (comment in `sections/10_contributions.tex`); the reference
`wang2026darkroom` (arXiv 2607.21273) was added by Wendy and not checked here.

## 12/7, late evening (Hanyu's requests)

- Units: differences between success rates in pts (points), success rates in %; Method defines the convention; the
  ablations figure's axis redrawn as "Delta success (pts)".
- Appendix Figure (`fig:prompts`): verl-agent's ALFWorld and WebShop prompt templates, verbatim (commit 20bd331).
- Table headers: "Agreement" / "Sign agreement" spans "all / moving" over a divider; the other headers are single cells
  (Table 2, the appendix offline table, the efficiency table). The appendix offline table is now full width.
- GRPO at 150 steps: dev success 14.1 -> 34.4% (steps 25..150) restored in RQ2, Robustness, Limitations and a new
  appendix table (`tab:longrun`) of all 150-step dev curves. Source: the evidence page text (commit e4823de); replace
  it with `results/babel_prm/dynamics/runs/p7_h150C0_s0.json` once the run is post-processed (held-out evals queued).
- Proofreading Wendy's changes: the seed-1 injection contrast is on the seen split (140 tasks), not dev; RQ3 no longer
  says the 75%-miss planner has low loop credit (its offline loop credit is .43) and now notes that the check also
  flags the backward-paying planner (.32), which trained well (+6.6 pts, one seed); the GiGPO limitation is merged
  into "Implementation and baselines"; the rank correlation moved to Appendix A.3.

## 12/7, ~23:00 (Hanyu's requests; merged with Wendy's 22:14-22:43 revisions)

- Prompt figure: titled blocks (tcolorbox `promptbox`), fields in braces in a contrasting color, shorter caption.
- Figure 2 axis: "Delta success rate (pts)".
- Merged Wendy's revisions (citation checks, repository link, consistency fixes, Contributions) with the edits above.
  Where both changed a sentence: her wording plus pts; RQ3's one-sided sentence keeps the backward-planner false alarm
  instead of the 75%-miss clause; Robustness keeps the GRPO comparison; Limitations combines her description of how each
  150-step run was evaluated with GRPO's status. To fit nine pages: duplicated sentences removed (Introduction's last
  sentence, RQ1's placebo pointer, the Conclusion's first sentence); the WebShop penalty result moved to Limitations.

## 12/7, ~23:15 (merged with Wendy's 22:49 and 23:03 commits)

- Contributions: section authorship kept (Hanyu confirmed with Wendy); wording as in report/hanyu/v2.
- Page limit: no cuts for now (more results are coming; final trimming after they land). The cuts made since the last
  commit only to fit nine pages are restored; the main text is about 0.75 column over nine pages.
- Long runs: the progress-only "collapse" (53998ce) was a mid-write evaluation file, retracted by Wendy (5e36f63); the
  settled step-100 value is 41.4% (b52c560), so at step 100 the sealed 50-step ordering holds on the dev check
  (penalty + progress 73.4, penalty 64.1, progress 41.4, GRPO 28.9). Held-out evaluations of the long runs will not
  finish before the deadline and are not reported; the dev-curve comparison stays, labeled exploratory. The
  penalty-only run stopped at 113 steps, so its step-100 point is final.


## 12/7, ~23:25: final trim for resubmission (Hanyu's version)

Main text (Abstract through Contributions) ends on page 9. Trimmed by removing repeats (the Introduction's closing
recommendation, RQ1's placebo pointer, the Conclusion's opening, the WebShop content point in Robustness and
Limitations, the budget sentence in Robustness) and moving three supporting details to the appendix (h* validation to
A.1, the rank correlation to A.3; the budget change was already in A.7). "Our runs stop at 50 steps" now says main runs.
The PDF Wendy submitted earlier (`Final Report.pdf`, built at 50cef9e) does not contain these changes.

## 12/7, ~23:35: check against docs/REPORT_SPEC.md and docs/REPORT_REQUIREMENTS.md

All required sections present; title, Team 30, names and Andrew IDs; ACL style (official acl.sty, preprint mode);
main text ends on page 9; the repository link is public (HTTP 200); the 35 cited keys and custom.bib equal Wendy's
checked set at 50cef9e; no unresolved references; no secrets matched in tracked files. Added: WebShop's domain in Data
(a shopping website), and the GPU types in the setup table (from the launch scripts' default constraint).

## Submitted version

`11768-final-report-team30.pdf` is the final version submitted to Canvas on 12/7: compiled from this folder at 23:32,
with both additions above (committed as `666e01f`); 19 pages, main text ends on page 9; sha256 `c5f20bcae17d629a...`.
It supersedes `Final Report.pdf`, Wendy's earlier submission built at `50cef9e`.
