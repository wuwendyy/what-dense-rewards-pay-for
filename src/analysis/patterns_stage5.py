"""PREREG_v2 §4 secondary: the behaviour-pattern families of PATTERNS_STAGE2.md, re-run on the Stage 5 winners.

Same feature extraction, same game-paired bootstrap and the same reference (C0) as Stage 2 -- this module only
repoints `analysis.patterns` at the Stage 5 wave-2 runs and renders the families as tables instead of Stage 2's
bespoke prose. The C0 reference is Stage 2's seed-1-3 runs, reused and not re-run (PREREG_v2 §2).

The question this answers is narrower than Stage 2's: wave 1 found that an arm with ONLY an anti-loop penalty
(N7) matches the arm that also has a progress term (N4), so the patterns worth reading are the ones that would
differ if the progress term were doing something -- revisit and no-new-state rates, steps-to-hold, the
subgoal stage distribution, and whether the gain is concentrated in the loop-related families or spread across
all of them.

Sealing: inherits `analysis.patterns._check_path`, so it can never open eval/sealed_* or a primary_endpoint.json.

PYTHONPATH=src python -m analysis.patterns_stage5
"""
from __future__ import annotations

import json
import os
import re

import analysis.patterns as P

TOTAL = 50          # PREREG_v2 §2: wave 2 is 50 steps

REPO = P.REPO
ARMS5 = ["B3_MVPO", "N4_C1L", "N7_C0L"]
LABEL5 = {"01_C0": "C0 (GRPO)", "B3_MVPO": "MVPO-style", "N4_C1L": "C1L (progress + anti-loop)",
          "N7_C0L": "C0L (anti-loop only)", "base": "base (untrained)"}
# the families to tabulate: (block, sub-path to the diffs dict, heading)
FAMILIES = [
    ("f1_action_mix", ("seen", "all", "diffs"), "Action mix (valid_seen)"),
    ("f2_subgoals", ("seen", "diffs"), "Subgoal progress (valid_seen)"),
    ("f3_search", ("seen", "all", "diffs"), "Search and latency (valid_seen)"),
    ("f4_loops", ("seen", "all", "diffs"), "Looping and wasted moves (valid_seen)"),
    ("f5_reasoning", ("all", "diffs"), "Reasoning surface (valid_seen)"),
    ("train_late_cmp", (), "Late training (steps 40-49)"),
]


def configure():
    """Point analysis.patterns at the Stage 5 wave-2 runs, keeping Stage 2's C0 as the reference."""
    sel = json.load(open(REPO / "results/babel/stage5/screen_summary.json"))
    chosen = [re.sub(r"^s5_|_s\d+$", "", s) for s in (sel.get("selection_wave2") or [])]
    arms = [a for a in ARMS5 if not chosen or a in chosen]
    if chosen and sorted(arms) != sorted(chosen):
        print(f"NOTE: frozen selection is {chosen}; tabulating {arms}")
    P.PREFIX = "s5_"
    P.ARM_PREFIX = {"01_C0": "s2_"}          # the reference comes from Stage 2, unchanged
    P.STEP = 50
    P.REF = "01_C0"
    P.METHODS = arms
    P.OTHERS = []
    P.ARMS = [P.REF] + arms
    P.LABEL = dict(LABEL5)
    P.OUT_JSON = REPO / "results/babel/patterns/stage5_patterns.json"
    P.MD = REPO / "analysis/babel/PATTERNS_STAGE5.md"
    return arms


def _table(diffs, arms, title):
    """One family as a table: a row per metric, a column per arm, each cell diff [CI] with per-seed signs."""
    metrics = [m for m in diffs if any(a in diffs[m] for a in arms)]
    if not metrics:
        return []
    L = [f"### {title}", "", "| metric | C0 | " + " | ".join(f"{LABEL5.get(a, a)} — diff [95% CI] (per seed)" for a in arms) + " |",
         "|---" * (len(arms) + 2) + "|"]
    for m in metrics:
        ref = next((diffs[m][a]["ref_mean"] for a in arms if a in diffs[m]), None)
        cells = []
        for a in arms:
            d = diffs[m].get(a)
            if not d:
                cells.append("—")
                continue
            seeds = ",".join(f"{v:+.2f}" for v in (d.get("per_seed") or {}).values())
            star = "**" if d["ci95"][0] > 0 or d["ci95"][1] < 0 else ""
            cells.append(f"{star}{d['diff']:+.3f}{star} [{d['ci95'][0]:+.3f}, {d['ci95'][1]:+.3f}] ({seeds})")
        L.append(f"| `{m}` | {'—' if ref is None else f'{ref:.3f}'} | " + " | ".join(cells) + " |")
    return L + [""]


