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

Removed for lack of a committed source (restore if the run files are committed): the offline loop credit 3.16 of the
30%-inert planner; the 150-step dev success of the penalty-only run (cluster files); the partial long runs
(`analysis/babel/LONG_HORIZON_PARTIAL.md`); the seed-1 injected-error contrast (`analysis/babel/STAGE3_SEED1.md`).

Open: Team Member Contributions need Wendy's agreement (comment in `sections/10_contributions.tex`); the reference
`wang2026darkroom` (arXiv 2607.21273) was added by Wendy and not checked here.
