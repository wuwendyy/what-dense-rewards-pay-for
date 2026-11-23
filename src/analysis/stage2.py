"""Stage 2 unsealed analysis (PREREG_v1 §4 secondary endpoints): dev curves and valid_seen / train-probe at step 50.

Same statistics as the primary endpoint (analysis.endpoint.compare: seeds pooled per game, game-paired bootstrap,
seed-level differences, Holm over H1a/H1b/H2), applied to the unsealed splits.  Arms with fewer seeds than the
primary set are reported on the seeds they have.  Sealed valid_unseen is never read here (analysis.unseal does that).

python -m analysis.stage2
"""
from __future__ import annotations

import glob
import json
import os
import re

import numpy as np

from analysis.endpoint import compare, paired_diff, pooled
from analysis.stage1 import ARMS, parse_logs, val_success

W = f"/data/user_data/{os.environ.get('USER', 'wendywu2')}/fluxpo_work"
OUT, MD = "results/babel/stage2/unsealed_summary.json", "analysis/babel/STAGE2_TABLES.md"
PRIMARY_ARMS = ["01_C0", "04_E3C1", "05_E3shufC1", "06_E3C2", "09_E3C5c05", "11_E3C6l025"]
LATE = ["v:episode/success_rate", "fx:invalid_rate", "tr:vivo_neg_on_progress", "tr:vivo_pos_on_backward",
        "tr:fail_positive_credit_share", "fx:zero_advantage_rate", "fx:cycle_mass", "fx:proxy_true_gap",
        "v:actor/entropy_loss", "tr:noop_rate"]


def runs():
    out = {}
    for d in sorted(glob.glob(f"{W}/runs/s2_*_s[0-9]")):
        m = re.match(r"s2_(\d\d_\w+?)_s(\d)$", os.path.basename(d))
        if m:
            out.setdefault(m.group(1), {})[int(m.group(2))] = os.path.basename(d)
    return out


def evals(split, arm_runs):
    return {s: p for s, r in arm_runs.items()
            if os.path.exists(p := f"{W}/eval/{split}_{r}_step50.jsonl") and os.path.getsize(p)}


def late(run, k=10):
    p = f"results/babel/dynamics/runs/{run}.json"
    if not os.path.exists(p):
        return {}
    s = json.load(open(p))["series"]
    steps = sorted(s, key=int)[-k:]
    return {m: (float(np.mean(v)) if (v := [s[t][m] for t in steps if s[t].get(m) is not None]) else None) for m in LATE}


def main():
    R = runs()
    res = dict(arms={}, comparisons={})
    for arm, by_seed in R.items():
        a = dict(label=ARMS.get(arm, (arm,))[0], seeds={})
        for s, run in sorted(by_seed.items()):
            v = val_success(parse_logs(run)[1])
            a["seeds"][s] = dict(run=run, dev={int(k): x for k, x in v.items()}, final=os.path.isdir(f"{W}/runs/{run}/final_hf"),
                                 late=late(run))
        for split in ("seen", "probe"):
            e = evals(split, by_seed)
            if e:
                pg = pooled(list(e.values()))
                a[split] = dict(seeds=sorted(e), mean=float(np.mean(list(pg.values()))))
        res["arms"][arm] = a
    sel = json.load(open("results/babel/stage1/summary.json"))["selection"]
    base = sorted(sel["baselines"].values())
    for split in ("seen", "probe"):
        e = {arm: evals(split, by_seed) for arm, by_seed in R.items()}
        prim = [a for a in ["01_C0", "04_E3C1", "05_E3shufC1"] + base if e.get(a)]
        seeds = sorted(set.intersection(*(set(e[a]) for a in prim))) if prim else []
        if not seeds or "04_E3C1" not in prim or "01_C0" not in prim:
            continue
        arms = {a: [e[a][s] for s in seeds] for a in e if set(seeds) <= set(e[a])}
        best = max([b for b in base if b in arms], key=lambda b: np.mean(list(pooled(arms[b]).values())), default=None)
        pairs = [("04_E3C1", "01_C0"), ("04_E3C1", "05_E3shufC1")] + ([("04_E3C1", best)] if best else [])
        pairs = [p for p in pairs if p[0] in arms and p[1] in arms]
        c = compare({a: arms[a] for a in {x for p in pairs for x in p}}, pairs)
        extra = {}
        for a in arms:
            for ref in ("01_C0", "04_E3C1"):
                if a != ref and ref in arms:
                    d = paired_diff(pooled(arms[a]), pooled(arms[ref]))
                    d.pop("boot")
                    extra[f"{a} - {ref}"] = d
        if "02_E1C1" in arms and "03_E1shufC1" in arms:
            d = paired_diff(pooled(arms["02_E1C1"]), pooled(arms["03_E1shufC1"]))
            d.pop("boot")
            extra["02_E1C1 - 03_E1shufC1"] = d
        res["comparisons"][split] = dict(seeds=seeds, best_baseline=best, primary_family=c, unadjusted=extra)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1, default=float)
    write_md(res)
    print("wrote", MD)