def _dig(res, block, path):
    d = res.get(block)
    for k in path:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d if isinstance(d, dict) else None


def render(res, arms):
    meta = res["meta"]
    L = ["# Stage 5 behaviour patterns — what the winning arms reinforce (auto-generated: "
         "`python -m analysis.patterns_stage5`)", "",
         "PREREG_v2 §4 secondary analysis: the pattern families of `PATTERNS_STAGE2.md`, same feature extraction and "
         "same game-paired bootstrap, re-run on the wave-2 winners against C0. The C0 reference is Stage 2's seed-1–3 "
         f"runs, reused rather than re-run. {meta['n_boot']} bootstrap replicates; seeds {list(P.SEEDS)} pooled per game; "
         "**bold** marks an interval clear of zero. Per-seed point estimates are in parentheses. "
         "Data: `results/babel/patterns/stage5_patterns.json`.", ""]
    # Say so when the input is not all there. This file reads as final - its own table is headed
    # "success at step 50" - and on 2026-12-03 it was generated while four of the nine runs were still
    # training, with steps 19-50 simply absent. Nothing in the text said so, which is how a provisional
    # number gets quoted as a result. The banner is emitted by the generator, not remembered by a person.
    tr = (meta.get("coverage") or {}).get("train") or {}
    # Count the steps, do not take the largest step number: steps are 0-indexed, so a finished run tops out
    # at 49 and a max-based test calls every run unfinished. Caught by reading the banner it produced.
    seen_steps = {r: (len(v.get("steps") or []) if isinstance(v, dict) else 0) for r, v in tr.items()}
    short = [f"`{r}` {n}/{TOTAL}" for r, n in sorted(seen_steps.items()) if n < TOTAL]
    if short:
        L[2:2] = [f"> **PROVISIONAL \u2014 {len(short)} of {len(seen_steps)} runs had not finished when this was "
                  f"generated: {', '.join(short)}. Every number below is computed on the steps that existed at "
                  f"the time, including the table headed \u201cat step {TOTAL}\u201d. Re-run once the "
                  f"last run reaches step {TOTAL}.**", ""]
    if meta.get("quick"):
        L += ["> Generated in QUICK mode (a few training steps only) — not for reporting.", ""]
    s = res.get("success", {}).get("seen", {})
    if s:
        L += ["## Success on valid_seen at step 50", "", "| arm | success |", "|---|---|"]
        for a in [P.REF] + arms:
            v = s.get(a, {})
            L.append(f"| {LABEL5.get(a, a)} | {v.get('mean', float('nan')):.3f} |")
        L.append("")
    L += ["## Pattern families", ""]
    for block, path, title in FAMILIES:
        d = _dig(res, block, path)
        if d:
            L += _table(d, arms, title)
    miss = res["meta"].get("missing", {})
    absent = miss.get("train_runs_absent") or []
    if absent:
        L += ["## Coverage", "", f"Training dumps absent for: {', '.join(f'`{x}`' for x in absent)}. "
              "Those runs contribute to the eval families but not to the training ones.", ""]
    return "\n".join(L) + "\n"


def main():
    arms = configure()
    res, *_ = P.compute()
    P.OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(P.OUT_JSON, "w") as fh:
        json.dump(P._jsonable(res), fh, indent=1)
    print(f"wrote {P.OUT_JSON}")
    res = json.load(open(P.OUT_JSON))
    P.MD.write_text(render(res, arms))
    print(f"wrote {P.MD}")


if __name__ == "__main__":
    main()
