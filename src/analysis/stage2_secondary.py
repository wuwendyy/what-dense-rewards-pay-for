"""Stage 2 secondary analyses (PREREG_v1 §4), run after unsealing:
  * per task type success (sealed valid_unseen and valid_seen), seeds pooled per game;
  * train-probe retention / acquisition vs the untrained base (Q4): per game, solved = any of its attempts succeeded;
    retention = P(solved at step 50 | solved at step 0), acquisition = P(solved at step 50 | unsolved at step 0),
    averaged over seeds; game-bootstrap 95% CI on the arm − C0 difference.

python -m analysis.stage2_secondary
"""
from __future__ import annotations

import json
import os
from collections import defaultdict

import numpy as np

W = f"/data/user_data/{os.environ.get('USER', 'wendywu2')}/fluxpo_work"
EV = f"{W}/eval"
ARMS = {"01_C0": "C0", "04_E3C1": "E3·C1", "05_E3shufC1": "E3~shuffle·C1", "06_E3C2": "E3·C2",
        "09_E3C5c05": "E3·C5(.5)", "11_E3C6l025": "E3·C6(.25)"}
SEEDS = (1, 2, 3)
OUT, MD = "results/babel/stage2/secondary.json", "analysis/babel/STAGE2_SECONDARY.md"


def load(path):
    g, task = defaultdict(list), {}
    for line in open(path):
        r = json.loads(line)
        g[r["game"]].append(float(r["success"]))
        task[r["game"]] = r["game"].split("-")[0]   # ALFWorld task type, e.g. pick_clean_then_place_in_recep
    return g, task


def per_task(split):
    out = {}
    for arm in ARMS:
        acc, tasks = defaultdict(list), {}
        for s in SEEDS:
            p = f"{EV}/{split}_s2_{arm}_s{s}_step50.jsonl"
            if not os.path.exists(p):
                break
            g, t = load(p)
            tasks.update(t)
            for k, v in g.items():
                acc[k].append(np.mean(v))
        else:
            by = defaultdict(list)
            for k, v in acc.items():
                by[tasks[k]].append(np.mean(v))
            out[arm] = {t: dict(n=len(v), success=float(np.mean(v))) for t, v in sorted(by.items())}
    return out


def solved(path):
    g, _ = load(path)
    return {k: float(max(v) > 0) for k, v in g.items()}


def retention_acquisition(n_boot=10000):
    base = solved(f"{EV}/probe_q15_base_step0.jsonl")
    games = sorted(base)
    S = {g for g in games if base[g] == 1}
    U = [g for g in games if base[g] == 0]
    S = sorted(S)
    res = {}
    mats = {}
    for arm in ARMS:
        per = [solved(f"{EV}/probe_s2_{arm}_s{s}_step50.jsonl") for s in SEEDS
               if os.path.exists(f"{EV}/probe_s2_{arm}_s{s}_step50.jsonl")]
        if len(per) < len(SEEDS):
            continue
        m = {g: float(np.mean([p[g] for p in per])) for g in games}
        mats[arm] = m
        res[arm] = dict(retention=float(np.mean([m[g] for g in S])), acquisition=float(np.mean([m[g] for g in U])),
                        n_base_solved=len(S), n_base_unsolved=len(U))
    rng = np.random.default_rng(0)
    for arm in mats:
        if arm == "01_C0":
            continue
        for key, G in (("retention", S), ("acquisition", U)):
            x = np.array([mats[arm][g] - mats["01_C0"][g] for g in G])
            bs = x[rng.integers(0, len(x), size=(n_boot, len(x)))].mean(1)
            res[arm][f"{key}_minus_C0"] = float(x.mean())
            res[arm][f"{key}_minus_C0_ci95"] = [float(np.quantile(bs, .025)), float(np.quantile(bs, .975))]
    return res


def main():
    out = dict(per_task_sealed=per_task("sealed"), per_task_seen=per_task("seen"), retention_acquisition=retention_acquisition())
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=1)
    L = ["# Stage 2 secondary analyses (auto-generated: `python -m analysis.stage2_secondary`)", "",
         "Seeds 1–3 pooled per game. Run after the primary endpoint was unsealed (commit f8fde10). Data: `" + OUT + "`.", ""]
    for split, title in (("per_task_sealed", "valid_unseen (sealed) by task type"), ("per_task_seen", "valid_seen by task type")):
        d = out[split]
        tasks = sorted({t for a in d.values() for t in a})
        L += [f"## {title}", "", "| task (n games) | " + " | ".join(ARMS[a] for a in d) + " |", "|---|" + "---|" * len(d)]
        for t in tasks:
            n = next(iter(d.values()))[t]["n"]
            L.append(f"| {t} ({n}) | " + " | ".join(f"{d[a][t]['success']:.3f}" for a in d) + " |")
        L.append("")
    ra = out["retention_acquisition"]
    L += ["## Train-probe retention / acquisition vs the untrained base (Q4)", "",
          f"Base solved {next(iter(ra.values()))['n_base_solved']} of 128 probe games (any of 2 attempts). Solved at step 50 = any of 2 attempts; averaged over 3 seeds. "
          "This split carries regression to the mean (2 attempts per game), equally for every arm, so compare arms against C0, not against 1.0.", "",
          "| arm | retention | Δ vs C0 [95% CI] | acquisition | Δ vs C0 [95% CI] |", "|---|---|---|---|---|"]
    for a, r in ra.items():
        f = lambda k: "—" if k not in r else f"{r[k]:+.3f} [{r[k + '_ci95'][0]:+.3f}, {r[k + '_ci95'][1]:+.3f}]"
        L.append(f"| {ARMS[a]} | {r['retention']:.3f} | {f('retention_minus_C0')} | {r['acquisition']:.3f} | {f('acquisition_minus_C0')} |")
    open(MD, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
