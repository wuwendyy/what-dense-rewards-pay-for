"""Back-fill every existing FluxPO Babel record into WandB (project fluxpo-babel; D21).

One WandB run per training run (id ``bf_<run>``, job_type ``backfill``, group = stage prefix), logging the full
per-step series from ``results/babel/dynamics/runs/<run>.json`` (console metrics ``v:``, fx diagnostics ``fx:``,
trajectory-derived ``tr:``, generation-text ``gen:``) against a ``train_step`` axis, the run config, the dev curve,
and its unsealed end-of-run evaluations (valid_seen / train-probe success computed from the eval jsonl files).
Sealed valid_unseen files are never opened here.  One extra run ``bf_stage0_audit`` holds the Stage 0 estimator and
coupling audit tables.  Re-running is idempotent per run id (``resume='allow'`` + a summary flag): finished runs are
skipped unless ``--force``.

Run on a node with internet access (Babel login node):
  PYTHONPATH=src python -m analysis.wandb_backfill [--runs s1_ s2_] [--force] [--dry-run]
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re

import numpy as np

W = f"/data/user_data/{os.environ.get('USER', 'wendywu2')}/fluxpo_work"
PROJECT = os.environ.get("WANDB_PROJECT", "fluxpo-babel")
DYN = os.environ.get("FX_RESULTS_DIR", "results/babel") + "/dynamics/runs"


def _key(k: str) -> str:
    return re.sub(r"[^A-Za-z0-9_/.\-]", "_", k.replace(":", "/", 1))


def _num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return f if np.isfinite(f) else None


def eval_success(path):
    if not (os.path.exists(path) and os.path.getsize(path)):
        return None
    s = [float(json.loads(line)["success"]) for line in open(path)]
    return float(np.mean(s)) if s else None


def run_evals(run):
    out = {}
    for split in ("seen", "probe"):          # never 'sealed'
        for step in (30, 50):
            v = eval_success(f"{W}/eval/{split}_{run}_step{step}.jsonl")
            if v is not None:
                out[f"eval/{split}_step{step}_success"] = v
    return out


def backfill_run(wandb, path, force=False, dry=False):
    d = json.load(open(path))
    run = d["run"]
    cfg = {}
    cp = f"{W}/runs/{run}/fx/config.json"
    if os.path.exists(cp):
        cfg = {k: v for k, v in json.load(open(cp)).items() if v is not None}
    cfg.update(stage=run.split("_")[0], run=run, source="backfill from results/babel/dynamics")
    series = d.get("series", {})
    steps = sorted(series, key=int)
    if dry:
        print(f"[dry] {run}: {len(steps)} steps, {len(cfg)} config keys, evals {run_evals(run)}")
        return
    r = wandb.init(project=PROJECT, id=f"bf_{run}", name=run, group=cfg["stage"], job_type="backfill",
                   config=cfg, resume="allow", reinit=True)
    if r.summary.get("backfill_done") and not force:
        print(f"skip {run} (already back-filled)")
        r.finish()
        return
    r.define_metric("train_step")
    r.define_metric("*", step_metric="train_step")
    for s in steps:
        row = {_key(k): v for k, v in ((k, _num(v)) for k, v in series[s].items()) if v is not None}
        row["train_step"] = int(s)
        r.log(row)
    for s, v in sorted((int(k), x) for k, x in (d.get("dev") or {}).items() if _num(x) is not None):
        r.log({"train_step": s, "dev/success": float(v)})
    for k, v in run_evals(run).items():
        r.summary[k] = v
    r.summary["backfill_done"] = True
    r.finish()
    print(f"backfilled {run}: {len(steps)} steps")


def backfill_stage0(wandb, dry=False):
    files = sorted(glob.glob("results/babel/stage0/audit_q*.json")) + sorted(glob.glob("results/babel/stage4/audit_ws_*.json"))
    if dry:
        print("[dry] stage0 audit files:", files)
        return
    r = wandb.init(project=PROJECT, id="bf_stage0_audit", name="stage0_audit", group="s0", job_type="backfill",
                   resume="allow", reinit=True)
    metrics = ["event_precision", "event_recall", "partial_corr_given_outcome", "sign_agreement",
               "allfail_rank_tau", "coupled_sign_C1", "event_inertpay", "event_backpay"]
    for f in files:
        est = json.load(open(f)).get("estimators", {})
        rows = [[name] + [_num(m.get(k)) for k in metrics] for name, m in est.items()]
        r.log({f"audit/{os.path.basename(f)[:-5]}": wandb.Table(columns=["estimator"] + metrics, data=rows)})
    for f in sorted(glob.glob("results/babel/stage0/coupling_audit_q*.json")):
        ca = json.load(open(f))
        rows = []
        for est, by_c in ca.items():
            for c, parts in by_c.items():
                a = parts.get("all", {}) if isinstance(parts, dict) else {}
                rows.append([est, c, _num(a.get("neg_on_progress")), _num(a.get("pos_on_backward")), _num(a.get("sign_agree"))])
        r.log({f"coupling_audit/{os.path.basename(f)[:-5]}": wandb.Table(
            columns=["estimator", "coupling", "neg_on_progress", "pos_on_backward", "sign_agree"], data=rows)})
    r.finish()
    print("backfilled stage0 audits")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="*", default=["s1_", "s2_", "s3_", "s4_"])
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--no-stage0", action="store_true")
    a = ap.parse_args()
    import wandb
    os.environ.setdefault("WANDB_SILENT", "true")
    paths = [p for p in sorted(glob.glob(f"{DYN}/*.json")) if any(os.path.basename(p).startswith(x) for x in a.runs)]
    for p in paths:
        try:
            backfill_run(wandb, p, a.force, a.dry_run)
        except Exception as e:  # noqa: BLE001  (one bad run must not stop the rest)
            print(f"FAILED {os.path.basename(p)}: {e!r}")
    if not a.no_stage0:
        backfill_stage0(wandb, a.dry_run)


if __name__ == "__main__":
    main()
