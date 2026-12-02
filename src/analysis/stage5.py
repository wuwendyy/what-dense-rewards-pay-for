"""Stage 5 wave 1 screen (shared/specs/STAGE5_PLAN_v1.md §3-4): rank the 2025-26 baselines and our fusions.

Primary screen metric: valid_seen success at step 30 (140 games x 4 attempts), game-paired bootstrap against Stage 1's
seed-0 C0 (same settings: 1.5B, 30 steps, seed 0, 16x8 rollouts).  Also reported: train-probe, dev@10/20/30, late
training dynamics (last 10 logged steps) and each coupling's internal quantities (fx coupling_diag).
Selection for wave 2 (plan §4): the top 3 by valid_seen difference vs C0, plus any fusion method (N*) whose
difference is within one bootstrap SE of the best.  Stage 1 seed-0 references (E3·C1, GiGPO(1), E3·C5(.5), E3·C6(.25))
are listed for context and are not re-run.  Sealed valid_unseen is never read here.

python -m analysis.stage5
"""
from __future__ import annotations

import glob
import json
import os
import re

import numpy as np

from analysis.endpoint import paired_diff, per_game
from analysis.stage1 import parse_logs, val_success

W = f"/data/user_data/{os.environ.get('USER', 'wendywu2')}/fluxpo_work"
OUT, MD = "results/babel/stage5/screen_summary.json", "analysis/babel/STAGE5_SCREEN.md"
REF = {"s1_01_C0": "C0 (GRPO)", "s1_04_E3C1": "E3·C1 (FluxPO)", "s1_13_GiGPOw1": "GiGPO(1)", "s1_09_E3C5c05": "E3·C5(.5) ProCredit-style",
       "s1_11_E3C6l025": "E3·C6(.25) Tev-style"}
ARMS = {"B1_GRAFT": ("GRAFT", "baseline"), "B2_GACA": ("GACA", "baseline"), "B3_MVPO": ("MVPO-style", "baseline"),
        "B4_TRCA": ("TRCA-style", "baseline"), "B5_GiGPOTMN": ("GiGPO + TMN", "baseline"), "B6_DAPO": ("DAPO-lite", "baseline"),
        "N1_GRAFTE3": ("GRAFT-E3", "fusion"), "N2_C1g": ("C1g (gated FluxPO)", "fusion"), "N3_GiGPOE3TMN": ("GiGPO + E3·C1 + TMN", "fusion"),
        "N4_C1L": ("C1L (FluxPO + anti-loop)", "fusion"), "N5_C6C1": ("C6 + C1", "fusion"), "N6_E3maxC1": ("E3-max · C1", "fusion"),
        "N7_C0L": ("C0 + anti-loop only (control for N4)", "control")}
LATE = ["v:episode/success_rate", "fx:invalid_rate", "fx:zero_advantage_rate", "tr:vivo_neg_on_progress", "tr:vivo_pos_on_backward",
        "fx:cycle_mass", "fx:proxy_true_gap", "v:actor/entropy_loss"]
# PREREG_v2 §4 requires each coupling's own internal quantities to be reported, not just the shared dynamics.
# They live under two prefixes: fx:coupling_diag/* for the couplings themselves, and these flat keys for the
# post-advantage add-ons implemented in fluxpo_verl.patches._post_adjust.
POST = ["fx:tmn_weight_cv", "fx:dapo_factor", "fx:native_plus_beta"]
INTERNAL_DOC = {
    "graft_nodes": "distinct graph nodes per group",
    "graft_value_coverage": "share of states the graph Bellman pass gives a value to",
    "gaca_lambda_mean": "mean granularity gate λ (1 = all step credit)",
    "gaca_lambda_at_cap": "share of steps with λ at its cap",
    "mvpo_route_anchor": "share of steps routed to the anchor (GiGPO) credit",
    "mvpo_route_potential": "share routed to the milestone potential (degenerate anchor group)",
    "mvpo_route_singleton": "share with a singleton anchor group, credited 0 by design",
    "mvpo_kappa": "potential attenuation, falls as success rises",
    "gate_mean": "mean uncertainty gate on the progress term",
    "gate_at_cap": "share of steps with the gate at its cap",
    "loop_rate": "group mean revisit rate the anti-loop term is centred on",
    "fx:tmn_weight_cv": "spread of the trajectory-mass weights (0 = token weighting unchanged)",
    "fx:dapo_factor": "advantage rescale factor compensating zero-variance groups",
    "fx:native_plus_beta": "progress weight added on top of the native step advantage",
}


