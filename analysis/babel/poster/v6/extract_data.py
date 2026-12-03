"""Numbers for poster v4_e4 (Wendy's thesis: what to measure before training a progress reward) -> poster_data.json.
Reads only committed result files; run from the repo root:  python3 analysis/babel_prm/poster/v4_e4/extract_data.py
Sources: results/babel/stage0/audit_q15{,_err,_E7}.json (offline audit), analysis/babel/site/data.json `s3`, `s2_ra`
(Stage 3 runs, acquisition), results/babel/stage2/{primary,secondary}_endpoint.json (sealed), results/babel/stage4/
summary.json (WebShop), results/babel_prm/{screen_summary.json, dynamics/runs/p5_E6C1_s0.json} (E6), stage5 C0 row.
"""
import json
import os
from decimal import Decimal, ROUND_HALF_UP

from scipy.stats import spearmanr

R = lambda p: json.load(open(p))
pct = lambda x: float((Decimal(repr(x)) * 100).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))
OUT = os.path.join(os.path.dirname(__file__), "poster_data.json")
D = {}

est = {}
for f in ("audit_q15.json", "audit_q15_err.json", "audit_q15_E7.json"):
    est.update(R(f"results/babel/stage0/{f}")["estimators"])
a15 = R("results/babel/stage0/audit_q15.json")
site = R("analysis/babel/site/data.json")
s3 = {r["run"]: r for r in site["s3"]}
gain = lambda run: dict(v=pct(s3[run]["seen"]["diff"]), lo=pct(s3[run]["seen"]["ci"][0]), hi=pct(s3[run]["seen"]["ci"][1]))

# motivation tiles
gk = a15["group_kinds"]
scr = {r["run"]: r for r in R("results/babel/stage5/screen_summary.json")["rows"]}
D["motivation"] = dict(allfail=round(100 * gk["all_fail"] / sum(gk.values())), n_traj=a15["n_traj"], base_success=a15["success_rate"],
                       zero_adv=round(pct(scr["s1_01_C0"]["late"]["fx:zero_advantage_rate"])))

# RQ1: preregistered sealed endpoint (valid_unseen, seeds 1-3 pooled, 50 steps)
pe, se = R("results/babel/stage2/primary_endpoint.json"), R("results/babel/stage2/secondary_endpoint.json")
P, U = pe["primary"], pe["all_vs_C0_unadjusted"]
d = lambda x: dict(v=pct(x["diff"]), lo=pct(x["ci95"][0]), hi=pct(x["ci95"][1]))
assert pe["best_baseline"] == "11_E3C6l025"
D["heldout"] = dict(
    bars=[dict(label="Outcome-only GRPO", v=pct(U["04_E3C1 - 01_C0"]["mean_b"]), role="base"),
          dict(label="+ shuffled progress (placebo)", v=pct(U["05_E3shufC1 - 01_C0"]["mean_a"]), role="placebo"),
          dict(label="+ task-stage progress", v=pct(U["04_E3C1 - 01_C0"]["mean_a"]), role="works"),
          dict(label="Strongest baseline [3]", v=pct(U["11_E3C6l025 - 01_C0"]["mean_a"]), role="ref")],
    vs_base=d(P["04_E3C1 - 01_C0"]), holm=pct(P["04_E3C1 - 01_C0"]["holm_lower"]),
    vs_shuffle=d(P["04_E3C1 - 05_E3shufC1"]),
    shuffle_seeds=[pct(x["diff"]) for x in P["04_E3C1 - 05_E3shufC1"]["seed_level"]],
    vs_best=d(P["04_E3C1 - 11_E3C6l025"]), shuffle_vs_base=d(U["05_E3shufC1 - 01_C0"]))
ra = site["s2_ra"]["04_E3C1"]
D["acquisition"] = dict(v=pct(ra["acquisition_minus_C0"]), lo=pct(ra["acquisition_minus_C0_ci95"][0]),
                        hi=pct(ra["acquisition_minus_C0_ci95"][1]), n_unsolved=ra["n_base_unsolved"])
ws = R("results/babel/stage4/summary.json")["pairs"]
D["webshop"] = dict(vs_c0=d(ws["success:W3C1-C0"]), vs_chrono=d(ws["success:W3C1-W3chronoC1"]))

# RQ2: error injection into the exact planner (Stage 3, valid_seen, seed 0, 30 steps)
INJ = [("s1_02_E1C1", "Exact planner", "works"), ("s3_E1err_fpb30", "+ pays 30% of backward steps", "works"),
       ("s3_E1err_fpi30", "+ pays 30% of inert steps", "hacked"),
       ("s3_E1err_fn75", "+ misses 75% of progress", "useless"), ("s3_E1flip95_25", "+ detects only 25% (flip)", "useless"),
       ("s1_03_E1shufC1", "Shuffled planner (placebo)", "harmful")]
D["injection"] = [dict(run=r, label=l, role=o, cyc=round(s3[r]["cyc"], 4), gap=round(s3[r]["gap"], 4),
                       prec=round(s3[r]["prec"], 2), **gain(r)) for r, l, o in INJ]
# RQ2 stability: beta sweep for task-stage progress (E3·C1) vs the inert-pay arm (beta .25)
BETA = [(0.1, "s3_E3C1b010"), (0.25, "s1_04_E3C1"), (0.5, "s3_E3C1b050"), (0.75, "s3_E3C1b075")]
D["beta"] = dict(rows=[dict(beta=b, gap=round(s3[r]["gap"], 3), cyc=round(s3[r]["cyc"], 1), **gain(r)) for b, r in BETA],
                 inert_gap=round(s3["s3_E1err_fpi30"]["gap"], 2), inert_cyc=round(s3["s3_E1err_fpi30"]["cyc"], 1),
                 inert_beta=s3["s3_E1err_fpi30"]["beta"])

