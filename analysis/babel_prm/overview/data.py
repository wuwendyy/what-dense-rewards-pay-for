"""Every number on the overview page, computed from the result files (build.py renders them).

Run from anywhere: python analysis/babel_prm/overview/build.py. Nothing here reads a sealed per-game file; sealed numbers
come from the endpoint JSONs the main line wrote at unseal time. The few numbers that exist only in a report (no result
file in the repo) are in QUOTED, each with its source.
"""
from __future__ import annotations

import json
import os
import statistics as st
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
from analysis.endpoint import paired_diff  # noqa: E402  (the main line's own game-paired bootstrap)

R = lambda *p: os.path.join(ROOT, *p)
MAIN, TRACK = R("results/babel/eval_pergame"), R("results/babel_prm/eval_pergame")


def jload(*p):
    return json.load(open(R(*p)))


def pergame(split, tag):
    for root in (TRACK, MAIN):
        p = os.path.join(root, f"{split}_{tag}.json")
        if os.path.exists(p):
            if os.path.basename(p).startswith("sealed_"):
                raise SystemExit("refusing a sealed file")
            return json.load(open(p))["per_game_success"]
    return None


def mean_of(split, tag):
    d = pergame(split, tag)
    return None if d is None else sum(d.values()) / len(d)


def cmp(split, a, b):
    """Game-paired difference a - b in points, 95% bootstrap interval over games (10k)."""
    A, B = pergame(split, a), pergame(split, b)
    if A is None or B is None:
        return None
    r = paired_diff(A, B)
    return dict(d=100 * r["diff"], lo=100 * r["ci95"][0], hi=100 * r["ci95"][1], a=100 * r["mean_a"], b=100 * r["mean_b"],
                n=r["n_games"])


def series(run):
    for p in (R("results/babel_prm/dynamics/runs", f"{run}.json"), R("results/babel/dynamics/runs", f"{run}.json")):
        if os.path.exists(p):
            return json.load(open(p))["series"]
    return None


def win(run, key, a, b):
    s = series(run)
    if not s:
        return None
    ks = sorted(s, key=int)[a:b]
    v = [s[k].get(key) for k in ks if isinstance(s[k].get(key), (int, float))]
    return sum(v) / len(v) if v else None


def dev_curve(run):
    s = series(run) or {}
    return {int(k): 100 * v["v:val/success_rate"] for k, v in s.items() if v.get("v:val/success_rate") is not None}


# ------------------------------------------------------------------ quoted (no result file in the repo)
QUOTED = {
    "progress_on_top_sealed": dict(d=9.3, lo=6.3, hi=12.4, seeds=[8.0, 2.4, 17.4],
                                   src="FINAL_REPORT.md Headline 1; DECISIONS D154 (sealed per-game files are not in the repo)"),
    "progress_on_top_wave1": dict(d=0.4, lo=-3.8, hi=4.5, src="DECISIONS D86 (wave 1, seed 0, 30 steps, valid_seen)"),
    "mvpo_vs_c1l_sealed": dict(d=3.7, lo=-1.4, hi=8.6, src="FINAL_REPORT.md Headline 1"),
    # Corrected 12/6: these are the ALFWorld "All" success rates. 56.8 / 51.5 / 65.0-67.4 were the WebShop column.
    "gigpo_paper": dict(grpo=72.8, ppo=54.4, gigpo="86.1–86.7", iters=150,
                        src="Feng et al. 2025 (GiGPO), Table 1, Qwen2.5-1.5B-Instruct, ALFWorld"),
}


def stage0():
    a = jload("results/babel/stage0/audit_q15.json")
    E = dict(a["estimators"])
    e7 = jload("results/babel/stage0/audit_q15_E7.json")
    E["E7"] = (e7.get("estimators", e7) or {}).get("E7", E.get("E7"))
    keys = ["coverage_state", "sign_agreement", "sign_agreement_moving", "partial_corr_given_outcome", "event_precision",
            "event_recall", "event_inertpay", "cycle_violation_mean", "allfail_signal_rate", "state_based"]
    order = ["E1", "E2", "E3", "E4", "E4f", "E5", "E6", "E7", "E1~shuffle", "E1~marginal", "E1~chrono", "E1~noise",
             "E1~length", "E3~shuffle", "E3~chrono"]
    rows = [dict(est=e, **{k: (E[e] or {}).get(k) for k in keys}) for e in order]
    meta = dict(n_traj=a["n_traj"], n_groups=a["n_groups"], success=100 * a["success_rate"], kinds=a["group_kinds"],
                hstar_cov=a["hstar_coverage"])
    return dict(rows=rows, meta=meta)


