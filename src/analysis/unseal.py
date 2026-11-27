"""PREREG_v1 §5: seal manifest and one-shot unsealing of the primary endpoint.

  python -m analysis.unseal manifest   # hash every sealed eval file; write results/babel/stage2/sealed_manifest.json
                                       # (reads only *.meta.json and file bytes for sha256; never parses success)
  FLUXPO_UNSEAL=1 python -m analysis.unseal unseal
                                       # verifies hashes == committed manifest, then computes §4 statistics for
                                       # all primary arms at once -> results/babel/stage2/primary_endpoint.json
Sealed files: fluxpo_work/eval/sealed_s2_<arm>_s<seed>[_step50].jsonl (autopilot writes the _step50 form)
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import re
import sys

W = f"/data/user_data/{os.environ.get('USER')}/fluxpo_work"
MAN = "results/babel/stage2/sealed_manifest.json"
PRIMARY = [("04_E3C1", "01_C0"), ("04_E3C1", "05_E3shufC1")]          # H1a, H1b; H2 added from selection


def _files():
    out = {}
    for p in sorted(glob.glob(f"{W}/eval/sealed_s2_*.jsonl")):
        m = re.match(r"sealed_s2_(.+)_s(\d+)(?:_step50)?\.jsonl$", os.path.basename(p))
        if m:
            out.setdefault(m.group(1), {})[int(m.group(2))] = p
    return out


def manifest():
    files = _files()
    man = {}
    for arm, by_seed in files.items():
        for s, p in by_seed.items():
            if not os.path.exists(p + ".meta.json"):
                print(f"skip (eval still writing, no meta yet): {os.path.basename(p)}")
                continue
            meta = json.load(open(p + ".meta.json"))
            h = hashlib.sha256(open(p, "rb").read()).hexdigest()
            assert meta.get("sealed") and meta.get("sha256") == h, f"hash mismatch or unsealed meta: {p}"
            man[f"{arm}_s{s}"] = dict(path=os.path.relpath(p, W), sha256=h, model=meta["model"], n_games=meta["n_games"])
    os.makedirs(os.path.dirname(MAN), exist_ok=True)
    json.dump(man, open(MAN, "w"), indent=1, sort_keys=True)
    print(f"wrote {MAN} with {len(man)} sealed files (commit it before unsealing)")


def unseal():
    assert os.environ.get("FLUXPO_UNSEAL") == "1", "set FLUXPO_UNSEAL=1 (PREREG §5)"
    from analysis.endpoint import compare
    man = json.load(open(MAN))
    for k, v in man.items():
        h = hashlib.sha256(open(os.path.join(W, v["path"]), "rb").read()).hexdigest()
        assert h == v["sha256"], f"sealed file changed after manifest: {k}"
    sel = json.load(open("results/babel/stage1/summary.json"))["selection"]
    base = sorted(sel["baselines"].values())
    arms = {}
    for k in man:
        arm, s = k.rsplit("_s", 1)
        arms.setdefault(arm, {})[int(s)] = os.path.join(W, man[k]["path"])
    # seeds: those every PRIMARY arm has (PREREG §5.1 requires all of them); a secondary arm (D13/D14) enters only
    # if it has the same seeds, otherwise it is reported on the seeds it has, outside the primary family.
    prim = {a for p in PRIMARY for a in p} | set(base)
    seeds = sorted(set.intersection(*(set(arms[a]) for a in prim if a in arms)))
    partial = {a: sorted(v) for a, v in arms.items() if not set(seeds) <= set(v)}
    paths = {a: [v[s] for s in seeds] for a, v in arms.items() if set(seeds) <= set(v)}
    pairs = list(PRIMARY)
    best_base = None
    if base:
        from analysis.endpoint import pooled
        import numpy as np
        best_base = max(base, key=lambda b: np.mean(list(pooled(paths[b]).values())) if b in paths else -1)
        pairs.append(("04_E3C1", best_base))       # H2/H3: vs best of {C5, C6, GiGPO}
    res = compare({a: paths[a] for a in {x for p in pairs for x in p}}, pairs)
    secondary = {}
    for a in paths:
        if a not in ("01_C0",):
            from analysis.endpoint import paired_diff, pooled
            r = paired_diff(pooled(paths[a]), pooled(paths["01_C0"]))
            r.pop("boot")
            secondary[f"{a} - 01_C0"] = r
    for a, ss in partial.items():
        common = [x for x in ss if x in arms.get("01_C0", {})]
        if common:
            from analysis.endpoint import paired_diff, pooled
            r = paired_diff(pooled([arms[a][x] for x in common]), pooled([arms["01_C0"][x] for x in common]))
            r.pop("boot")
            secondary[f"{a} - 01_C0 (seeds {common})"] = r
    out = dict(seeds=seeds, primary=res, best_baseline=best_base, all_vs_C0_unadjusted=secondary,
               partial_seed_arms=partial, manifest=MAN)
    json.dump(out, open("results/babel/stage2/primary_endpoint.json", "w"), indent=1)
    print(json.dumps({k: {x: v[x] for x in ("diff", "ci95", "holm_lower", "beneficial")} for k, v in res.items()}, indent=1))


if __name__ == "__main__":
    {"manifest": manifest, "unseal": unseal}[sys.argv[1]]()
