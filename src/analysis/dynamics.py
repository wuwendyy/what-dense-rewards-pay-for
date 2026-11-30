"""Training-dynamics record and analysis for every Babel run (all stages).

  python -m analysis.dynamics extract [--runs s1_ s3_ ...]   # per-run step series -> results/babel/dynamics/runs/<run>.json
  python -m analysis.dynamics report  [--prefix s1_]          # cross-run tables + figures -> analysis/babel/DYNAMICS_<prefix>.md

Sources per run (fluxpo_work/runs/<run>):
  A. console log `step:N - k:v ...` lines: every verl metric (entropy, KL, clipfrac, grad norm, response/prompt
     length & clip ratio, per-task episode success, timing, throughput, memory).  Restarts re-run steps from the
     last checkpoint; the LAST occurrence of a step wins (it is the one whose update survived).
  B. fx/fx_steps.jsonl: group composition, zero-advantage rate, progress/outcome magnitude ratio, success-failure
     margin, cycle mass, proxy-true gap, repeated-state / invalid / backtrack rates, env timing.
  C. fx/traj/step_NNN.jsonl.gz (runs launched after commit e2734b6): per-trajectory per-turn h*, Phi, advantage,
     outcome advantage, validity, tokens, actions, 'Nothing happens' flags.  Derived here:
       in-vivo credit fidelity (sign of advantage / progress term vs true dh*), failure-positive and
       success-negative credit mass, GiGPO-style state groups (same group uid + same true state) and their
       return ties, per-task-type success, length inflation at equal success, action diversity at shared states,
       loop length, noop rate, progress mass on true cycles in failed trajectories (hacking).
  D. fx/val/val_stepNNN.jsonl: per-game dev outcomes -> acquisition / retention between evaluations.
  E. rollouts/N.jsonl (verl dump, all runs): output length, <think>/<action> format rates, distinct-output ratio.
Dev split only; nothing here reads sealed valid_unseen (PREREG_v1 §5).
"""
from __future__ import annotations

import argparse
import glob
import gzip
import json
import os
import re
from collections import Counter, defaultdict

import numpy as np

W = f"/data/user_data/{os.environ.get('USER')}/fluxpo_work"
RES = os.environ.get("FX_RESULTS_DIR", "results/babel")       # collaborators: results/babel_prm
ANA = os.environ.get("FX_ANALYSIS_DIR", "analysis/babel")     # collaborators: analysis/babel_prm
OUT = f"{RES}/dynamics"
_STEP = re.compile(r"step:(\d+) - (.*)$")
_KV = re.compile(r"([A-Za-z0-9_@/\-\.]+):(-?[0-9.]+(?:e[-+]?\d+)?|nan|inf)")
TASKS = ["pick_and_place", "pick_two_obj_and_place", "look_at_obj_in_light", "pick_clean_then_place_in_recep",
         "pick_heat_then_place_in_recep", "pick_cool_then_place_in_recep"]


# ------------------------------------------------------------------ A. console metrics
def console_metrics(run):
    steps = {}
    for p in sorted(glob.glob(f"{W}/logs/arm_fx_{run}_*.out"), key=lambda p: int(re.findall(r"_(\d+)\.out$", p)[0])):
        for line in open(p, errors="replace"):
            m = _STEP.search(line)
            if not m:
                continue
            d = {k: float(v) for k, v in _KV.findall(m.group(2))}
            steps[int(m.group(1))] = d
    return steps


# ------------------------------------------------------------------ B. fx_steps
def fx_steps(run):
    p = f"{W}/runs/{run}/fx/fx_steps.jsonl"
    out = {}
    if not os.path.exists(p):
        return out
    for line in open(p):
        d = json.loads(line)
        s = int(d.get("step", -1))
        flat = {}
        for k, v in d.items():
            if isinstance(v, dict):
                for kk, vv in v.items():
                    flat[f"{k}/{kk}"] = vv
            else:
                flat[k] = v
        out[s] = flat                           # last write wins (restarts)
    return out


# ------------------------------------------------------------------ C. trajectory dumps
def _task_type(task, game):
    s = (game or "").split("/")[0] if game else ""
    for t in sorted(TASKS, key=len, reverse=True):
        if s.startswith(t):
            return t
    return "other"


