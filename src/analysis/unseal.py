"""PREREG_v1 §5: seal manifest and one-shot unsealing of the primary endpoint.

  python -m analysis.unseal manifest   # hash every sealed eval file; write results/babel/stage2/sealed_manifest.json
                                       # (reads only *.meta.json and file bytes for sha256; never parses success)
  python -m analysis.unseal manifest_v2  # D20: hash the sealed files NOT in the v1 manifest (secondary arms) -> sealed_manifest_v2.json
  FLUXPO_UNSEAL=1 python -m analysis.unseal secondary
                                       # verifies v1+v2 hashes, then secondary comparisons -> secondary_endpoint.json
  FLUXPO_UNSEAL=1 python -m analysis.unseal unseal
                                       # verifies hashes == committed manifest, then computes §4 statistics for
                                       # all primary arms at once -> results/babel/stage2/primary_endpoint.json
  python -m analysis.unseal verify   # re-check every sealed file against the committed manifests (sha256
                                     # only, no success parsed, needs no flag). A published endpoint is only
                                     # as good as this passing.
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


MAN2 = "results/babel/stage2/sealed_manifest_v2.json"


def manifest_v2():
    v1 = json.load(open(MAN))
    files = _files()
    man = {}
    for arm, by_seed in files.items():
        for s, p in by_seed.items():
            k = f"{arm}_s{s}"
            if k in v1:
                continue
            if not os.path.exists(p + ".meta.json"):
                print(f"skip (eval still writing, no meta yet): {os.path.basename(p)}")
                continue
            meta = json.load(open(p + ".meta.json"))
            h = hashlib.sha256(open(p, "rb").read()).hexdigest()
            assert meta.get("sealed") and meta.get("sha256") == h, f"hash mismatch or unsealed meta: {p}"
            man[k] = dict(path=os.path.relpath(p, W), sha256=h, model=meta["model"], n_games=meta["n_games"])
    json.dump(man, open(MAN2, "w"), indent=1, sort_keys=True)
    print(f"wrote {MAN2} with {len(man)} sealed files not in v1 (commit it before `secondary`)")


def secondary():
    """D20: secondary arms (outside the Holm family), on whatever seeds each arm has, after the v2 manifest is committed.
    Includes the PREREG §4 'signal content effective' second condition: E3·C1 vs E1~shuffle·C1 on the seeds E1~shuffle has."""
    assert os.environ.get("FLUXPO_UNSEAL") == "1", "set FLUXPO_UNSEAL=1 (PREREG §5)"
    from analysis.endpoint import paired_diff, per_game, pooled
    man = {**json.load(open(MAN)), **json.load(open(MAN2))}
    for k, v in man.items():
        h = hashlib.sha256(open(os.path.join(W, v["path"]), "rb").read()).hexdigest()
        assert h == v["sha256"], f"sealed file changed after manifest: {k}"
    arms = {}
    for k, v in man.items():
        arm, s = k.rsplit("_s", 1)
        arms.setdefault(arm, {})[int(s)] = os.path.join(W, v["path"])

    def cmp(a, b):
        seeds = sorted(set(arms.get(a, {})) & set(arms.get(b, {})))
        if not seeds:
            return None
        r = paired_diff(pooled([arms[a][s] for s in seeds]), pooled([arms[b][s] for s in seeds]))
        r.pop("boot")
        r["seeds"] = seeds
        r["seed_level"] = []
        for s in seeds:
            x = paired_diff(per_game(arms[a][s]), per_game(arms[b][s]), 2000)
            x.pop("boot")
            r["seed_level"].append(dict(seed=s, diff=x["diff"], ci95=x["ci95"]))
        return r
    import numpy as np
    out = dict(manifests=[MAN, MAN2], arms={a: sorted(v) for a, v in arms.items()}, comparisons={})
    pairs = [("04_E3C1", "03_E1shufC1"), ("02_E1C1", "03_E1shufC1"), ("02_E1C1", "01_C0"), ("03_E1shufC1", "01_C0"),
             ("13_GiGPOw1", "01_C0"), ("14_GiGPOw05", "01_C0"), ("13_GiGPOw1", "04_E3C1"), ("14_GiGPOw05", "04_E3C1"),
             ("04_E3C1", "02_E1C1"), ("07_E3C8", "01_C0"), ("08_E2C1", "01_C0"), ("10_E3C5c025", "01_C0"), ("12_E3C6l01", "01_C0")]
    for a, b in pairs:
        r = cmp(a, b)
        if r:
            out["comparisons"][f"{a} - {b}"] = r
    sc = out["comparisons"].get("04_E3C1 - 03_E1shufC1")
    if sc:
        a_ = [arms["04_E3C1"][s] for s in sc["seeds"]]
        b_ = [arms["03_E1shufC1"][s] for s in sc["seeds"]]
        bs = paired_diff(pooled(a_), pooled(b_))["boot"]
        h1b = json.load(open("results/babel/stage2/primary_endpoint.json"))["primary"]["04_E3C1 - 05_E3shufC1"]
        # same adjusted level H1b received in the primary Holm step-down (two-sided (1 - holm_alpha) interval)
        sc["holm_matched_lower"] = float(np.quantile(bs, h1b["holm_alpha"] / 2))
        sc["holm_alpha_used"] = h1b["holm_alpha"]
        out["signal_content_effective"] = dict(
            h1b_holm_lower=h1b["holm_lower"], vs_E1shuffle_lower_unadjusted=sc["ci95"][0],
            vs_E1shuffle_lower_holm_matched=sc["holm_matched_lower"], e1shuffle_seeds=sc["seeds"],
            met=bool(h1b["holm_lower"] > 0 and sc["holm_matched_lower"] > 0),
            note="deviation (D20): E1~shuffle has seeds %s, not 1-3" % sc["seeds"])
    json.dump(out, open("results/babel/stage2/secondary_endpoint.json", "w"), indent=1)
    for k, v in out["comparisons"].items():
        print(f"{k:32s} seeds {v['seeds']}  {v['mean_a']:.3f} vs {v['mean_b']:.3f}  {v['diff']:+.3f} [{v['ci95'][0]:+.3f}, {v['ci95'][1]:+.3f}]  "
              + " ".join(f"s{x['seed']}:{x['diff']:+.3f}" for x in v["seed_level"]))
    if "signal_content_effective" in out:
        print(json.dumps(out["signal_content_effective"], indent=1))


def verify():
    """Re-check every sealed file against its committed manifest. Reads file bytes for sha256 only — no
    success field is parsed — so this needs no FLUXPO_UNSEAL and is safe to run at any time, including
    before a pre-registration. A published primary endpoint is only as good as this check passing."""
    tot = ok = bad = miss = 0
    for man in (MAN, MAN2):
        if not os.path.exists(man):
            print(f"{os.path.basename(man)}: absent")
            continue
        n_ok = n_bad = n_miss = 0
        for k, v in json.load(open(man)).items():
            if not isinstance(v, dict) or "sha256" not in v or "path" not in v:
                continue
            tot += 1
            p = os.path.join(W, v["path"])
            if not os.path.exists(p):
                n_miss += 1; miss += 1
                print(f"   MISSING {k}: {v['path']}")
                continue
            h = hashlib.sha256(open(p, "rb").read()).hexdigest()
            if h == v["sha256"]:
                n_ok += 1; ok += 1
            else:
                n_bad += 1; bad += 1
                print(f"   MISMATCH {k}: manifest {v['sha256'][:12]} vs file {h[:12]}")
        print(f"{os.path.basename(man)}: {n_ok} verified, {n_bad} mismatched, {n_miss} missing")
    print(f"total {tot}: {ok} byte-identical to the committed manifest, {bad} changed, {miss} missing")
    if bad or miss:
        sys.exit("sealed evidence does not match the committed manifests")


if __name__ == "__main__":
    {"manifest": manifest, "unseal": unseal, "manifest_v2": manifest_v2, "secondary": secondary,
     "verify": verify}[(sys.argv[1:] or ["verify"])[0]]()