def f3(v, sign=False):
    return "—" if v is None else (f"{v:+.3f}" if sign else f"{v:.3f}")


def write_md(res):
    L = ["# Stage 2 tables — unsealed endpoints (auto-generated: `python -m analysis.stage2`)", "",
         "Seeds pooled per game; game-paired bootstrap 10k; seed-level differences listed; Holm over H1a/H1b/H2. "
         "valid_seen 140 games × 4 attempts; train-probe 128 × 2. Sealed valid_unseen is the primary endpoint and is in "
         "`results/babel/stage2/primary_endpoint.json` once unsealed.", "",
         "## Per arm", "", "| arm | seeds done | dev@50 per seed | dev@50 mean | valid_seen (pooled) | train-probe (pooled) | late train succ | late invalid | late neg-adv on progress | late zero-adv |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for arm, a in sorted(res["arms"].items()):
        d50 = [x["dev"].get(50) for x in a["seeds"].values()]
        done = [s for s, x in a["seeds"].items() if x["final"]]
        lt = lambda m: f3(np.mean(v)) if (v := [x["late"].get(m) for x in a["seeds"].values() if x["late"].get(m) is not None]) else "—"
        L.append(f"| {a['label']} | {done} | {', '.join(f3(x) for x in d50)} | {f3(np.mean([x for x in d50 if x is not None])) if any(x is not None for x in d50) else '—'} | "
                 f"{f3(a.get('seen', {}).get('mean'))} {a.get('seen', {}).get('seeds', '')} | {f3(a.get('probe', {}).get('mean'))} {a.get('probe', {}).get('seeds', '')} | "
                 f"{lt('v:episode/success_rate')} | {lt('fx:invalid_rate')} | {lt('tr:vivo_neg_on_progress')} | {lt('fx:zero_advantage_rate')} |")
    for split, c in res["comparisons"].items():
        L += ["", f"## {split}: pre-specified family (seeds {c['seeds']}, best baseline {c['best_baseline']})", "",
              "| comparison | diff | 95% CI | Holm lower | seed-level diffs | beneficial |", "|---|---|---|---|---|---|"]
        for k, d in c["primary_family"].items():
            L.append(f"| {k} | {d['diff']:+.3f} | [{d['ci95'][0]:+.3f}, {d['ci95'][1]:+.3f}] | {d['holm_lower']:+.3f} | "
                     f"{', '.join(f'{s['diff']:+.3f}' for s in d['seed_level'])} | {d['beneficial']} |")
        L += ["", "Unadjusted (all arms with the same seeds):", "", "| comparison | diff | 95% CI |", "|---|---|---|"]
        for k, d in sorted(c["unadjusted"].items()):
            L.append(f"| {k} | {d['diff']:+.3f} | [{d['ci95'][0]:+.3f}, {d['ci95'][1]:+.3f}] |")
    open(MD, "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