def traj_step_metrics(recs):
    """Derived per-step metrics from one batch of trajectory records."""
    m = {}
    n_prog = n_back = neg_on_prog = pos_on_back = 0
    pt_agree, pt_n = 0, 0
    fail_pos_mass = fail_mass = succ_neg_mass = succ_mass = 0.0
    cyc_prog_fail, cyc_n_fail = 0.0, 0
    by_task = defaultdict(list)
    noop, loops, toks = [], [], []
    state_groups = defaultdict(list)            # (uid, state) -> [(return, action)]
    len_s, len_f = [], []
    phi_fail_net, h_fail_net = [], []
    for r in recs:
        T = r["T"]
        h = np.array([np.nan if x is None else x for x in r["hstar"]], float)
        adv = np.array([0.0 if x is None else x for x in (r.get("adv") or r.get("adv_native") or [0.0] * T)], float)
        oadv = np.array([0.0 if x is None else x for x in (r.get("outcome_adv") or [0.0] * T)], float)
        dh = np.diff(h)
        prog_term = adv - oadv
        for k in range(T):
            if not np.isfinite(dh[k]) or dh[k] == 0:
                continue
            if dh[k] < 0:
                n_prog += 1; neg_on_prog += adv[k] < 0
            else:
                n_back += 1; pos_on_back += adv[k] > 0
            if r.get("outcome_adv") is not None and abs(prog_term[k]) > 1e-12:
                pt_n += 1; pt_agree += np.sign(prog_term[k]) == -np.sign(dh[k])
        if r["success"]:
            succ_mass += np.abs(adv).sum(); succ_neg_mass += np.abs(adv[adv < 0]).sum(); len_s.append(T)
        else:
            fail_mass += np.abs(adv).sum(); fail_pos_mass += adv[adv > 0].sum(); len_f.append(T)
            if r.get("phi") is not None:
                ph = np.array([np.nan if x is None else x for x in r["phi"]], float)
                if np.isfinite(ph[[0, -1]]).all():
                    phi_fail_net.append(ph[-1] - ph[0])
            if np.isfinite(h[[0, -1]]).all() and h[0] > 0:
                h_fail_net.append((h[0] - h[-1]) / h[0])
            first = {}
            for k, sh in enumerate(r["state_hash"]):
                if sh in first and r.get("outcome_adv") is not None:
                    cyc_prog_fail += float(prog_term[first[sh]:k].sum()); cyc_n_fail += 1
                first[sh] = k
        by_task[_task_type(r.get("task"), r.get("game"))].append(r["success"])
        noop.extend(r.get("noop") or [])
        # loop length: max run of revisits
        seen, rep = set(), 0
        for sh in r["state_hash"]:
            rep += sh in seen; seen.add(sh)
        loops.append(rep / max(1, len(r["state_hash"])))
        toks.extend([x for x in (r.get("tokens") or []) if x is not None])
        ret = float(r["outcome"]) if r.get("outcome") is not None else float(r["success"])
        for k in range(T):
            state_groups[(r["uid"], r["state_hash"][k])].append((ret, r["actions"][k]))
    sg = [v for v in state_groups.values() if len(v) > 1]
    m.update(
        vivo_neg_on_progress=neg_on_prog / n_prog if n_prog else None,
        vivo_pos_on_backward=pos_on_back / n_back if n_back else None,
        vivo_progress_term_sign_agree=pt_agree / pt_n if pt_n else None,
        vivo_true_progress_turn_rate=n_prog / max(1, n_prog + n_back),
        fail_positive_credit_share=fail_pos_mass / fail_mass if fail_mass else None,
        success_negative_credit_share=succ_neg_mass / succ_mass if succ_mass else None,
        fail_cycle_progress_mass=cyc_prog_fail, fail_cycle_count=cyc_n_fail,
        fail_proxy_net_minus_true=(float(np.mean(phi_fail_net)) - float(np.mean(h_fail_net)))
        if phi_fail_net and h_fail_net else None,
        noop_rate=float(np.mean(noop)) if noop else None,
        revisit_rate=float(np.mean(loops)) if loops else None,
        tokens_per_turn=float(np.mean(toks)) if toks else None,
        len_success=float(np.mean(len_s)) if len_s else None, len_fail=float(np.mean(len_f)) if len_f else None,
        state_group_frac_multi=len(sg) / max(1, len(state_groups)),
        state_group_return_tied=float(np.mean([len({x[0] for x in v}) == 1 for v in sg])) if sg else None,
        state_group_action_diversity=float(np.mean([len({x[1] for x in v}) / len(v) for v in sg])) if sg else None,
    )
    for t, v in by_task.items():
        m[f"task_success/{t}"] = float(np.mean(v)); m[f"task_n/{t}"] = len(v)
    games = defaultdict(list)
    for r in recs:
        games[r.get("game")].append(r["success"])
    m["games_solved_any"] = float(np.mean([any(v) for v in games.values()]))
    return m


