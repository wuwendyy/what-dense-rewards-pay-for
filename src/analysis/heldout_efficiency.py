"""POST HOC secondary analysis: episode length, token cost and plan efficiency on the held-out (valid_unseen) split.

Not pre-registered and not an endpoint. It reads the step-50 evaluation files that were already opened for the
pre-registered endpoints (Stage 2 and Stage 5 wave 2), so it changes nothing about them, and every output is labelled
`"post_hoc": true`.

Inputs: the per-trajectory jsonl files listed in results/babel/stage2/sealed_manifest.json, sealed_manifest_v2.json and
results/babel/stage5/sealed_manifest.json. Each file's sha256 is checked against its manifest before it is read; a
mismatch stops the run. Each line is one trajectory from src/stage0/collect_rollouts.py with `game`, `actions[T]`,
`action_tokens[T]`, `hstar[T+1]` and `success`.

Per arm (seeds 1-3; pooled by averaging per task over seeds' attempts, as analysis.endpoint pools per-game success):
  T over all and over successful episodes; response tokens per turn and per episode; for successful episodes with a
  known hstar[0], excess steps T - hstar[0] and T / hstar[0] (skipped episodes are counted); paired differences in
  per-task mean excess steps against GRPO and against the revisit penalty, on tasks both arms solve at least once
  (10k bootstrap over tasks, analysis.endpoint.paired_diff), with seed-level values.

    # on the account that owns the evaluation files (paths in the manifests are relative to its fluxpo_work):
    PYTHONPATH=src python -m analysis.heldout_efficiency --work /data/user_data/wendywu2/fluxpo_work
    # writes results/babel/stage5/heldout_efficiency.json and analysis/babel/HELDOUT_EFFICIENCY.md
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from collections import defaultdict

import numpy as np

from analysis.endpoint import paired_diff

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ARMS = [  # (label, manifest key stem, source); seeds 1-3
    ("GRPO (C0)", "01_C0", "s2"),
    ("task-stage progress, our coupling (E3·C1)", "04_E3C1", "s2"),
    ("Tev-style (E3·C6 λ=.25)", "11_E3C6l025", "s2"),
    ("revisit penalty (N7)", "s5_N7_C0L", "s5"),
    ("progress + revisit penalty (C1L)", "s5_N4_C1L", "s5"),
    ("MVPO-style", "s5_B3_MVPO", "s5"),
    ("GiGPO ω=1", "13_GiGPOw1", "s2"),
    ("GiGPO ω=.5", "14_GiGPOw05", "s2"),
]
REF_GRPO, REF_PENALTY = "01_C0", "s5_N7_C0L"


def manifest_files(work):
    """{(stem, seed): (abs path, sha256)} from the three manifests."""
    out = {}
    for f in ("results/babel/stage2/sealed_manifest.json", "results/babel/stage2/sealed_manifest_v2.json"):
        for key, e in json.load(open(os.path.join(ROOT, f))).items():
            stem, seed = key.rsplit("_s", 1)
            out[(stem, int(seed))] = (os.path.join(work, e["path"]), e["sha256"])
    m5 = json.load(open(os.path.join(ROOT, "results/babel/stage5/sealed_manifest.json")))
    for key, e in m5["runs"].items():
        stem, seed = key.rsplit("_s", 1)
        out[(stem, int(seed))] = (os.path.join(work, "eval", e["file"]), e["sha256"])
    return out


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def load(path, expect_sha):
    if expect_sha is not None:
        got = sha256(path)
        if got != expect_sha:
            raise SystemExit(f"sha256 mismatch for {path}: manifest {expect_sha}, file {got}")
    trajs = []
    for line in open(path):
        r = json.loads(line)
        if "actions" in r:
            trajs.append(r)
    return trajs


def h0(r):
    h = (r.get("hstar") or [None])[0]
    return h if isinstance(h, (int, float)) and not (isinstance(h, float) and math.isnan(h)) and h >= 0 else None


def episode_stats(r):
    T = len(r["actions"])
    tok = [t for t in r.get("action_tokens") or [] if isinstance(t, (int, float))]
    s = dict(T=T, success=bool(r["success"]), tok_turn=(sum(tok) / len(tok)) if tok else None, tok_ep=sum(tok) if tok else None,
             excess=None, ratio=None, h0=h0(r))
    if s["success"] and s["h0"] is not None:
        s["excess"] = T - s["h0"]
        s["ratio"] = T / s["h0"] if s["h0"] > 0 else None
    return s


def summarize(eps):
    """eps: list of (game, stats). Episode-level means and counts."""
    m = lambda xs: float(np.mean(xs)) if xs else None
    succ = [s for _, s in eps if s["success"]]
    return dict(n_episodes=len(eps), n_tasks=len({g for g, _ in eps}), n_success=len(succ),
                success=m([float(s["success"]) for _, s in eps]),
                T_all=m([s["T"] for _, s in eps]), T_success=m([s["T"] for s in succ]),
                tokens_per_turn=m([s["tok_turn"] for _, s in eps if s["tok_turn"] is not None]),
                tokens_per_episode=m([s["tok_ep"] for _, s in eps if s["tok_ep"] is not None]),
                tokens_per_success_episode=m([s["tok_ep"] for s in succ if s["tok_ep"] is not None]),
                excess_steps_success=m([s["excess"] for s in succ if s["excess"] is not None]),
                T_over_hstar_success=m([s["ratio"] for s in succ if s["ratio"] is not None]),
                n_success_skipped_no_hstar=sum(1 for s in succ if s["h0"] is None))


def per_task(eps, key, success_only):
    d = defaultdict(list)
    for g, s in eps:
        if success_only and not s["success"]:
            continue
        if s.get(key) is not None:
            d[g].append(s[key])
    return {g: float(np.mean(v)) for g, v in d.items() if v}


def pooled(eps_by_seed):
    """Average per task over all attempts of all seeds, then over tasks (the analysis.endpoint pooling)."""
    allep = [x for eps in eps_by_seed.values() for x in eps]
    out = {}
    for key, so in (("T", False), ("tok_ep", False), ("tok_turn", False)):
        pt = per_task(allep, key, so); out[f"{key}_all_task_mean"] = float(np.mean(list(pt.values()))) if pt else None
    for key in ("T", "excess", "ratio", "tok_ep"):
        pt = per_task(allep, key, True); out[f"{key}_success_task_mean"] = float(np.mean(list(pt.values()))) if pt else None
    out["n_tasks_with_success"] = len(per_task(allep, "T", True))
    return out


def paired(a_by_seed, b_by_seed):
    """Per-task mean excess steps over successful attempts, on tasks both arms solve at least once."""
    pa = per_task([x for e in a_by_seed.values() for x in e], "excess", True)
    pb = per_task([x for e in b_by_seed.values() for x in e], "excess", True)
    r = paired_diff(pa, pb)
    r.pop("boot")
    seeds = {}
    for s in sorted(set(a_by_seed) & set(b_by_seed)):
        xa, xb = per_task(a_by_seed[s], "excess", True), per_task(b_by_seed[s], "excess", True)
        shared = sorted(set(xa) & set(xb))
        seeds[s] = dict(n_shared_tasks=len(shared), diff=float(np.mean([xa[g] - xb[g] for g in shared])) if shared else None)
    return dict(n_shared_tasks=r["n_games"], mean_a=r["mean_a"], mean_b=r["mean_b"], diff=r["diff"], ci95=r["ci95"],
                p_le0=r["p_le0"], seed_level=seeds)


def run(arm_files, out_json, out_md=None, source_note=""):
    data, inputs = {}, []
    for label, stem, files in arm_files:
        by_seed = {}
        for seed, path, sha in files:
            trajs = load(path, sha)
            inputs.append(dict(arm=stem, seed=seed, file=os.path.basename(path), sha256_checked=sha is not None, n_lines=len(trajs)))
            by_seed[seed] = [(r["game"], episode_stats(r)) for r in trajs]
        if by_seed:
            data[stem] = dict(label=label, by_seed=by_seed)
    res = dict(post_hoc=True, analysis="held-out episode length, token cost and plan efficiency (POST HOC, not an endpoint)",
               source=source_note, inputs=inputs, arms={})
    for stem, d in data.items():
        res["arms"][stem] = dict(label=d["label"], seeds=sorted(d["by_seed"]),
                                 per_seed={s: summarize(e) for s, e in d["by_seed"].items()},
                                 pooled=pooled(d["by_seed"]), paired_excess_steps={})
        for ref in (REF_GRPO, REF_PENALTY):
            if ref in data and ref != stem:
                res["arms"][stem]["paired_excess_steps"][f"vs {ref}"] = paired(d["by_seed"], data[ref]["by_seed"])
    os.makedirs(os.path.dirname(out_json), exist_ok=True)
    json.dump(res, open(out_json, "w"), indent=1, default=str)
    if out_md:
        open(out_md, "w").write(markdown(res))
    return res


def markdown(res):
    f = lambda x, p=1: "—" if x is None else f"{x:.{p}f}"
    lines = ["# Held-out efficiency (POST HOC secondary analysis)", "",
             "Not pre-registered and not an endpoint. Step-50 `valid_unseen` evaluations (134 tasks × 4 attempts per seed), "
             "the files already opened for the pre-registered endpoints, each sha256-checked against its manifest. "
             "Pooled over seeds by averaging per task. Source: `results/babel/stage5/heldout_efficiency.json` "
             "(`src/analysis/heldout_efficiency.py`).", "",
             "| arm | seeds | success | T, all | T, solved | excess steps, solved | T / h*₀, solved | tokens / turn | tokens / solved episode |",
             "|---|---|---|---|---|---|---|---|---|"]
    for stem, a in res["arms"].items():
        po = a["pooled"]
        succ = np.mean([v["success"] for v in a["per_seed"].values()])
        lines.append(f"| {a['label']} | {','.join(map(str, a['seeds']))} | {succ:.3f} | {f(po['T_all_task_mean'])} | "
                     f"{f(po['T_success_task_mean'])} | {f(po['excess_success_task_mean'])} | {f(po['ratio_success_task_mean'], 2)} | "
                     f"{f(po['tok_turn_all_task_mean'], 0)} | {f(po['tok_ep_success_task_mean'], 0)} |")
    lines += ["", "Paired difference in per-task mean excess steps over solved attempts, on tasks both arms solve at least "
              "once (10k bootstrap over tasks); negative = fewer wasted steps than the reference.", "",
              "| arm | vs | shared tasks | difference [95% CI] | per seed |", "|---|---|---|---|---|"]
    for stem, a in res["arms"].items():
        for ref, p in a["paired_excess_steps"].items():
            sl = " / ".join(f"{v['diff']:+.1f} (n={v['n_shared_tasks']})" for v in p["seed_level"].values() if v["diff"] is not None)
            lines.append(f"| {a['label']} | {ref.replace('vs ', '')} | {p['n_shared_tasks']} | {p['diff']:+.2f} "
                         f"[{p['ci95'][0]:+.2f}, {p['ci95'][1]:+.2f}] | {sl} |")
    skipped = sum(v["n_success_skipped_no_hstar"] for a in res["arms"].values() for v in a["per_seed"].values())
    lines += ["", f"Solved episodes skipped for a missing h*₀: {skipped}.", ""]
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--work", default=f"/data/user_data/{os.environ.get('USER', '')}/fluxpo_work",
                    help="fluxpo_work directory that owns the evaluation files")
    ap.add_argument("--out", default=os.path.join(ROOT, "results/babel/stage5/heldout_efficiency.json"))
    ap.add_argument("--md", default=os.path.join(ROOT, "analysis/babel/HELDOUT_EFFICIENCY.md"))
    ap.add_argument("--test", nargs="*", help="TEST MODE on unsealed files, no manifest: stem:seed:path ...")
    a = ap.parse_args()
    if a.test:
        groups = defaultdict(list)
        for spec in a.test:
            stem, seed, path = spec.split(":", 2)
            groups[stem].append((int(seed), path, None))
        arms = [(lab, stem, groups[stem]) for lab, stem, _ in ARMS if stem in groups] + \
               [(stem, stem, fs) for stem, fs in groups.items() if stem not in {s for _, s, _ in ARMS}]
        run(arms, a.out, a.md, "TEST MODE: unsealed files, no sha256 check")
        print(open(a.md).read()); return
    mf = manifest_files(a.work)
    arms = []
    for label, stem, _ in ARMS:
        files = [(seed, *mf[(stem, seed)]) for seed in (1, 2, 3) if (stem, seed) in mf]
        if files:
            arms.append((label, stem, files))
    missing = [(stem, s) for _, stem, _ in ARMS for s in (1, 2, 3) if (stem, s) not in mf]
    res = run(arms, a.out, a.md, "valid_unseen step-50 evaluations listed in the Stage 2 and Stage 5 sealed manifests")
    print(open(a.md).read())
    print("not in any manifest (skipped):", missing)
    print("wrote", a.out, "and", a.md)


if __name__ == "__main__":
    main()