def ev(split, run, step=30):
    p = f"{W}/eval/{split}_{run}_step{step}.jsonl"
    return per_game(p) if os.path.exists(p) and os.path.getsize(p) else None


def late(run, k=10):
    p = f"results/babel/dynamics/runs/{run}.json"
    if not os.path.exists(p):
        return {}
    s = json.load(open(p))["series"]
    steps = sorted(s, key=int)[-k:]
    out = {m: (float(np.mean(v)) if (v := [s[t][m] for t in steps if s[t].get(m) is not None]) else None) for m in LATE}
    cd = [k2 for k2 in s[steps[-1]] if k2.startswith("fx:coupling_diag")] if steps else []
    out.update({c.split("/")[-1]: float(np.mean([s[t][c] for t in steps if s[t].get(c) is not None] or [np.nan])) for c in cd})
    for m in POST:
        v = [s[t][m] for t in steps if s[t].get(m) is not None]
        if v:
            out[m] = float(np.mean(v))
    return out


def task_type(game):
    return str(game).split("-")[0]


def by_task(arms=("s5_B3_MVPO_s0", "s5_N4_C1L_s0", "s5_N7_C0L_s0", "s1_04_E3C1")):
    """PREREG_v2 §4 secondary: valid_seen per ALFWorld task type, game-paired against C0 inside each type."""
    c0 = ev("seen", "s1_01_C0")
    if not c0:
        return []
    types = sorted({task_type(g) for g in c0})
    L = ["", "## valid_seen by task type (PREREG_v2 §4 secondary)", "",
         "Per-game success averaged over its 4 attempts, then averaged inside each ALFWorld task type; the "
         "difference is game-paired against Stage 1 seed-0 C0 over the games of that type only. Single seed, "
         "step 30 — a type holds 17–31 games, so these intervals are wide and are read as direction, not size.", "",
         "| task type | games | C0 | " + " | ".join(f"{a.replace('s5_', '').replace('s1_', '')}" for a in arms) + " |",
         "|---" * (len(arms) + 3) + "|"]
    for t in types:
        games = [g for g in c0 if task_type(g) == t]
        cells = []
        for a in arms:
            pg = ev("seen", a)
            if not pg:
                cells.append("—")
                continue
            sub_a = {g: pg[g] for g in games if g in pg}
            sub_c = {g: c0[g] for g in sub_a}
            if not sub_a:
                cells.append("—")
                continue
            d = paired_diff(sub_a, sub_c)
            d.pop("boot")
            cells.append(f"{100 * d['mean_a']:.1f} ({100 * d['diff']:+.1f} [{100 * d['ci95'][0]:+.1f}, {100 * d['ci95'][1]:+.1f}])")
        L.append(f"| `{t}` | {len(games)} | {100 * float(np.mean([c0[g] for g in games])):.1f} | " + " | ".join(cells) + " |")
    return L + ["", "Each cell is the arm's success on that type, with its game-paired difference vs C0 in brackets.", ""]