def traj_metrics(run):
    out = {}
    for p in sorted(glob.glob(f"{W}/runs/{run}/fx/traj/step_*.jsonl.gz")):
        s = int(re.findall(r"step_(\d+)", p)[0])
        recs = [json.loads(x) for x in gzip.open(p, "rt")]
        out[s] = traj_step_metrics(recs)
    return out


# ------------------------------------------------------------------ D. dev per-game outcomes
def val_games(run):
    out = {}
    for p in sorted(glob.glob(f"{W}/runs/{run}/fx/val/val_step*.jsonl")):
        s = int(re.findall(r"val_step(\d+)", p)[0])
        out[s] = {r["game"] or str(r["idx"]): dict(won=bool(r["won"]), T=r["T"], invalid=r["invalid"])
                  for r in map(json.loads, open(p))}
    return out


def acquisition_retention(vg: dict):
    """Between consecutive dev evaluations: games gained / lost / kept (one sample per game; noisy)."""
    ks = sorted(vg)
    rows = []
    for a, b in zip(ks, ks[1:]):
        A, B = vg[a], vg[b]
        g = sorted(set(A) & set(B))
        gained = sum((not A[x]["won"]) and B[x]["won"] for x in g)
        lost = sum(A[x]["won"] and not B[x]["won"] for x in g)
        kept = sum(A[x]["won"] and B[x]["won"] for x in g)
        rows.append(dict(from_step=a, to_step=b, n=len(g), gained=gained, lost=lost, kept=kept,
                         retention=kept / max(1, kept + lost)))
    by_task = defaultdict(lambda: defaultdict(list))
    for s, d in vg.items():
        for gname, v in d.items():
            by_task[_task_type(None, gname)][s].append(v["won"])
    return rows, {t: {s: float(np.mean(v)) for s, v in sorted(d.items())} for t, d in by_task.items()}


# ------------------------------------------------------------------ E. generation text
_THINK = re.compile(r"<think>(.*?)</think>", re.S)
_ACT = re.compile(r"<action>(.*?)</action>", re.S)


def text_metrics(run, every=1):
    out = {}
    for p in glob.glob(f"{W}/runs/{run}/rollouts/*.jsonl"):
        s = int(os.path.basename(p).split(".")[0])
        if s % every:
            continue
        n = th = ac = 0
        clen, tlen, acts = [], [], Counter()
        for line in open(p, errors="replace"):
            try:
                o = json.loads(line)["output"]
            except Exception:  # noqa: BLE001
                continue
            n += 1
            t = _THINK.search(o); a = _ACT.findall(o)
            th += t is not None; ac += len(a) == 1
            clen.append(len(o)); tlen.append(len(t.group(1).split()) if t else 0)
            if len(a) == 1:
                acts[a[0].strip().lower()] += 1
        if n:
            out[s] = dict(gen_n=n, gen_chars=float(np.mean(clen)), gen_think_words=float(np.mean(tlen)),
                          gen_think_rate=th / n, gen_action_format_rate=ac / n,
                          gen_distinct_action_ratio=len(acts) / max(1, sum(acts.values())))
    return out


