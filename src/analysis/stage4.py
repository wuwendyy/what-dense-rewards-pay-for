"""Stage 4 (WebShop, exploratory; DECISIONS D10): per-game dev comparison of the six arms.

Dev = WebShop sessions 500-627, one attempt per goal, evaluated every 10 steps (fx/val/val_stepNNN.jsonl).
Per goal we average the step-30 and step-40 evaluations (two looks halve the single-attempt noise), then pool
seeds by averaging per goal over the seeds present.  Game-paired bootstrap (10k) of the difference.
Outcomes: success (score == 1) and task score in [0, 1].

python -m analysis.stage4
"""
from __future__ import annotations

import glob
import json
import os

import numpy as np

from analysis.endpoint import paired_diff

W = f"/data/user_data/{os.environ.get('USER', 'wendywu2')}/fluxpo_work"
ARMS = ["C0", "C0graded", "W3C1", "W3chronoC1", "W3shufC1", "GiGPOw1"]
PAIRS = [("W3C1", "C0"), ("W3C1", "W3chronoC1"), ("W3C1", "W3shufC1"), ("W3chronoC1", "C0"), ("W3shufC1", "C0"),
         ("GiGPOw1", "C0"), ("W3C1", "GiGPOw1"), ("C0graded", "C0")]
STEPS = (30, 40)
OUT, MD = "results/babel/stage4/summary.json", "analysis/babel/STAGE4_TABLES.md"


def per_goal(run, key, steps=STEPS):
    acc = {}
    for s in steps:
        p = f"{W}/runs/{run}/fx/val/val_step{s:03d}.jsonl"
        if not os.path.exists(p):
            return None
        for line in open(p):
            r = json.loads(line)
            v = float(r["won"]) if key == "success" else float(r["score"])
            acc.setdefault(r["game"], []).append(v)
    return {g: float(np.mean(v)) for g, v in acc.items()}


def curve(run):
    out = {}
    for p in sorted(glob.glob(f"{W}/runs/{run}/fx/val/val_step*.jsonl")):
        rows = [json.loads(x) for x in open(p)]
        s = rows[0]["step"]
        out[s] = dict(success=float(np.mean([r["won"] for r in rows])), score=float(np.mean([r["score"] for r in rows])),
                      invalid_per_turn=float(np.mean([r["invalid"] / max(r["T"], 1) for r in rows])),
                      turns=float(np.mean([r["T"] for r in rows])))
    return out


def pooled(arm, key):
    per = [d for d in (per_goal(os.path.basename(r), key) for r in sorted(glob.glob(f"{W}/runs/s4_{arm}_s*"))) if d]
    if not per:
        return None, 0
    games = sorted(set.intersection(*(set(d) for d in per)))
    return {g: float(np.mean([d[g] for d in per])) for g in games}, len(per)


def main():
    res = dict(curves={}, pairs={}, n_seeds={})
    for a in ARMS:
        for r in sorted(glob.glob(f"{W}/runs/s4_{a}_s*")):
            c = curve(os.path.basename(r))
            if c:
                res["curves"][os.path.basename(r)] = c
    for key in ("success", "score"):
        pg = {}
        for a in ARMS:
            pg[a], res["n_seeds"][a] = pooled(a, key)
        for x, y in PAIRS:
            if pg[x] and pg[y]:
                d = paired_diff(pg[x], pg[y])
                d.pop("boot")
                res["pairs"][f"{key}:{x}-{y}"] = d
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1)
    L = ["# Stage 4 tables — WebShop 1.5B, exploratory (auto-generated: `python -m analysis.stage4`)", "",
         f"Seeds per arm: {res['n_seeds']}. Dev = 128 goals (sessions 500–627), one attempt each; per goal the step-30 and step-40 "
         "evaluations are averaged, seeds averaged per goal. Game-paired bootstrap 10k. Interval covers goal sampling only "
         "when there is a single seed.", "", "## Dev curves (success / score)", "",
         "| run | " + " | ".join(f"step {s}" for s in (10, 20, 30, 40)) + " |", "|---|---|---|---|---|"]
    for run, c in res["curves"].items():
        L.append(f"| {run} | " + " | ".join(f"{c[s]['success']:.3f} / {c[s]['score']:.3f}" if s in c else "—" for s in (10, 20, 30, 40)) + " |")
    L += ["", "## Paired comparisons (steps 30+40 averaged)", "", "| outcome | comparison | A | B | A − B | 95% CI |", "|---|---|---|---|---|---|"]
    for k, d in res["pairs"].items():
        key, cmp_ = k.split(":")
        L.append(f"| {key} | {cmp_} | {d['mean_a']:.3f} | {d['mean_b']:.3f} | {d['diff']:+.3f} | [{d['ci95'][0]:+.3f}, {d['ci95'][1]:+.3f}] |")
    open(MD, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
