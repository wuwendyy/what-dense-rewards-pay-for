"""Stage 1 analysis per PREREG_v1 §3 (selection rule) and §6 (kill rules / hacking flags).

Reads each run's console logs (all requeue restarts appended) for `val/*success_rate` at the
evaluation steps, and `$RUN/fx/fx_steps.jsonl` for per-step dynamics. Writes
results/babel/<stage>/summary.json, a markdown table, and per-run summaries with file hashes.
Usage: python -m analysis.stage1 [--prefix s1_] [--out results/babel/stage1]
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re

import numpy as np

W = f"/data/user_data/{os.environ.get('USER')}/fluxpo_work"
STEP_RE = re.compile(r"step:(\d+) - (.*)")
KV_RE = re.compile(r"([\w/@.\-]+):([-+0-9.eE]+|nan)")

ARMS = {  # PREREG_v1 §3
    "01_C0": ("C0", "floor"), "02_E1C1": ("E1·C1", "reference"), "03_E1shufC1": ("E1~shuffle·C1", "placebo"),
    "04_E3C1": ("E3·C1", "pf"), "05_E3shufC1": ("E3~shuffle·C1", "placebo"), "06_E3C2": ("E3·C2", "pf"),
    "07_E3C8": ("E3·C8", "pf"), "08_E2C1": ("E2·C1", "pf"), "09_E3C5c05": ("E3·C5(.5)", "C5"),
    "10_E3C5c025": ("E3·C5(.25)", "C5"), "11_E3C6l025": ("E3·C6(.25)", "C6"), "12_E3C6l01": ("E3·C6(.1)", "C6"),
    "13_GiGPOw1": ("GiGPO(1)", "GiGPO"), "14_GiGPOw05": ("GiGPO(.5)", "GiGPO"),
}


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest() if os.path.exists(p) else None


def parse_logs(run_id):
    logs = sorted(glob.glob(f"{W}/logs/arm_fx_{run_id}_*.out"))
    steps = {}
    for p in logs:
        for line in open(p, errors="ignore"):
            m = STEP_RE.search(line)
            if not m:
                continue
            kv = {k: float(v) for k, v in KV_RE.findall(m.group(2))}
            steps.setdefault(int(m.group(1)), {}).update(kv)
    return logs, steps


def fx_steps(run_id):
    p = f"{W}/runs/{run_id}/fx/fx_steps.jsonl"
    rows = {}
    if os.path.exists(p):
        for line in open(p):
            r = json.loads(line)
            rows[r["step"]] = r      # later lines (after a resume) overwrite earlier ones
    return p, [rows[k] for k in sorted(rows)]


def val_success(steps):
    out = {}
    for s, kv in steps.items():
        v = [x for k, x in kv.items() if k.startswith("val/") and k.endswith("success_rate") and k.count("/") == 1]
        if v:
            out[s] = v[0]
    return out


def run_summary(prefix, key):
    run_id = prefix + key
    logs, steps = parse_logs(run_id)
    fxp, rows = fx_steps(run_id)
    val = val_success(steps)
    last = max(steps) if steps else 0
    inv = [r.get("invalid_rate", np.nan) for r in rows]
    s = dict(run_id=run_id, arm=ARMS[key][0], family=ARMS[key][1], last_step=last, n_fx_rows=len(rows),
             dev_success=val, dev_score=(np.mean([val[k] for k in (20, 30) if k in val]) if {20, 30} <= set(val) else None),
             train_success=[r.get("success") for r in rows], invalid_rate=inv,
             repeated_state_rate=[r.get("repeated_state_rate") for r in rows],
             backtrack_rate=[r.get("backtrack_rate") for r in rows],
             cycle_mass=[r.get("cycle_mass") for r in rows], proxy_true_gap=[r.get("proxy_true_gap") for r in rows],
             identical_groups_step1=rows[1].get("identical_groups") if len(rows) > 1 else None,
             step_time_s=[kv.get("timing_s/step") for _, kv in sorted(steps.items())],
             logs=[os.path.relpath(p, W) for p in logs], fx_steps=os.path.relpath(fxp, W), fx_steps_sha256=sha(fxp),
             config=f"runs/{run_id}/fx/config.json")
    return s


def smooth(x, k=3):
    x = np.asarray([np.nan if v is None else v for v in x], float)
    return np.array([np.nanmean(x[max(0, i - k + 1):i + 1]) for i in range(len(x))]) if len(x) else x


def apply_rules(runs):
    c0 = runs.get("01_C0")
    flags = {}
    for k, r in runs.items():
        f = []
        inv = np.asarray([np.nan if v is None else v for v in r["invalid_rate"]], float)
        if len(inv) >= 3 and any(np.all(inv[i:i + 3] > 0.30) for i in range(len(inv) - 2)):
            f.append("KILL: invalid-action rate > 30% for 3 consecutive steps")
        if c0 and k != "01_C0" and len(r["train_success"]) > 20 and len(c0["train_success"]) > 20:
            a, b = smooth(r["train_success"])[20], smooth(c0["train_success"])[20]
            if b > 0 and a < 0.5 * b:
                f.append(f"KILL: train success at step 20 ({a:.3f}) < 50% of C0 ({b:.3f}) [3-step trailing mean]")
        if r["identical_groups_step1"] is not None and r["identical_groups_step1"] > 8:
            f.append("INVALID: diversity assertion")
        if c0 and k != "01_C0":
            for m in ("repeated_state_rate", "backtrack_rate"):
                x = np.asarray([np.nan if v is None else v for v in r[m]], float)
                y = np.asarray([np.nan if v is None else v for v in c0[m]], float)
                n = min(len(x), len(y))
                if n and np.nansum(x[:n] > 1.5 * y[:n]) >= 5:
                    f.append(f"HACK-FLAG: {m} > 1.5x C0 on >= 5 steps")
        flags[k] = f
    return flags


def select(runs, flags):
    ok = {k: r for k, r in runs.items() if r["dev_score"] is not None and not any(x.startswith(("KILL", "INVALID")) for x in flags[k])}
    sel = {"always": ["04_E3C1", "05_E3shufC1", "01_C0", "02_E1C1"], "baselines": {}, "pf_survivors": []}
    for fam in ("C5", "C6", "GiGPO"):
        c = [k for k in ok if runs[k]["family"] == fam]
        if c:
            sel["baselines"][fam] = max(c, key=lambda k: ok[k]["dev_score"])
    pf = sorted([k for k in ok if runs[k]["family"] == "pf"], key=lambda k: -ok[k]["dev_score"])
    top2 = pf[:2]
    sel["pf_ranked"] = [(k, ok[k]["dev_score"]) for k in pf]
    sel["pf_survivors"] = [k for k in top2 if k != "04_E3C1"]
    sel["tie_rule_three_pf"] = "04_E3C1" not in top2
    return sel


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prefix", default="s1_")
    ap.add_argument("--out", default="results/babel/stage1")
    a = ap.parse_args()
    runs = {k: run_summary(a.prefix, k) for k in ARMS if glob.glob(f"{W}/logs/arm_fx_{a.prefix}{k}_*.out")}
    flags = apply_rules(runs)
    complete = all(r["last_step"] >= 30 for r in runs.values()) and len(runs) == len(ARMS)
    out = dict(complete=complete, runs=runs, flags=flags, selection=select(runs, flags) if complete else None)
    os.makedirs(f"{a.out}/runs", exist_ok=True)
    for k, r in runs.items():
        json.dump(r, open(f"{a.out}/runs/{r['run_id']}.json", "w"), indent=1, default=float)
    json.dump(out, open(f"{a.out}/summary.json", "w"), indent=1, default=float)
    lines = ["| ID | Arm | last step | dev@10 | dev@20 | dev@30 | dev score | train succ (last 5) | invalid (last 5) | flags |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for k, r in runs.items():
        d = r["dev_success"]
        ts = [x for x in r["train_success"][-5:] if x is not None]
        iv = [x for x in r["invalid_rate"][-5:] if x is not None]
        f = lambda v: "—" if v is None else f"{v:.3f}"
        lines.append(f"| S1-{k[:2]} | {r['arm']} | {r['last_step']} | {f(d.get(10))} | {f(d.get(20))} | {f(d.get(30))} | "
                     f"{f(r['dev_score'])} | {f(np.mean(ts) if ts else None)} | {f(np.mean(iv) if iv else None)} | "
                     f"{'; '.join(flags[k]) or ''} |")
    open(f"{a.out}/table.md", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    if out["selection"]:
        print(json.dumps(out["selection"], indent=1))


if __name__ == "__main__":
    main()