# RQ3: the offline rule. Trained variants: (audit spec, run, label, outcome class)
e6p = R("results/babel_prm/screen_summary.json")[0]["splits"]["seen"]["vs"]["C0"]
e6s = R("results/babel_prm/dynamics/runs/p5_E6C1_s0.json")["series"]
last = sorted(e6s, key=int)[-10:]
m10 = lambda k: sum(e6s[t][k] for t in last) / len(last)
RULE = [("E1+err0/0.3/0", "s3_E1err_fpi30", "Planner + pays inert steps", "hacked"),
        ("E1+state1", "s3_E1state1", "Planner + state noise", "exception"),
        ("E1~shuffle", "s1_03_E1shufC1", "Shuffled planner", "harmful"),
        ("E3~shuffle", "s1_05_E3shufC1", "Shuffled stage rules", "harmful"),
        ("E1+err0.75/0/0", "s3_E1err_fn75", "Planner, misses 75%", "useless"),
        ("E1+flip0.95/0.25", "s3_E1flip95_25", "Planner, detects 25%", "useless"),
        ("E7", None, "Frozen LLM judge", "untrained"),
        ("E1+err0/0/0.3", "s3_E1err_fpb30", "Planner + pays backward", "works"),
        ("E6", "E6", "Learned value (E6)", "exception"),
        ("E3", "s1_04_E3C1", "Task-stage rules", "works"),
        ("E2", "s1_08_E2C1", "Subgoal certificate", "useless"),
        ("E1", "s1_02_E1C1", "Exact planner", "works")]
rule = []
for spec, run, label, cls in RULE:
    o = est[spec]
    row = dict(label=label, cls=cls, inertpay=round(o["event_inertpay"], 6), recall=round(o["event_recall"], 6),
               cycviol=round(o["cycle_violation_mean"], 6))
    if run == "E6":
        row.update(cyc=round(m10("fx:cycle_mass"), 4), gap=round(m10("fx:proxy_true_gap"), 4),
                   v=pct(e6p["diff"]), lo=pct(e6p["ci95"][0]), hi=pct(e6p["ci95"][1]))
    elif run:
        row.update(cyc=round(s3[run]["cyc"], 4), gap=round(s3[run]["gap"], 4), **gain(run))
    rule.append(row)
D["rule"] = rule
cv = sorted([r["cycviol"] for r in rule if r["cls"] != "untrained"], reverse=True)
D["rule_meta"] = dict(top=cv[0], second=cv[1])

# RQ3: the usual metrics. Sign agreement over all transitions vs only those where true progress moves; coverage.
AG = [("E3", "Task-stage rules"), ("E2", "Subgoal certificate"), ("E4", "Hindsight distance (scores 14% of states)"),
      ("E4f", "Hindsight distance, all states"), ("E6", "Learned value"), ("E7", "Frozen LLM judge"),
      ("E1~shuffle", "Shuffled planner (placebo)"), ("E3~shuffle", "Shuffled stage rules (placebo)")]
D["agreement"] = [dict(spec=s, label=l, all=round(est[s]["sign_agreement"], 6), moving=round(est[s]["sign_agreement_moving"], 6),
                       coverage=round(est[s]["coverage_state"], 6)) for s, l in AG]
assert abs(est["E4"]["coverage_state"] - 0.143) < 0.001          # the label above states it
# gate: Spearman(offline partial correlation, valid_seen gain) over the 10 Stage 1/3 arms, split at .55
GATE = [("s1_03_E1shufC1", "E1~shuffle"), ("s1_05_E3shufC1", "E3~shuffle"), ("s1_08_E2C1", "E2"), ("s3_E1state1", "E1+state1"),
        ("s1_04_E3C1", "E3"), ("s3_E1err_fpi30", "E1+err0/0.3/0"), ("s3_E1err_fpb30", "E1+err0/0/0.3"),
        ("s3_E1flip95_25", "E1+flip0.95/0.25"), ("s3_E1err_fn75", "E1+err0.75/0/0"), ("s1_02_E1C1", "E1")]
pairs = [(est[e]["partial_corr_given_outcome"], s3[r]["seen"]["diff"]) for r, e in GATE]
rho = lambda g: float(spearmanr([a for a, _ in g], [b for _, b in g]).statistic)
lo, hi = [p for p in pairs if p[0] < 0.55], [p for p in pairs if p[0] >= 0.55]
D["gate"] = dict(rho_all=round(rho(pairs), 2), n_all=len(pairs), rho_lo=round(rho(lo), 2), n_lo=len(lo),
                 rho_hi=round(rho(hi), 2), n_hi=len(hi), split=0.55)

# gate scatter (Wendy's panel): each trained arm's offline agreement vs its gain, with its outcome class
CLS = {"s1_03_E1shufC1": "harmful", "s1_05_E3shufC1": "harmful", "s1_08_E2C1": "useless", "s3_E1state1": "exception",
       "s1_04_E3C1": "works", "s3_E1err_fpi30": "hacked", "s3_E1err_fpb30": "works", "s3_E1flip95_25": "useless",
       "s3_E1err_fn75": "useless", "s1_02_E1C1": "works"}
D["gate"]["points"] = [dict(run=r, agree=round(est[e]["partial_corr_given_outcome"], 3), cls=CLS[r], **gain(r)) for r, e in GATE]
json.dump(D, open(OUT, "w"), indent=1, ensure_ascii=False)
for k, v in D.items():
    print(k, json.dumps(v, ensure_ascii=False)[:600])