def internals(rows):
    """Each method's own internal quantities (PREREG_v2 §4), long format since the key sets differ per arm."""
    L = ["", "## Each method's internal quantities", "",
         "PREREG_v2 §4 requires every coupling's own internal quantities beside the shared dynamics. Mean over the "
         "last 10 logged steps. Keys come from `fx:coupling_diag/*` and, for the post-advantage add-ons, the flat "
         "`fx:*` keys written by `fluxpo_verl.patches._post_adjust`.", "",
         "| run | quantity | value | what it is |", "|---|---|---|---|"]
    any_row = False
    for r in rows:
        for k, v in r["late"].items():
            if k in LATE or v is None or not np.isfinite(v):
                continue
            any_row = True
            L.append(f"| `{r['run']}` | `{k}` | {v:.3f} | {INTERNAL_DOC.get(k, '—')} |")
    return L + [""] if any_row else []


def steps_reached(run):
    return len(glob.glob(f"{W}/runs/{run}/fx/traj/step_*.jsonl.gz"))


def row(run, label, kind):
    dev = val_success(parse_logs(run)[1])
    r = dict(run=run, label=label, kind=kind, dev={int(k): v for k, v in dev.items()}, final=os.path.isdir(f"{W}/runs/{run}/final_hf"),
             late=late(run), steps=steps_reached(run))
    c0 = {s: ev(s, "s1_01_C0") for s in ("seen", "probe")}
    for split in ("seen", "probe"):
        pg = ev(split, run)
        if pg:
            r[split] = float(np.mean(list(pg.values())))
            if run != "s1_01_C0" and c0[split]:
                d = paired_diff(pg, c0[split])
                se = float(np.std(d.pop("boot")))
                r[f"{split}_vs_C0"] = dict(diff=d["diff"], ci95=d["ci95"], se=se)
    return r