# ------------------------------------------------------------------ extract
def extract(run):
    cm, tx = console_metrics(run), text_metrics(run)
    # fx/traj logs count advantage calls from 0; verl global_step (console, rollouts, val) counts from 1
    fx = {k + 1: v for k, v in fx_steps(run).items()}
    tr = {k + 1: v for k, v in traj_metrics(run).items()}
    vg = val_games(run)
    acq, val_task = acquisition_retention(vg)
    steps = sorted(set(cm) | set(fx) | set(tr) | set(tx))
    series = {}
    for s in steps:
        row = {}
        for src, d in (("v", cm), ("fx", fx), ("tr", tr), ("gen", tx)):
            for k, v in d.get(s, {}).items():
                row[f"{src}:{k}"] = v
        series[s] = row
    cfg = {}
    cp = f"{W}/runs/{run}/fx/config.json"
    if os.path.exists(cp):
        cfg = json.load(open(cp))
    res = dict(run=run, config=cfg, n_steps=len(steps), series=series,
               dev_per_game_steps=sorted(vg), acquisition_retention=acq, dev_task_success=val_task,
               sources=dict(console=len(cm), fx_steps=len(fx), traj=len(tr), gen=len(tx), val=len(vg)))
    os.makedirs(f"{OUT}/runs", exist_ok=True)
    json.dump(res, open(f"{OUT}/runs/{run}.json", "w"), default=float)
    return res


# ------------------------------------------------------------------ report
KEY = [  # (metric, label) shown in tables/figures
    ("v:episode/success_rate", "train success"), ("v:val/success_rate", "dev success"),
    ("v:actor/entropy_loss", "entropy (sum)"), ("v:actor/ppo_kl", "PPO KL"), ("v:actor/kl_loss", "KL to ref"),
    ("v:actor/pg_clipfrac", "clip frac"), ("v:actor/grad_norm", "grad norm"),
    ("v:response_length/mean", "resp len (tok)"), ("v:response_length/clip_ratio", "resp clip ratio"),
    ("v:episode/length/mean", "episode len"),
    ("fx:frac_groups/all_fail", "all-fail groups"), ("fx:frac_groups/mixed", "mixed groups"),
    ("fx:zero_advantage_rate", "zero-adv rate"), ("fx:progress_to_outcome_ratio", "|prog|/|outcome|"),
    ("fx:min_success_failure_margin", "succ-fail margin"), ("fx:cycle_mass", "cycle mass"),
    ("fx:proxy_true_gap", "proxy-true gap"), ("fx:repeated_state_rate", "repeated-state"),
    ("fx:invalid_rate", "invalid-action"), ("fx:backtrack_rate", "backtrack"),
    ("tr:vivo_neg_on_progress", "neg adv on true progress"), ("tr:vivo_pos_on_backward", "pos adv on backward"),
    ("tr:fail_positive_credit_share", "failure +credit share"), ("tr:noop_rate", "'Nothing happens'"),
    ("tr:state_group_return_tied", "state-group ties"), ("tr:fail_cycle_progress_mass", "fail cycle prog mass"),
    ("gen:gen_think_words", "think words"), ("gen:gen_action_format_rate", "action format ok"),
    ("gen:gen_distinct_action_ratio", "distinct actions"),
]


def _window(series, key, lo, hi):
    v = [series[s].get(key) for s in series if lo <= int(s) <= hi]
    v = [x for x in v if x is not None and np.isfinite(x)]
    return float(np.mean(v)) if v else None


def _slope(series, key):
    xs, ys = [], []
    for s, row in series.items():
        y = row.get(key)
        if y is not None and np.isfinite(y):
            xs.append(int(s)); ys.append(y)
    return float(np.polyfit(xs, ys, 1)[0]) if len(xs) >= 5 else None


# An "early vs late" table is meaningless for a run that has barely started: with 4 of 50 steps logged,
# "early = steps 0-9" and "late = last 10" are the same four points. Such runs are listed separately as
# in progress instead of being averaged into the table.
MIN_STEPS_FOR_TABLE = 10


