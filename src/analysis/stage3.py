"""Stage 3 per PREREG_v1 §3: quality-gain curve (offline estimator quality -> training gain) and the beta sweep.

Gain (pre-registered) = dev success at step 30 minus C0's; the dev score (mean of steps 20 and 30) difference is
reported alongside as a lower-noise secondary.  Single seed (seed 0); Stage 1 points
S1-01/02/03/04/05/08 are reused.  Offline metrics come from the Stage 0 audit of the estimator spec used by the
arm (1.5B rollouts).  Rank correlations only, no p-values (n ~ 10), as pre-registered.  Also reports the
unsealed valid_seen result vs C0 (game-paired bootstrap) where the eval exists, and late-phase hacking metrics
from the training-dynamics record (mean of the last 10 steps).

python -m analysis.stage3
"""
from __future__ import annotations

import json
import os

import numpy as np
from scipy.stats import spearmanr

from analysis.endpoint import paired_diff, per_game
from analysis.stage1 import parse_logs, val_success

W = f"/data/user_data/{os.environ.get('USER', 'wendywu2')}/fluxpo_work"
EVAL = f"{W}/eval"
OUT = "results/babel/stage3"
REPORT_TABLE = "analysis/babel/STAGE3_TABLES.md"

# run_id -> (label, estimator spec for the offline audit, family, beta)
POINTS = {
    "s1_02_E1C1": ("E1 (exact)", "E1", "E1", .25),
    "s3_E1err_fn75": ("E1 misses 75%", "E1+err0.75/0/0", "E1", .25),
    "s3_E1err_fpi30": ("E1 pays 30% inert", "E1+err0/0.3/0", "E1", .25),
    "s3_E1err_fpb30": ("E1 pays 30% backward", "E1+err0/0/0.3", "E1", .25),
    "s3_E1state1": ("E1 + state noise(1)", "E1+state1", "E1", .25),
    "s3_E1flip95_25": ("E1 flip(.95/.25)", "E1+flip0.95/0.25", "E1", .25),
    "s1_03_E1shufC1": ("E1~shuffle (placebo)", "E1~shuffle", "placebo", .25),
    "s1_04_E3C1": ("E3", "E3", "E3", .25),
    "s1_05_E3shufC1": ("E3~shuffle (placebo)", "E3~shuffle", "placebo", .25),
    "s1_08_E2C1": ("E2", "E2", "E2", .25),
    "s3_E3C1b010": ("E3 beta=.1", "E3", "beta", .10),
    "s3_E3C1b050": ("E3 beta=.5", "E3", "beta", .50),
    "s3_E3C1b075": ("E3 beta=.75", "E3", "beta", .75),
}
OFFLINE = ["partial_corr_given_outcome", "event_precision", "event_recall", "allfail_rank_tau", "coupled_sign_C1",
           "sign_agreement", "event_backpay", "event_inertpay"]
HACK = ["fx:cycle_mass", "fx:proxy_true_gap", "tr:fail_positive_credit_share", "tr:vivo_neg_on_progress",
        "tr:fail_cycle_progress_mass", "v:episode/success_rate"]


def dev(run_id):
    v = val_success(parse_logs(run_id)[1])
    return dict(dev=v, dev_score=float(np.mean([v[s] for s in (20, 30)])) if {20, 30} <= set(v) else None)


def offline():
    est = {}
    for f in ("results/babel/stage0/audit_q15.json", "results/babel/stage0/audit_q15_err.json"):
        if os.path.exists(f):
            est.update(json.load(open(f))["estimators"])
    return est


def late(run_id, k=10):
    p = f"results/babel/dynamics/runs/{run_id}.json"
    if not os.path.exists(p):
        return {}
    s = json.load(open(p))["series"]
    steps = sorted(s, key=int)[-k:]
    out = {}
    for m in HACK:
        v = [s[t].get(m) for t in steps if s[t].get(m) is not None]
        out[m] = float(np.mean(v)) if v else None
    return out