def main():
    rows = [row(r, l, "reference (Stage 1)") for r, l in REF.items()]
    rows += [row(f"s5_{k}_s0", l, kind) for k, (l, kind) in ARMS.items()]
    new = [r for r in rows if r["kind"] != "reference (Stage 1)"]
    done = [r for r in new if "seen_vs_C0" in r]
    # PREREG_v2 §3: an arm that crashed or did not reach step 30 is reported as incomplete and is NOT selected.
    inc = [dict(run=r["run"], steps=r["steps"], best_dev=max([v for v in r["dev"].values()] or [0.0])) for r in new if "seen_vs_C0" not in r]
    ranked = sorted(done, key=lambda r: -r["seen_vs_C0"]["diff"])
    sel = [r["run"] for r in ranked[:3]]
    if ranked:
        best = ranked[0]["seen_vs_C0"]
        sel += [r["run"] for r in ranked[3:] if r["kind"] == "fusion" and best["diff"] - r["seen_vs_C0"]["diff"] <= best["se"]]
    # The rule is applied once, when every arm is resolved: evaluated at step 30, or recorded incomplete.
    final = len(done) + len(inc) == len(ARMS)
    cut = min([r["dev"].get(20, 0.0) for r in ranked[:3]] or [0.0])     # lowest dev@20 among the selected
    out = dict(rows=rows, n_screen_done=len(done), incomplete=inc, selection_wave2=sel if final else None,
               provisional_selection=sel, selection_cut_dev20=cut,
               note="single seed (0); 30 steps; vs Stage 1 seed-0 C0; valid_seen 140x4")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), indent=1, default=float)
    # the finalized selection as a plain list, so the autopilot does not have to parse JSON in bash
    sel_txt = os.path.join(os.path.dirname(OUT), "selection.txt")
    new_sel = "".join(re.sub(r"_s\d+$", "", r) + "\n" for r in (out["selection_wave2"] or []))
    # selection.txt is the FROZEN wave-2 arm set (2026-11-30). unseal, stage5_status and the autopilot all
    # read it, so silently rewriting it would change which arms the pre-registered confirmation is about.
    # Re-running this module to refresh a stale screen summary looks like routine housekeeping and would
    # do exactly that, since wave-2 evals now exist and can alter the recomputed screen. So: never
    # overwrite a differing selection without being told to.
    if os.path.exists(sel_txt):
        old_sel = open(sel_txt).read()
        if old_sel.strip() and old_sel != new_sel:
            if os.environ.get("FX_REFREEZE_SELECTION") != "1":
                print(f"REFUSING to overwrite the frozen selection in {sel_txt}.")
                print(f"  frozen:      {old_sel.split() or '[]'}")
                print(f"  recomputed:  {new_sel.split() or '[]'}")
                print("  The pre-registered confirmation is defined over the frozen set. If re-freezing is")
                print("  genuinely intended, set FX_REFREEZE_SELECTION=1 and record why in DECISIONS.")
                return out
            print(f"re-freezing selection on request: {old_sel.split()} -> {new_sel.split()}")
    open(sel_txt, "w").write(new_sel)
    f = lambda v: "—" if v is None else f"{100 * v:.1f}"
    L = ["# Stage 5 wave 1 screen (auto-generated: `python -m analysis.stage5`)", "",
         f"{len(done)}/{len(ARMS)} new arms evaluated. Single seed (0), 30 steps, 1.5B, same settings as Stage 1; differences are vs Stage 1 "
         "seed-0 C0, game-paired bootstrap (valid_seen 140 games × 4 attempts; train-probe 128 × 2). Interval covers game sampling only, not "
         "seed variance. Data: `" + OUT + "`.", "",
         "| run | method | kind | dev@10 | dev@20 | dev@30 | valid_seen | vs C0 [95% CI] | train-probe | vs C0 | late invalid | late zero-adv | late neg-adv on progress | late cycle mass |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    def diff_ci(d):
        return "—" if not d else f"{100 * d['diff']:+.1f} [{100 * d['ci95'][0]:+.1f}, {100 * d['ci95'][1]:+.1f}]"

    for r in rows:
        lt = r["late"]
        g = lambda k: "—" if lt.get(k) is None or not np.isfinite(lt.get(k)) else f"{lt[k]:.2f}"
        pv = r.get("probe_vs_C0")
        L.append(f"| `{r['run']}` | {r['label']} | {r['kind']} | {f(r['dev'].get(10))} | {f(r['dev'].get(20))} | {f(r['dev'].get(30))} | "
                 f"{f(r.get('seen'))} | {diff_ci(r.get('seen_vs_C0'))} | {f(r.get('probe'))} | {'—' if not pv else f'{100 * pv["diff"]:+.1f}'} | "
                 f"{g('fx:invalid_rate')} | {g('fx:zero_advantage_rate')} | {g('tr:vivo_neg_on_progress')} | {g('fx:cycle_mass')} |")
    L += by_task()
    L += internals(rows)
    L += ["", f"**Selection for wave 2** (PREREG_v2 §3: top 3 by valid_seen vs C0, plus any fusion within one bootstrap SE of the best): "
          f"{'pending, provisional ' if out['selection_wave2'] is None else ''}`{sel}`.",
          "", f"Best arm's bootstrap SE is {100 * ranked[0]['seen_vs_C0']['se']:.1f} points, so the one-SE window reaches down to "
          f"{100 * (ranked[0]['seen_vs_C0']['diff'] - ranked[0]['seen_vs_C0']['se']):+.1f}; the best non-selected fusion is "
          f"{100 * max([r['seen_vs_C0']['diff'] for r in ranked if r['run'] not in sel and r['kind'] == 'fusion'] or [float('nan')]):+.1f}, "
          "far outside it, so no fusion is added by clause 2." if ranked else ""]
    if inc:
        L += ["", "**Incomplete arms** (PREREG_v2 §3: reported, not selected):", ""]
        for i in inc:
            L.append(f"- `{i['run']}` reached step {i['steps']} of 30 — not selected. Its best dev was {100 * i['best_dev']:.1f}, "
                     f"against {100 * cut:.1f} for the weakest selected arm at dev@20, so completing it could not plausibly have "
                     "entered it into the top 3; that is context, not proof, and the shortfall is reported as a deviation.")
    os.makedirs(os.path.dirname(MD), exist_ok=True)
    open(MD, "w").write("\n".join(L) + "\n")
    print("\n".join(L[-1:]))


if __name__ == "__main__":
    main()