def report(prefix):
    runs, partial = {}, {}
    for p in sorted(glob.glob(f"{OUT}/runs/{prefix}*.json")):
        d = json.load(open(p))
        d["series"] = {int(k): v for k, v in d["series"].items()}
        if len(d["series"]) < MIN_STEPS_FOR_TABLE:
            partial[d["run"]] = len(d["series"])
            continue
        runs[d["run"]] = d
    if partial:
        print("in progress, left out of the table: " + ", ".join(f"{r} ({n} steps)" for r, n in sorted(partial.items())))
    if not runs:
        print("no runs"); return
    table = {}
    for r, d in runs.items():
        S = d["series"]
        last = max(S) if S else 0
        table[r] = {k: dict(early=_window(S, k, 0, 9), late=_window(S, k, max(0, last - 9), last),
                            slope=_slope(S, k)) for k, _ in KEY}
        table[r]["_meta"] = dict(n_steps=d["n_steps"], last_step=last, sources=d["sources"],
                                 dev=[(s, S[s].get("v:val/success_rate")) for s in sorted(S) if S[s].get("v:val/success_rate") is not None])
    # early-dynamics -> final dev success (exploratory; n = number of runs; Spearman)
    from scipy.stats import spearmanr
    final = {r: (table[r]["_meta"]["dev"][-1][1] if table[r]["_meta"]["dev"] else None) for r in table}
    pred = {}
    for k, _ in KEY:
        xs = [(table[r][k]["early"], final[r]) for r in table if table[r][k]["early"] is not None and final[r] is not None]
        if len(xs) >= 6:
            rho, p = spearmanr(*zip(*xs))
            pred[k] = dict(n=len(xs), spearman=float(rho), p=float(p))
    out = dict(prefix=prefix, runs=table, early_predicts_final_dev=pred, _partial=partial)
    os.makedirs(OUT, exist_ok=True)
    json.dump(out, open(f"{OUT}/summary_{prefix.rstrip('_')}.json", "w"), indent=1, default=float)
    _figures(runs, prefix)
    _markdown(out, runs, prefix)


FAMILY_COLORS = {"C0": "#000000", "E1·C1": "#0072B2", "E3·C1": "#009E73", "placebo": "#999999",
                 "E3·C2/C8": "#E69F00", "E2·C1": "#56B4E9", "C5/C6": "#CC79A7", "GiGPO": "#D55E00"}


def family(cfg):
    est, cp = (cfg.get("EST") or ""), (cfg.get("COUPLING") or "")
    if cp == "native":
        return "GiGPO"
    if cp == "C0":
        return "C0"
    if "shuffle" in est or "chrono" in est:
        return "placebo"
    if cp in ("C5", "C6", "C7"):
        return "C5/C6"
    if cp in ("C2", "C8"):
        return "E3·C2/C8"
    if est.startswith("E2"):
        return "E2·C1"
    if est.startswith("E3") or est.startswith("W3"):
        return "E3·C1"
    return "E1·C1"


def _figures(runs, prefix):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    keys = [k for k in KEY if any(k[0] in row for d in runs.values() for row in d["series"].values())]
    nc = 4; nr = int(np.ceil(len(keys) / nc))
    fig, axes = plt.subplots(nr, nc, figsize=(4.2 * nc, 2.6 * nr), squeeze=False)
    seen = set()
    okabe = ["#000000", "#E69F00", "#56B4E9", "#009E73", "#0072B2", "#D55E00", "#CC79A7", "#999999"]
    by_run = len(runs) <= 8          # few runs: one colour per run (fixed order); else colour by arm family
    for ax, (k, lab) in zip(axes.flat, keys):
        for ri, (r, d) in enumerate(runs.items()):
            fam = family(d.get("config", {}))
            col = okabe[ri] if by_run else FAMILY_COLORS[fam]
            name = r if by_run else fam
            xs = [s for s in sorted(d["series"]) if d["series"][s].get(k) is not None]
            ys = [d["series"][s][k] for s in xs]
            if not xs:
                continue
            ls = "--" if fam == "placebo" else "-"
            ax.plot(xs, ys, ls, color=col, lw=1.4 if fam != "C0" else 2.0, alpha=.9,
                    marker="o" if k == "v:val/success_rate" else None, ms=4,
                    label=name if name not in seen else None)
            seen.add(name)
        ax.set_title(lab, fontsize=9, loc="left"); ax.tick_params(labelsize=7)
        ax.grid(alpha=.25, lw=.5)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    for ax in list(axes.flat)[len(keys):]:
        ax.axis("off")
    fig.legend(loc="upper center", ncol=min(8, len(seen)), fontsize=8, frameon=False)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    os.makedirs(f"{ANA}/figs", exist_ok=True)
    fig.savefig(f"{ANA}/figs/dynamics_{prefix.rstrip('_')}.png", dpi=130)
    plt.close(fig)