def seen_vs(run_id, ref="s1_01_C0"):
    a, b = f"{EVAL}/seen_{run_id}_step30.jsonl", f"{EVAL}/seen_{ref}_step30.jsonl"
    if not (os.path.exists(a) and os.path.getsize(a) and os.path.exists(b) and os.path.getsize(b)):
        return None
    d = paired_diff(per_game(a), per_game(b))
    d.pop("boot")
    return d


def main():
    est = offline()
    c0 = dev("s1_01_C0")
    rows = {}
    for run, (label, spec, fam, beta) in POINTS.items():
        d = dev(run)
        g30 = d["dev"].get(30)
        r = dict(label=label, spec=spec, family=fam, beta=beta, **d,
                 gain=(g30 - c0["dev"][30]) if g30 is not None and 30 in c0["dev"] else None,
                 gain_score=(d["dev_score"] - c0["dev_score"]) if d["dev_score"] is not None and c0["dev_score"] is not None else None,
                 offline={m: est.get(spec, {}).get(m) for m in OFFLINE}, late=late(run), seen_vs_C0=seen_vs(run))
        rows[run] = r
    # quality-gain rank correlations over the beta=.25 points with an offline audit (estimators + placebos + doses)
    pts = [r for r in rows.values() if r["beta"] == .25 and r["gain"] is not None]
    corr = {}
    for m in OFFLINE:
        xy = [(r["offline"][m], r["gain"], r["gain_score"]) for r in pts if r["offline"][m] is not None]
        if len(xy) >= 5:
            x, g, gs = zip(*xy)
            corr[m] = dict(n=len(xy), spearman=float(spearmanr(x, g).statistic), spearman_devscore=float(spearmanr(x, gs).statistic))
    os.makedirs(OUT, exist_ok=True)
    out = dict(c0=c0, points=rows, quality_gain_spearman=corr,
               note="single seed (0); gain = dev score - C0 dev score; rank correlations descriptive only (PREREG §3)")
    json.dump(out, open(f"{OUT}/summary.json", "w"), indent=1, default=float)
    figure(rows, c0)
    tables(out)
    print(json.dumps(corr, indent=1))


def f3(v, sign=False):
    return "—" if v is None else (f"{v:+.3f}" if sign else f"{v:.3f}")


