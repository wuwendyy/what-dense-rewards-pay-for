"""Unsealed end-of-run evaluation vs the untrained base model: valid_seen and the fixed train-probe.

Only reads `seen_*` / `probe_*` evaluator files; sealed valid_unseen files are never opened here.
Game-paired bootstrap (analysis.endpoint.paired_diff).  Retention / acquisition split games by whether the
base model solved them in any attempt; with 2-4 attempts per game this split is noisy, so both carry
regression to the mean and are descriptive only.

python -m analysis.eval_unsealed
"""
from __future__ import annotations

import glob
import json
import os
import re

import numpy as np

from analysis.endpoint import paired_diff, per_game

EVAL = f"/data/user_data/{os.environ.get('USER', 'wendywu2')}/fluxpo_work/eval"
BASE = "q15_base_step0"
OUT_J, OUT_M = "results/babel/eval/unsealed_summary.json", "analysis/babel/EVAL_UNSEALED.md"


def row(run_pg, base_pg):
    d = paired_diff(run_pg, base_pg)
    d.pop("boot")
    solved = [g for g in base_pg if g in run_pg and base_pg[g] > 0]
    unsolved = [g for g in base_pg if g in run_pg and base_pg[g] == 0]
    d.update(retention=float(np.mean([run_pg[g] > 0 for g in solved])) if solved else None,
             acquisition=float(np.mean([run_pg[g] > 0 for g in unsolved])) if unsolved else None,
             n_base_solved=len(solved), n_base_unsolved=len(unsolved))
    return d


def main():
    out = {}
    for split in ("seen", "probe"):
        base = per_game(f"{EVAL}/{split}_{BASE}.jsonl")
        out[split] = {}
        for p in sorted(glob.glob(f"{EVAL}/{split}_s[0-9]_*_step30.jsonl")):
            run = re.sub(rf"^{split}_|_step30\.jsonl$", "", os.path.basename(p))
            if os.path.getsize(p):
                out[split][run] = row(per_game(p), base)
        c0 = f"{EVAL}/{split}_s1_01_C0_step30.jsonl"
        if os.path.exists(c0) and os.path.getsize(c0):
            c0pg = per_game(c0)
            out[split + "_vs_C0"] = {}
            for p in sorted(glob.glob(f"{EVAL}/{split}_s[0-9]_*_step30.jsonl")):
                run = re.sub(rf"^{split}_|_step30\.jsonl$", "", os.path.basename(p))
                if run != "s1_01_C0" and os.path.getsize(p):
                    d = paired_diff(per_game(p), c0pg)
                    d.pop("boot")
                    out[split + "_vs_C0"][run] = d
    os.makedirs(os.path.dirname(OUT_J), exist_ok=True)
    json.dump(out, open(OUT_J, "w"), indent=1)
    L = ["# Unsealed end-of-run evaluation vs untrained 1.5B (auto-generated: `python -m analysis.eval_unsealed`)", "",
         "One training seed per arm, so the interval covers game sampling only and **not** seed variance. "
         "Game-paired bootstrap, 10k. T=0.4. valid_seen: 4 attempts per game; train-probe: 128 fixed train games, 2 attempts. "
         "Retention/acquisition: share of games the base did / did not solve that the trained model solves at least once (noisy split, descriptive). "
         f"Data: `{OUT_J}`.", ""]
    for split, title in (("seen", "valid_seen"), ("probe", "train-probe")):
        L += [f"## {title}", "", "| run | games | base | trained | diff | 95% CI | retention | acquisition |", "|---|---|---|---|---|---|---|---|"]
        for run, d in sorted(out[split].items(), key=lambda kv: -kv[1]["diff"]):
            L.append(f"| {run} | {d['n_games']} | {d['mean_b']:.3f} | {d['mean_a']:.3f} | {d['diff']:+.3f} | "
                     f"[{d['ci95'][0]:+.3f}, {d['ci95'][1]:+.3f}] | {d['retention']:.2f} | {d['acquisition']:.2f} |")
        L.append("")
    for split, title in (("seen", "valid_seen"), ("probe", "train-probe")):
        if split + "_vs_C0" not in out:
            continue
        L += [f"## {title}: trained arm vs C0 (seed 0, game-paired)", "", "| run | arm | C0 | diff | 95% CI |", "|---|---|---|---|---|"]
        for run, d in sorted(out[split + "_vs_C0"].items(), key=lambda kv: -kv[1]["diff"]):
            L.append(f"| {run} | {d['mean_a']:.3f} | {d['mean_b']:.3f} | {d['diff']:+.3f} | [{d['ci95'][0]:+.3f}, {d['ci95'][1]:+.3f}] |")
        L.append("")
    open(OUT_M, "w").write("\n".join(L))
    print("wrote", OUT_M)


if __name__ == "__main__":
    main()