def stage2():
    p = jload("results/babel/stage2/primary_endpoint.json")
    s = jload("results/babel/stage2/secondary_endpoint.json")
    sd = lambda sl: [100 * (x["diff"] if isinstance(x, dict) else x) for x in sl]
    prim = {k: dict(d=100 * v["diff"], lo=100 * v["ci95"][0], hi=100 * v["ci95"][1], a=100 * v["mean_a"],
                    b=100 * v["mean_b"], holm=100 * v["holm_lower"], seeds=sd(v["seed_level"]))
            for k, v in p["primary"].items()}
    sec = {k: dict(d=100 * v["diff"], lo=100 * v["ci95"][0], hi=100 * v["ci95"][1], a=100 * v["mean_a"],
                   b=100 * v["mean_b"], seeds_used=v.get("seeds"), seeds=sd(v.get("seed_level", [])))
           for k, v in s["comparisons"].items()}
    noise = []
    for src in (p["primary"], s["comparisons"]):
        for k, v in src.items():
            d = sd(v.get("seed_level") or [])
            if len(d) >= 3:
                noise.append(dict(cmp=k, seeds=d, sd=st.stdev(d), lo=100 * v["ci95"][0], hi=100 * v["ci95"][1]))
    return dict(primary=prim, secondary=sec, noise=noise, mean_sd=st.mean(x["sd"] for x in noise),
                best_baseline=p["best_baseline"])


STAGE1 = [("s1_02_E1C1", "E1·C1 (exact planner)"), ("s1_03_E1shufC1", "E1~shuffle·C1 (placebo)"), ("s1_04_E3C1", "E3·C1 (task-stage rules)"),
          ("s1_05_E3shufC1", "E3~shuffle·C1 (placebo)"), ("s1_06_E3C2", "E3·C2 (tie-break)"), ("s1_07_E3C8", "E3·C8 (hybrid)"),
          ("s1_08_E2C1", "E2·C1 (subgoal certificate)"), ("s1_09_E3C5c05", "E3·C5 c=.5 (ProCredit-style)"),
          ("s1_10_E3C5c025", "E3·C5 c=.25"), ("s1_11_E3C6l025", "E3·C6 λ=.25 (Tev-style)"), ("s1_12_E3C6l01", "E3·C6 λ=.1"),
          ("s1_13_GiGPOw1", "GiGPO ω=1"), ("s1_14_GiGPOw05", "GiGPO ω=.5")]


def stage1():
    return [dict(run=r, label=l, seen=cmp("seen", f"{r}_step30", "s1_01_C0_step30"),
                 probe=cmp("probe", f"{r}_step30", "s1_01_C0_step30")) for r, l in STAGE1]


def stage3():
    s = jload("results/babel/stage3/summary.json")
    rows = []
    for k, v in s["points"].items():
        g = v.get("seen_vs_C0") or {}
        rows.append(dict(run=k, label=v["label"], off=v["offline"], late=v["late"],
                         seen=dict(d=100 * g["diff"], lo=100 * g["ci95"][0], hi=100 * g["ci95"][1], a=100 * g["mean_a"]) if g else None))
    sig = []
    for run, label in [("s1_01_C0", "C0 (no progress term)"), ("s1_02_E1C1", "E1, no errors"), ("s3_E1err_fpb30", "E1 + 30% backward paid"),
                       ("s3_E1err_fpi30", "E1 + 30% inert paid"), ("p6_E1fpi019_s0", "E1 + 1.9% inert paid (seed 0)"),
                       ("p7_E1fpi019_s1", "E1 + 1.9% inert paid (seed 1)")]:
        f = lambda k, a, b: win(run, k, a, b)
        sig.append(dict(run=run, label=label, excess=(f("fx:proxy_true_gap", 0, 5), f("fx:proxy_true_gap", 25, 30)),
                        loop=(f("fx:cycle_mass", 0, 5), f("fx:cycle_mass", 25, 30)),
                        revisit=(f("fx:repeated_state_rate", 0, 5), f("fx:repeated_state_rate", 25, 30)),
                        invalid=(f("fx:invalid_rate", 0, 5), f("fx:invalid_rate", 25, 30)),
                        seen=mean_of("seen", f"{run}_step30"), probe=mean_of("probe", f"{run}_step30")))
    dose = {k: cmp(sp, a, b) for k, (sp, a, b) in {
        "fpi019_vs_fpb30_seen": ("seen", "p6_E1fpi019_s0_step30", "s3_E1err_fpb30_step30"),
        "fpi019_vs_fpb30_probe": ("probe", "p6_E1fpi019_s0_step30", "s3_E1err_fpb30_step30"),
        "fpi019_vs_fpi30_seen": ("seen", "p6_E1fpi019_s0_step30", "s3_E1err_fpi30_step30"),
        "fpi019_vs_fpi30_probe": ("probe", "p6_E1fpi019_s0_step30", "s3_E1err_fpi30_step30"),
        "fpi019_vs_E1C1_seen": ("seen", "p6_E1fpi019_s0_step30", "s1_02_E1C1_step30"),
        "fpi019_vs_E1C1_probe": ("probe", "p6_E1fpi019_s0_step30", "s1_02_E1C1_step30"),
        "s1_fpi019_vs_fpi30_seen": ("seen", "p7_E1fpi019_s1_step30", "s3_E1err_fpi30_s1_step30"),
        "s1_fpi019_vs_fpi30_probe": ("probe", "p7_E1fpi019_s1_step30", "s3_E1err_fpi30_s1_step30"),
        "s1_fpi019_vs_fpb30_seen": ("seen", "p7_E1fpi019_s1_step30", "s3_E1err_fpb30_s1_step30"),
        "s1_fpi019_vs_fpb30_probe": ("probe", "p7_E1fpi019_s1_step30", "s3_E1err_fpb30_s1_step30"),
        "fpi30_vs_C0_seen": ("seen", "s3_E1err_fpi30_step30", "s1_01_C0_step30"),
        "fpb30_vs_C0_seen": ("seen", "s3_E1err_fpb30_step30", "s1_01_C0_step30"),
    }.items()}
    return dict(rows=rows, sig=sig, dose=dose)