def _fmt(x, nd=3):
    return "–" if x is None else f"{x:.{nd}f}"


# How many seeds each stage runs, so the caveat printed in the report is the right one for that stage.
SEED_CAVEAT = {
    "s1_": "Single seed per arm: differences between runs are descriptive, not tested. ",
    "s3_": "Single seed per arm: differences between runs are descriptive, not tested. ",
    "s4_": "Single seed (WebShop, exploratory): differences between runs are descriptive, not tested. ",
    "s2_": "Seeds 1-3 per arm; per-run series here are per seed, so read the stage report for the pooled, "
           "game-paired comparisons. ",
    "s5_": "Wave 1 is one seed per arm (runs ending _s0) and is a screen, never a result on its own "
           "(PREREG_v2 §7.1); wave 2 adds seeds 1-3 for the selected arms. Differences between single-seed "
           "runs are descriptive, not tested. ",
}


def _seed_caveat(prefix):
    return SEED_CAVEAT.get(prefix, "Read the stage report for how many seeds this stage runs. ")


def _markdown(out, runs, prefix):
    partial = out.get("_partial") or {}
    L = [f"# Training dynamics — `{prefix}*` (auto-generated by `python -m analysis.dynamics report --prefix {prefix}`)",
         "", f"Figure: `{ANA}/figs/dynamics_{prefix.rstrip('_')}.png`. Per-run series: "
         f"`{OUT}/runs/<run>.json`. Early = mean over steps 0–9, late = last 10 logged steps. "
         + _seed_caveat(prefix) +
         "verl prints PPO KL / clip frac rounded to 3 decimals, so those two series are quantised.", ""]
    if partial:
        L += [f"**Runs still in progress, left out of every table below** (fewer than {MIN_STEPS_FOR_TABLE} logged "
              "steps, so an early-vs-late split would compare a window with itself): "
              + ", ".join(f"`{r}` ({n} steps)" for r, n in sorted(partial.items())) + ".", ""]
    for k, lab in KEY:
        L += [f"### {lab} (`{k}`)", "", "| run | early | late | slope/step |", "|---|---|---|---|"]
        any_ = False
        for r, t in out["runs"].items():
            e = t[k]
            if e["early"] is None and e["late"] is None:
                continue
            any_ = True
            L.append(f"| {r} | {_fmt(e['early'])} | {_fmt(e['late'])} | {_fmt(e['slope'], 4)} |")
        if not any_:
            L.pop(); L.pop(); L.pop(); L.pop()
            continue
        L.append("")
    L += ["## Early dynamics vs final dev success (Spearman across runs; exploratory)", "",
          "| metric | n | rho | p |", "|---|---|---|---|"]
    for k, v in sorted(out["early_predicts_final_dev"].items(), key=lambda kv: -abs(kv[1]["spearman"])):
        L.append(f"| {k} | {v['n']} | {v['spearman']:.2f} | {v['p']:.3f} |")
    L += ["", "## Dev acquisition / retention between evaluations (per game, 1 sample each)", "",
          "| run | from→to | gained | lost | kept | retention |", "|---|---|---|---|---|---|"]
    for r, d in runs.items():
        for a in d.get("acquisition_retention", []):
            L.append(f"| {r} | {a['from_step']}→{a['to_step']} | {a['gained']} | {a['lost']} | {a['kept']} | {a['retention']:.2f} |")
    open(f"{ANA}/DYNAMICS_{prefix.rstrip('_')}.md", "w").write("\n".join(L) + "\n")
    print(f"wrote {ANA}/DYNAMICS_{prefix.rstrip('_')}.md")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["extract", "report"])
    ap.add_argument("--runs", nargs="*", default=None, help="run ids or prefixes")
    ap.add_argument("--prefix", default="s1_")
    a = ap.parse_args()
    if a.cmd == "extract":
        allr = sorted(os.path.basename(p) for p in glob.glob(f"{W}/runs/*") if os.path.isdir(p))
        sel = [r for r in allr if not a.runs or any(r.startswith(x) for x in a.runs)]
        for r in sel:
            d = extract(r)
            print(r, d["n_steps"], d["sources"], flush=True)
    else:
        report(a.prefix)


if __name__ == "__main__":
    main()