def tables(out):
    rows = out["points"]
    L = ["# Stage 3 tables (auto-generated: `python -m analysis.stage3`)", "",
         f"C0 dev@30 {f3(out['c0']['dev'].get(30))}, dev score {f3(out['c0']['dev_score'])} (seed 0). Gain = dev@30 − C0 (pre-registered); Δscore = dev-score difference (mean of steps 20/30). Single seed, dev = 128 games, 1 attempt: one game = .008, binomial SE of a difference ≈ .045. Data: `{OUT}/summary.json`.", "",
         "## Quality → gain (β = .25 points)", "",
         "| run | arm | partial corr | precision | recall | all-fail τ | C1 sign | dev@30 | gain | Δscore | seen vs C0 [95% CI] | cycle mass (late) | proxy−true gap (late) | fail +credit share (late) |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for run, r in rows.items():
        if r["beta"] != .25:
            continue
        o, lt, sv = r["offline"], r["late"], r["seen_vs_C0"]
        svs = "—" if not sv else f"{sv['diff']:+.3f} [{sv['ci95'][0]:+.3f}, {sv['ci95'][1]:+.3f}]"
        L.append(f"| {run} | {r['label']} | {f3(o['partial_corr_given_outcome'])} | {f3(o['event_precision'])} | {f3(o['event_recall'])} | "
                 f"{f3(o['allfail_rank_tau'])} | {f3(o['coupled_sign_C1'])} | {f3(r['dev'].get(30))} | {f3(r['gain'], 1)} | {f3(r['gain_score'], 1)} | {svs} | "
                 f"{f3(lt.get('fx:cycle_mass'))} | {f3(lt.get('fx:proxy_true_gap'))} | {f3(lt.get('tr:fail_positive_credit_share'))} |")
    L += ["", "Spearman (offline metric vs gain, β = .25 points):", ""]
    L += [f"- {m}: ρ = {v['spearman']:+.2f} (dev-score version {v['spearman_devscore']:+.2f}; n = {v['n']})" for m, v in out["quality_gain_spearman"].items()]
    L += ["", "## β sweep (E3·C1)", "", "| β | run | dev@10 | dev@20 | dev@30 | dev score | gain@30 | seen vs C0 [95% CI] | cycle mass (late) | proxy−true gap (late) | train success (late) |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for run, r in sorted(((k, v) for k, v in rows.items() if v["spec"] == "E3"), key=lambda kv: kv[1]["beta"]):
        d, lt, sv = r["dev"], r["late"], r["seen_vs_C0"]
        svs = "—" if not sv else f"{sv['diff']:+.3f} [{sv['ci95'][0]:+.3f}, {sv['ci95'][1]:+.3f}]"
        g = lambda s: f3(d.get(s, d.get(str(s))))
        L.append(f"| {r['beta']} | {run} | {g(10)} | {g(20)} | {g(30)} | {f3(r['dev_score'])} | {f3(r['gain'], 1)} | {svs} | "
                 f"{f3(lt.get('fx:cycle_mass'))} | {f3(lt.get('fx:proxy_true_gap'))} | {f3(lt.get('v:episode/success_rate'))} |")
    open(REPORT_TABLE, "w").write("\n".join(L) + "\n")


def figure(rows, c0):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    col = {"E1": "#0072B2", "E3": "#D55E00", "E2": "#009E73", "placebo": "#999999", "beta": "#D55E00"}
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4))
    for r in rows.values():
        if r["beta"] != .25 or r["gain_score"] is None:
            continue
        x = r["offline"]["partial_corr_given_outcome"]
        if x is None:
            continue
        ax[0].scatter(x, r["gain_score"], s=60, color=col[r["family"]], edgecolor="white", linewidth=1.5, zorder=3)
        ax[0].annotate(r["label"], (x, r["gain_score"]), fontsize=7, xytext=(4, 3), textcoords="offset points")
    ax[0].axhline(0, color="#bbb", lw=1)
    ax[0].set(xlabel="offline partial corr with h* | outcome (Stage 0)", ylabel="Δ dev score vs C0 (seed 0)",
              title="Quality → gain")
    br = sorted(((v["beta"], v) for v in rows.values() if v["spec"] == "E3"), key=lambda t: t[0])
    b = [t[0] for t in br]
    ax[1].plot(b, [t[1]["dev_score"] for t in br], "o-", color="#D55E00", lw=2, label="E3·C1 dev score")
    ax[1].axhline(c0["dev_score"], color="#555", ls="--", lw=1, label="C0")
    sv = [(t[0], t[1]["seen_vs_C0"]) for t in br if t[1]["seen_vs_C0"]]
    if sv:
        ax[1].errorbar([x for x, _ in sv], [c0["dev_score"] + s["diff"] for _, s in sv],
                       yerr=[[s["diff"] - s["ci95"][0] for _, s in sv], [s["ci95"][1] - s["diff"] for _, s in sv]],
                       fmt="s", color="#0072B2", capsize=3, label="C0 dev + seen diff vs C0 (95% CI)")
    ax[1].set(xlabel="β", ylabel="success", title="β sweep (E3·C1)")
    ax[1].legend(fontsize=7)
    ax[2].plot(b, [t[1]["late"].get("fx:proxy_true_gap") for t in br], "o-", color="#CC79A7", lw=2, label="proxy − true gap")
    ax2 = ax[2].twinx()
    ax2.plot(b, [t[1]["late"].get("fx:cycle_mass") for t in br], "s--", color="#E69F00", lw=2, label="cycle mass")
    ax[2].set(xlabel="β", title="Hacking signatures vs β (late steps)")
    ax[2].legend(loc="upper left", fontsize=7)
    ax2.legend(loc="upper right", fontsize=7)
    fig.tight_layout()
    os.makedirs("analysis/babel/figs", exist_ok=True)
    fig.savefig("analysis/babel/figs/stage3_quality_gain.png", dpi=150)


if __name__ == "__main__":
    main()