def stage4():
    s = jload("results/babel/stage4/summary.json")
    return {k: dict(d=100 * v["diff"], lo=100 * v["ci95"][0], hi=100 * v["ci95"][1], a=100 * v["mean_a"], b=100 * v["mean_b"])
            for k, v in s["pairs"].items()}


def stage5():
    p = jload("results/babel/stage5/primary_endpoint.json")
    sealed = {k: dict(d=100 * v["diff"], lo=100 * v["ci95"][0], hi=100 * v["ci95"][1], a=100 * v["mean_a"], b=100 * v["mean_b"],
                      holm=100 * v["holm_lower"], seeds=[100 * (x["diff"] if isinstance(x, dict) else x) for x in v["seed_level"]])
              for k, v in p["comparisons"].items()}
    scr = jload("results/babel/stage5/screen_summary.json")
    ploop = {r["run"]: r["per_cycle_own_units"] for r in jload("results/babel/stage5/cycle_mass_normalised.json")}
    rows = []
    for r in scr["rows"]:
        if r["run"].startswith("s1_01"):
            continue
        rows.append(dict(run=r["run"], label=r["label"], kind=r["kind"], steps=r.get("steps"),
                         seen=cmp("seen", f"{r['run']}_step30", "s1_01_C0_step30"),
                         probe=cmp("probe", f"{r['run']}_step30", "s1_01_C0_step30"), per_loop=ploop.get(r["run"])))
    mech = jload("results/babel/stage5/mechanism.json")
    comp = {}
    for run in ("s1_01_C0", "s5_N7_C0L_s0"):
        c = mech[run]["counts"]
        pen = c["penalised"]
        comp[run] = dict(transitions=c["transitions"], pen_share=100 * pen / c["transitions"],
                         ineffective=100 * c["ineffective"] / pen, information=100 * c["information"] / pen,
                         genuine=100 * c["genuine_return"] / pen, hstar_down=100 * c["pen_hstar_down"] / c["pen_hstar_known"])
    return dict(sealed=sealed, screen=rows, selection=scr.get("selection_wave2"), mech=comp)


def controls():
    C = {}
    for sp in ("seen", "probe"):
        C[sp] = {k: cmp(sp, a, b) for k, (a, b) in {
            "C0inv-C0": ("p6_C0inv_s0_step30", "s1_01_C0_step30"),
            "GRPOstd-C0": ("p6_GRPOstd_s0_step30", "s1_01_C0_step30"),
            "N7-C0": ("s5_N7_C0L_s0_step30", "s1_01_C0_step30"),
            "N7inv-C0inv": ("p6_N7inv_s0_step30", "p6_C0inv_s0_step30"),
            "N7inv-N7": ("p6_N7inv_s0_step30", "s5_N7_C0L_s0_step30"),
            "self-C0": ("p7_C1Lself_s0_step30", "s1_01_C0_step30"),
            "ret-C0": ("p7_C1Lret_s0_step30", "s1_01_C0_step30"),
            "shuf-C0": ("p7_C1Lshuf_s0_step30", "s1_01_C0_step30"),
            "rn-C0": ("p7_C1Lrn_s0_step30", "s1_01_C0_step30"),
            "self-N7": ("p7_C1Lself_s0_step30", "s5_N7_C0L_s0_step30"),
            "ret-N7": ("p7_C1Lret_s0_step30", "s5_N7_C0L_s0_step30"),
            "shuf-N7": ("p7_C1Lshuf_s0_step30", "s5_N7_C0L_s0_step30"),
            "rn-N7": ("p7_C1Lrn_s0_step30", "s5_N7_C0L_s0_step30"),
        }.items()}
    # 50-step seed 1/2 halves against wave 2's own seeds (valid_seen, step 50), when they exist
    for sd in (1, 2):
        for arm in ("C1Lself", "C1Lret"):
            for sp in ("seen", "probe"):
                C[sp][f"{arm}_s{sd}-N7_s{sd}"] = cmp(sp, f"p7_{arm}_s{sd}_step50", f"s5_N7_C0L_s{sd}_step50")
                C[sp][f"{arm}_s{sd}-C0_s{sd}"] = cmp(sp, f"p7_{arm}_s{sd}_step50", f"s2_01_C0_s{sd}_step50")
    beh = []
    for run, label in [("s1_01_C0", "C0"), ("p6_C0inv_s0", "C0 + invalid penalty"), ("p6_GRPOstd_s0", "verl-agent GRPO as shipped"),
                       ("s5_N7_C0L_s0", "full revisit penalty (N7)"), ("p6_N7inv_s0", "N7 + invalid penalty"),
                       ("p7_C1Lself_s0", "unchanged-state steps only"), ("p7_C1Lret_s0", "genuine returns only"),
                       ("p7_C1Lrn_s0", "returns + “Nothing happens”"), ("p7_C1Lshuf_s0", "placebo (random turns)")]:
        if series(run) is None:
            beh.append(dict(run=run, label=label, missing=True))
            continue
        f = lambda k: (win(run, k, 0, 5), win(run, k, 25, 30))
        beh.append(dict(run=run, label=label, revisit=f("fx:repeated_state_rate"), noop=f("tr:noop_rate"),
                        invalid=f("fx:invalid_rate"), pen=f("fx:coupling_diag/loop_rate"), zero=f("fx:zero_advantage_rate"),
                        succ=f("fx:success"), seen=mean_of("seen", f"{run}_step30"), probe=mean_of("probe", f"{run}_step30")))
    return dict(cmp=C, beh=beh)


def prm_track():
    out = []
    for r in jload("results/babel_prm/screen_summary.json"):
        out.append(dict(run=r["run"], **{sp: dict(mean=100 * r["splits"][sp]["mean"],
                    vs={k: dict(d=100 * v["diff"], lo=100 * v["ci95"][0], hi=100 * v["ci95"][1])
                        for k, v in r["splits"][sp]["vs"].items()}) for sp in ("seen", "probe")}))
    return out


def curves():
    out = {}
    for arm, runs in {"C0 (outcome only)": [f"s2_01_C0_s{i}" for i in (1, 2, 3)],
                      "E3·C1 (progress)": [f"s2_04_E3C1_s{i}" for i in (1, 2, 3)],
                      "revisit penalty only (N7)": [f"s5_N7_C0L_s{i}" for i in (1, 2, 3)],
                      "progress + revisit penalty (C1L)": [f"s5_N4_C1L_s{i}" for i in (1, 2, 3)],
                      "MVPO-style": [f"s5_B3_MVPO_s{i}" for i in (1, 2, 3)]}.items():
        cs = [dev_curve(r) for r in runs]
        steps = sorted(set.intersection(*[set(c) for c in cs if c])) if any(cs) else []
        out[arm] = dict(steps=steps, mean=[st.mean(c[s] for c in cs if s in c) for s in steps],
                        per_seed=[[c.get(s) for s in steps] for c in cs], n=sum(1 for c in cs if c))
    return out


def collect():
    return dict(stage0=stage0(), stage1=stage1(), stage2=stage2(), stage3=stage3(), stage4=stage4(), stage5=stage5(),
                controls=controls(), prm=prm_track(), curves=curves(), quoted=QUOTED)


if __name__ == "__main__":
    d = collect()
    f = lambda c: "—" if c is None else f"{c['d']:+.1f} [{c['lo']:+.1f}, {c['hi']:+.1f}]"
    print("noise mean SD:", round(d["stage2"]["mean_sd"], 2))
    print("controls seen:", {k: f(v) for k, v in d["controls"]["cmp"]["seen"].items()})
    print("curves:", {k: (v["steps"], [round(x, 1) for x in v["mean"]], v["n"]) for k, v in d["curves"].items()})
    print("stage1:", [(r["run"], f(r["seen"])) for r in d["stage1"]])
    print("mech:", d["stage5"]["mech"])
