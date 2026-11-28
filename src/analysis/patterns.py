"""Stage 2 behaviour patterns: what did the working methods reinforce relative to outcome-only GRPO (C0)?

Data (read-only):
  * training trajectory dumps   runs/s2_<arm>_s<seed>/fx/traj/step_NNN.jsonl.gz   (steps 0-49)
  * valid_seen evaluations      eval/seen_s2_<arm>_s<seed>_step50.jsonl           (140 games x 4, T=.4)
  * train-probe evaluations     eval/probe_s2_<arm>_s<seed>_step50.jsonl          (128 games x 2)
  * untrained base              eval/{seen,probe}_q15_base_step0.jsonl
Sealing: this module never opens eval/sealed_* nor results/babel/stage2/primary_endpoint.json (`_check_path`).

Outputs: results/babel/patterns/stage2_patterns.json, analysis/babel/figs/patterns_*.png,
analysis/babel/PATTERNS_STAGE2.md.

Statistics: per-episode features; arm means are episode-pooled within the compared games (seeds pooled per game);
differences vs C0 use a game-paired bootstrap (resample games, same resample for both arms; conditional metrics
are ratio-of-sums inside each replicate). Training comparisons are paired too: every arm plays the same game
schedule for a given (seed, step). Per-seed differences are point estimates on that seed alone.

Notes on fields: in the dumps and eval files `valid` is verl-agent's *format* check (<think> and <action> tags
present, no CJK characters), not admissibility. An inadmissible or ineffective command is visible as the
environment answer "Nothing happens." (`noop`). h* is the exact full-information PDDL distance (an instrument the
agent never sees): exploration that is necessary under partial observability still counts as "no h* decrease".

PYTHONPATH=src python -m analysis.patterns
"""
from __future__ import annotations

import gzip
import json
import math
import os
import re
import sys
import time
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from fluxpo.alfworld_text import obj_type, parse_goal, visible_instances

REPO = Path(__file__).resolve().parents[2]
W = os.environ.get("FLUXPO_WORK", f"/data/user_data/{os.environ.get('USER', 'wendywu2')}/fluxpo_work")
OUT_JSON = REPO / "results/babel/patterns/stage2_patterns.json"
MD = REPO / "analysis/babel/PATTERNS_STAGE2.md"
FIGS = REPO / "analysis/babel/figs"

REF = "01_C0"
METHODS = ["04_E3C1", "11_E3C6l025", "09_E3C5c05", "13_GiGPOw1", "14_GiGPOw05", "02_E1C1"]
OTHERS = ["06_E3C2", "05_E3shufC1"]
ARMS = [REF] + METHODS + OTHERS
LABEL = {"base": "base (untrained)", "01_C0": "C0", "04_E3C1": "E3·C1", "11_E3C6l025": "E3·C6(.25)",
         "09_E3C5c05": "E3·C5(.5)", "13_GiGPOw1": "GiGPO(1)", "14_GiGPOw05": "GiGPO(.5)", "02_E1C1": "E1·C1",
         "06_E3C2": "E3·C2", "05_E3shufC1": "E3~shuffle·C1"}
SEEDS = (1, 2, 3)
EARLY, LATE = tuple(range(0, 10)), tuple(range(40, 50))
N_BOOT = int(os.environ.get("FX_PATTERNS_BOOT", 4000))
QUICK = os.environ.get("FX_PATTERNS_QUICK") == "1"     # dev only: a few training steps

TASKS = ["pick_and_place_simple", "look_at_obj_in_light", "pick_clean_then_place_in_recep",
         "pick_heat_then_place_in_recep", "pick_cool_then_place_in_recep", "pick_two_obj_and_place"]
TASK_SHORT = {"pick_and_place_simple": "simple", "look_at_obj_in_light": "look", "pick_clean_then_place_in_recep": "clean",
              "pick_heat_then_place_in_recep": "heat", "pick_cool_then_place_in_recep": "cool",
              "pick_two_obj_and_place": "two"}
PROC_VERB = {"pick_heat_then_place_in_recep": "heat", "pick_cool_then_place_in_recep": "cool",
             "pick_clean_then_place_in_recep": "clean"}

# ---------------------------------------------------------------- actions
_I = r"([a-z]+ \d+)"
ACT_RX = [
    ("go to", re.compile(rf"^go to {_I}$")),
    ("take", re.compile(rf"^take {_I} from {_I}$")),
    ("put", re.compile(rf"^(?:move|put) {_I} (?:to|in|on|in/on|into|onto) {_I}$")),
    ("open", re.compile(rf"^open {_I}$")),
    ("close", re.compile(rf"^close {_I}$")),
    ("examine", re.compile(rf"^examine {_I}$")),
    ("use", re.compile(rf"^use {_I}$")),
    ("heat", re.compile(rf"^heat {_I} with {_I}$")),
    ("cool", re.compile(rf"^cool {_I} with {_I}$")),
    ("clean", re.compile(rf"^clean {_I} with {_I}$")),
    ("look", re.compile(r"^look$")),
    ("inventory", re.compile(r"^inventory$")),
]
CATS = [c for c, _ in ACT_RX] + ["invalid"]
GROUP = {"go to": "navigate", "open": "search", "close": "search", "examine": "search", "look": "search",
         "inventory": "search", "take": "manipulate", "put": "manipulate", "heat": "process", "cool": "process",
         "clean": "process", "use": "process", "invalid": "invalid"}
GROUPS = ["navigate", "search", "manipulate", "process", "invalid"]
STAGES = ["not_seen", "seen_not_held", "not_held", "held_not_processed", "held_no_lamp", "ready_not_placed", "success"]
_THINK = re.compile(r"<think>(.*?)(?:</think>|<action>|$)", re.S)
_INTENT = re.compile(r"\b(?:i (?:will|should|need to|must|'ll)|let me|let's|next,? i|my next)\b")


def parse_action(a: str):
    a = (a or "").strip().lower()
    for cat, rx in ACT_RX:
        m = rx.match(a)
        if m:
            return cat, m.groups()
    return "invalid", ()


def _check_path(p: str) -> str:
    b = os.path.basename(p)
    if b.startswith("sealed_") or "primary_endpoint" in b or "/sealed_" in p:
        raise PermissionError(f"sealed file refused: {p}")
    return p


def _mean(x):
    x = [v for v in x if v is not None and not (isinstance(v, float) and math.isnan(v))]
    return float(np.mean(x)) if x else float("nan")


def _wb(word: str) -> re.Pattern:
    return re.compile(rf"\b{re.escape(word)}(?:s|es)?\b")


# ---------------------------------------------------------------- episode features
def episode_features(game, task, actions, noop, valid, hstar, sh, success, obs=None, raws=None):
    """Scalar behaviour features of one episode (NaN = undefined for this episode)."""
    nan = float("nan")
    T = len(actions)
    ttype = game.split("-")[0]
    goal = parse_goal(task)
    parsed = [parse_action(a) for a in actions]
    cats = [c for c, _ in parsed]
    h = np.array([nan if x is None else float(x) for x in hstar], dtype=float)
    f = dict(game=game, ttype=ttype, success=float(bool(success)), T=T, h0=h[0])
    cc = Counter(cats)
    for c in CATS:
        f["mix_" + c] = cc[c] / T if T else nan
    for g in GROUPS:
        f["grp_" + g] = sum(cc[c] for c in CATS if GROUP[c] == g) / T if T else nan
    noop = [bool(x) for x in noop]
    f["noop"] = _mean(noop)
    f["fmt_invalid"] = 1.0 - _mean([float(bool(v)) for v in valid]) if T else nan
    wf = [noop[i] for i, c in enumerate(cats) if c != "invalid"]
    f["noop_wellformed"] = _mean(wf)
    for c in ("go to", "take", "put", "open", "examine", "heat", "cool", "clean", "use"):
        idx = [noop[i] for i, cc_ in enumerate(cats) if cc_ == c]
        f["noopof_" + c] = _mean(idx)
    # repetition
    a_norm = [(a or "").strip().lower() for a in actions]
    f["repeat"] = _mean([a_norm[t] == a_norm[t - 1] for t in range(1, T)]) if T > 1 else nan
    run = best = 1 if T else 0
    for t in range(1, T):
        run = run + 1 if a_norm[t] == a_norm[t - 1] else 1
        best = max(best, run)
    f["max_run"] = float(best)
    # state revisits
    seen, nonew, ret = {sh[0]}, 0, 0
    for t in range(T):
        nx = sh[t + 1]
        if nx in seen:
            nonew += 1
            if nx != sh[t]:
                ret += 1
        seen.add(nx)
    f["no_new_state"] = nonew / T if T else nan
    f["return"] = ret / T if T else nan
    gseq = [args[0] for (c, args), n in zip(parsed, noop) if c == "go to" and not n]
    f["n_goto_eff"] = float(len(gseq))
    f["osc"] = (sum(gseq[i] == gseq[i - 2] != gseq[i - 1] for i in range(2, len(gseq))) / len(gseq)
                if len(gseq) >= 3 else nan)
    # h* (instrument)
    dh = h[1:] - h[:-1]
    ok = ~np.isnan(dh)
    n_ok = int(ok.sum())
    dec = (dh < 0) & ok
    f["wasted"] = 1.0 - dec.sum() / n_ok if n_ok else nan
    f["regress"] = float(((dh > 0) & ok).sum() / n_ok) if n_ok else nan
    if success and h[0] > 0:
        f["len_ratio"] = T / h[0]
        f["excess"] = T - h[0]
    else:
        f["len_ratio"] = f["excess"] = nan
    if not success and T:
        idx = np.where(dec)[0]
        f["last_progress_frac"] = (idx[-1] + 1) / T if len(idx) else 0.0
    else:
        f["last_progress_frac"] = nan
    # milestones from effective commands (not "Nothing happens")
    proc = PROC_VERB.get(ttype)
    look = ttype.startswith("look")
    t_hold = t_proc = t_place = t_lamp = None
    holding, held_inst, placed_inst = None, set(), set()
    drops = wrong_take = wrong_proc = retakes = lamp_any = 0
    for t, ((c, args), n) in enumerate(zip(parsed, noop)):
        if n or goal is None:
            continue
        if c == "take":
            if obj_type(args[0]) == goal.obj:
                if t_hold is None:
                    t_hold = t
                if args[0] in held_inst:
                    retakes += 1
                held_inst.add(args[0])
            else:
                wrong_take += 1
            holding = args[0]
        elif c == "put":
            if obj_type(args[0]) == goal.obj:
                if goal.recep and obj_type(args[1]) == goal.recep:
                    if t_place is None:
                        t_place = t
                    placed_inst.add(args[0])
                else:
                    drops += 1
            holding = None
        elif c in ("heat", "cool", "clean") and obj_type(args[0]) == goal.obj:
            if c == proc:
                if t_proc is None:
                    t_proc = t
            else:
                wrong_proc += 1
        elif c == "use" and goal.lamp and obj_type(args[0]) == goal.lamp:
            lamp_any += 1
            if holding is not None and obj_type(holding) == goal.obj and t_lamp is None:
                t_lamp = t
    held = t_hold is not None
    f["held"] = float(held)
    f["steps_to_hold"] = float(t_hold + 1) if held else nan
    f["processed"] = float(t_proc is not None) if proc else nan
    f["proc_given_hold"] = float(t_proc is not None) if (proc and held) else nan
    ready_t = (t_proc if proc else t_hold)
    ready = held and (not proc or t_proc is not None)
    f["finish_given_ready"] = (float((t_lamp is not None) if look else (t_place is not None)) if ready else nan)
    f["hold_to_proc"] = float(t_proc - t_hold) if (proc and held and t_proc is not None and t_proc > t_hold) else nan
    f["ready_to_end"] = float(T - 1 - ready_t) if (success and ready_t is not None) else nan
    f["drops"] = float(drops)
    f["wrong_take"] = float(wrong_take)
    f["wrong_proc"] = float(wrong_proc) if proc else nan
    f["retakes"] = float(retakes)
    f["lamp_any"] = float(lamp_any > 0) if look else nan
    f["placed_one_fail"] = float(len(placed_inst) >= 1) if (ttype.startswith("pick_two") and not success) else nan
    # canonical order hold -> (process) -> place; for look tasks either order of {hold, lamp} is optimal, so
    # in_order is undefined there and lamp_first records which order was used
    f["premature_place"] = float(t_place is not None and (t_proc is None or t_place < t_proc)) if proc else nan
    if success:
        if look:
            f["in_order"] = nan
            f["lamp_first"] = float(t_lamp is None)
            inord = True
        else:
            seq = [t_hold] + ([t_proc] if proc else []) + [t_place]
            inord = all(x is not None for x in seq) and all(seq[i] < seq[i + 1] for i in range(len(seq) - 1))
            f["in_order"] = float(inord)
            f["lamp_first"] = nan
        f["direct"] = float(inord and drops == 0 and wrong_take == 0 and retakes == 0)
    else:
        f["in_order"] = f["direct"] = f["lamp_first"] = nan
    # phase efficiency with h*
    f["search_eff"] = f["exec_eff"] = f["search_wasted"] = f["exec_wasted"] = nan
    if held:
        k = t_hold + 1
        if not (np.isnan(h[0]) or np.isnan(h[k])):
            f["search_eff"] = (h[0] - h[k]) / k
        seg = ok[:k]
        if seg.sum():
            f["search_wasted"] = 1.0 - dec[:k].sum() / seg.sum()
        if T - k > 0:
            if not (np.isnan(h[k]) or np.isnan(h[T])):
                f["exec_eff"] = (h[k] - h[T]) / (T - k)
            seg = ok[k:]
            if seg.sum():
                f["exec_wasted"] = 1.0 - dec[k:].sum() / seg.sum()
    # observation-based (eval only)
    located = None
    if obs is not None:
        t_loc = None
        if goal is not None:
            for kk, o in enumerate(obs):
                if any(obj_type(x) == goal.obj for x in visible_instances(o)):
                    t_loc = kk
                    break
        located = t_loc is not None or held
        f["located"] = float(located)
        f["steps_to_locate"] = float(t_loc) if t_loc is not None else nan
        f["locate_to_hold"] = float(t_hold + 1 - t_loc) if (held and t_loc is not None and t_hold + 1 >= t_loc) else nan
        f["seen_not_held"] = float(t_loc is not None and not held)
    if success:
        stage = "success"
    elif not held:
        stage = "not_held" if obs is None else ("seen_not_held" if located else "not_seen")
    elif proc and t_proc is None:
        stage = "held_not_processed"
    elif look:
        stage = "held_no_lamp"
    else:
        stage = "ready_not_placed"
    f["stage"] = stage
    # reasoning text (eval only; regex level)
    if raws is not None:
        tw, trunc, mo, mr, cp, ag, it = [], [], [], [], [], [], []
        ro = _wb(goal.obj) if goal else None
        tgt = (goal.recep or goal.lamp) if goal else None
        rr = _wb(tgt) if tgt else None
        for t, raw in enumerate(raws):
            r = (raw or "").lower()
            m = _THINK.search(r)
            th = m.group(1) if m else ""
            tw.append(len(th.split()))
            trunc.append(float("</think>" not in r or "<action>" not in r))
            mo.append(float(bool(ro and ro.search(th))))
            mr.append(float(bool(rr and rr.search(th))))
            copy = ("admissible" in th) or th.count("go to ") >= 4
            cp.append(float(copy))
            c, args = parsed[t]
            if c != "invalid" and not copy:
                key = obj_type(args[0]) if args else c
                ag.append(float(bool(_wb(key).search(th))))
            it.append(float(bool(_INTENT.search(th))))
        f["think_words"] = _mean(tw)
        f["think_trunc"] = _mean(trunc)
        f["think_obj"] = _mean(mo)
        f["think_recep"] = _mean(mr)
        f["think_copy_adm"] = _mean(cp)
        f["think_agree"] = _mean(ag)
        f["think_intent"] = _mean(it)
        f["think_words_last"] = float(tw[-1]) if tw else nan
    return f


def eval_noop(observations):
    return [str(o).strip().lower().startswith("nothing happens") for o in observations[1:]]


# ---------------------------------------------------------------- loading
def eval_path(split, arm, seed):
    if arm == "base":
        return _check_path(f"{W}/eval/{split}_q15_base_step0.jsonl")
    return _check_path(f"{W}/eval/{split}_s2_{arm}_s{seed}_step50.jsonl")


def iter_eval(path):
    with open(_check_path(path)) as fh:
        for line in fh:
            yield json.loads(line)


def load_eval_split(split):
    rows, cov = [], {}
    pairs = [("base", 0)] + [(a, s) for a in ARMS for s in SEEDS]
    for arm, seed in pairs:
        p = eval_path(split, arm, seed)
        if not os.path.exists(p) or os.path.getsize(p) == 0:
            cov[f"{arm}_s{seed}"] = "missing"
            continue
        n = 0
        for i, r in enumerate(iter_eval(p)):
            f = episode_features(r["game"], r["task"], r["actions"], eval_noop(r["observations"]), r["valid"],
                                 r["hstar"], r["state_hash"], r["success"], obs=r["observations"],
                                 raws=r["raw_responses"])
            f.update(arm=arm, seed=seed, line=i)
            rows.append(f)
            n += 1
        cov[f"{arm}_s{seed}"] = n
    return pd.DataFrame(rows), cov


def _adv_key(arm):
    return "adv_native" if arm.startswith(("13_", "14_")) else "adv"


def _load_run(args):
    """Features of every training episode of one run + advantage-by-category tallies per window."""
    arm, seed = args
    run = f"s2_{arm}_s{seed}"
    d = f"{W}/runs/{run}/fx/traj"
    rows, missing = [], []
    adv = {w: defaultdict(lambda: np.zeros(3)) for w in ("early", "late")}   # cat -> [sum centred adv, n, sum adv]
    absum = {w: np.zeros(2) for w in ("early", "late")}                      # [sum |adv|, n]
    steps = range(50) if not QUICK else (0, 1, 45, 46)
    for st in steps:
        p = f"{d}/step_{st:03d}.jsonl.gz"
        if not os.path.exists(p):
            missing.append(st)
            continue
        win = "early" if st in EARLY else ("late" if st in LATE else None)
        with gzip.open(p, "rt") as fh:
            for line in fh:
                r = json.loads(line)
                f = episode_features(r["game"], r["task"], r["actions"], r["noop"], r["valid"], r["hstar"],
                                     r["state_hash"], r["success"])
                f.update(arm=arm, seed=seed, step=st, group=r["group"])
                rows.append(f)
                if win is None:
                    continue
                a = r.get(_adv_key(arm)) or r.get("adv")
                if not a or any(x is None for x in a):
                    continue
                a = np.asarray(a, float)
                ca = a - a.mean()
                absum[win] += (np.abs(a).sum(), len(a))
                h = r["hstar"]
                for t, act in enumerate(r["actions"]):
                    c = parse_action(act)[0]
                    keys = [c, "noop" if r["noop"][t] else "effective"]
                    if h[t] is not None and h[t + 1] is not None:
                        keys.append("h_progress" if h[t + 1] < h[t] else ("h_regress" if h[t + 1] > h[t] else "h_flat"))
                    for k in keys:
                        adv[win][k] += (ca[t], 1, a[t])
    adv = {w: {k: v.tolist() for k, v in dd.items()} for w, dd in adv.items()}
    return run, rows, missing, adv, {w: v.tolist() for w, v in absum.items()}


def load_training():
    jobs = [(a, s) for a in ARMS for s in SEEDS if os.path.isdir(f"{W}/runs/s2_{a}_s{s}/fx/traj")]
    rows, cov, advtab = [], {}, {}
    nproc = max(1, min(len(jobs), (os.cpu_count() or 2)))
    with Pool(nproc) as pool:
        for run, rr, missing, adv, absum in pool.imap(_load_run, jobs):
            rows.extend(rr)
            cov[run] = dict(n_traj=len(rr), missing_steps=missing,
                            steps=sorted({x["step"] for x in rr}))
            advtab[run] = dict(adv=adv, absum=absum)
            print(f"  loaded {run}: {len(rr)} trajectories, missing steps {missing}", flush=True)
    return pd.DataFrame(rows), cov, advtab


# ---------------------------------------------------------------- statistics
_WCACHE: dict = {}


def _weights(G: int):
    if G not in _WCACHE:
        rng = np.random.default_rng(12345 + G)
        idx = rng.integers(0, G, size=(N_BOOT, G))
        Wt = np.zeros((N_BOOT, G))
        np.add.at(Wt, (np.repeat(np.arange(N_BOOT), G), idx.ravel()), 1.0)
        _WCACHE[G] = Wt
    return _WCACHE[G]


def _sums(d, col, games):
    g = d.groupby("game")[col].agg(["sum", "count"]).reindex(games).fillna(0.0)
    return g["sum"].to_numpy(float), g["count"].to_numpy(float)


def compare(df, col, arm, ref=REF, mask=None, seeds=None, min_n=1):
    """Game-paired bootstrap of mean(col | arm) - mean(col | ref) on the seeds both arms have."""
    d = df if mask is None else df[mask]
    d = d[d["arm"].isin([arm, ref]) & np.isfinite(d[col].astype(float))]
    sa = set(df.loc[df["arm"] == arm, "seed"]) & set(df.loc[df["arm"] == ref, "seed"])
    if seeds is not None:
        sa &= set(seeds)
    d = d[d["seed"].isin(sa)]
    da, dr = d[d["arm"] == arm], d[d["arm"] == ref]
    if len(da) < min_n or len(dr) < min_n:
        return None
    games = sorted(set(d["game"]))
    s_a, c_a = _sums(da, col, games)
    s_r, c_r = _sums(dr, col, games)
    ma, mr = s_a.sum() / c_a.sum(), s_r.sum() / c_r.sum()
    Wt = _weights(len(games))
    with np.errstate(invalid="ignore", divide="ignore"):
        bs = (Wt @ s_a) / (Wt @ c_a) - (Wt @ s_r) / (Wt @ c_r)
    lo, hi = np.nanpercentile(bs, [2.5, 97.5])
    per_seed = {}
    for s in sorted(sa):
        xa, xr = da.loc[da["seed"] == s, col], dr.loc[dr["seed"] == s, col]
        if len(xa) and len(xr):
            per_seed[int(s)] = float(xa.mean() - xr.mean())
    diff = float(ma - mr)
    clear = bool(lo > 0 or hi < 0)
    same_sign = len(per_seed) >= 2 and all(np.sign(v) == np.sign(diff) for v in per_seed.values())
    return dict(arm=arm, ref=ref, metric=col, ref_mean=float(mr), arm_mean=float(ma), diff=diff,
                ci95=[float(lo), float(hi)], per_seed=per_seed, n_games=len(games), n_ep_arm=int(len(da)),
                n_ep_ref=int(len(dr)), seeds=sorted(int(x) for x in sa), clear=clear,
                robust=bool(clear and same_sign and len(games) >= 20))


def did(df, col, arm, ref=REF, mask=None):
    """(arm - ref)_late - (arm - ref)_early with independent game bootstraps in the two windows."""
    out = {}
    for w, steps in (("early", EARLY), ("late", LATE)):
        m = df["step"].isin(steps)
        if mask is not None:
            m &= mask
        out[w] = compare(df, col, arm, ref, mask=m)
    if not out["early"] or not out["late"]:
        return None
    # recompute bootstrap distributions for the DiD interval
    def boots(window_steps):
        m = df["step"].isin(window_steps) & df["arm"].isin([arm, ref]) & np.isfinite(df[col].astype(float))
        if mask is not None:
            m &= mask
        d = df[m]
        games = sorted(set(d["game"]))
        s_a, c_a = _sums(d[d["arm"] == arm], col, games)
        s_r, c_r = _sums(d[d["arm"] == ref], col, games)
        Wt = _weights(len(games))
        with np.errstate(invalid="ignore", divide="ignore"):
            return (Wt @ s_a) / (Wt @ c_a) - (Wt @ s_r) / (Wt @ c_r)
    b_late, b_early = boots(LATE), boots(EARLY)
    rng = np.random.default_rng(7)
    b = b_late - b_early[rng.permutation(len(b_early))]
    lo, hi = np.nanpercentile(b, [2.5, 97.5])
    out["did"] = dict(diff=out["late"]["diff"] - out["early"]["diff"], ci95=[float(lo), float(hi)],
                      clear=bool(lo > 0 or hi < 0))
    return out


def arm_mean(df, col, arm, mask=None):
    d = df if mask is None else df[mask]
    x = d.loc[d["arm"] == arm, col].astype(float)
    x = x[np.isfinite(x)]
    per = {int(s): float(v) for s, v in d.loc[(d["arm"] == arm) & np.isfinite(d[col].astype(float))]
           .groupby("seed")[col].mean().items()}
    return dict(mean=float(x.mean()) if len(x) else None, n=int(len(x)), per_seed=per)


def present_arms(df):
    return [a for a in ARMS if (df["arm"] == a).any()]


# ---------------------------------------------------------------- families
F1_CATS = ["go to", "examine", "open", "close", "take", "put", "use", "heat", "cool", "clean", "look", "inventory",
           "invalid"]
F2_RATES = ["success", "held", "proc_given_hold", "finish_given_ready", "in_order", "direct", "lamp_first",
            "premature_place", "drops", "wrong_take", "wrong_proc", "retakes"]
F2_STEPS = ["steps_to_hold", "hold_to_proc", "ready_to_end"]
F3 = ["steps_to_hold", "steps_to_locate", "locate_to_hold", "seen_not_held", "len_ratio", "excess", "wasted",
      "search_eff", "exec_eff", "search_wasted", "exec_wasted"]
F4 = ["noop", "noop_wellformed", "no_new_state", "return", "osc", "repeat", "max_run", "fmt_invalid", "mix_invalid",
      "last_progress_frac"]
F5 = ["think_words", "think_trunc", "think_obj", "think_recep", "think_copy_adm", "think_agree", "think_intent"]
TRAIN_METRICS = ["success", "T", "held", "steps_to_hold", "proc_given_hold", "finish_given_ready", "len_ratio",
                 "wasted", "noop", "noop_wellformed", "no_new_state", "return", "osc", "repeat", "max_run",
                 "fmt_invalid", "mix_invalid", "drops", "wrong_take", "search_eff", "exec_eff"]


def _cmp_block(df, cols, arms, mask=None, masks_by=None):
    out = {}
    for col in cols:
        if col not in df.columns:
            continue
        out[col] = {}
        for a in arms:
            if a == REF:
                continue
            r = compare(df, col, a, mask=mask)
            if r:
                out[col][a] = r
    return out


def _means_block(df, cols, arms, mask=None):
    return {col: {a: arm_mean(df, col, a, mask) for a in arms} for col in cols if col in df.columns}


def family1(seen, train, advtab):
    arms = present_arms(seen)
    res = dict(seen={}, train={}, adv={})
    for sub, m in (("all", None), ("success", seen["success"] == 1), ("failed", seen["success"] == 0)):
        res["seen"][sub] = dict(means=_means_block(seen, ["mix_" + c for c in F1_CATS] + ["grp_" + g for g in GROUPS],
                                                   arms, m),
                                diffs=_cmp_block(seen, ["mix_" + c for c in F1_CATS], arms, m))
    tarms = present_arms(train)
    for sub, sm in (("all", None), ("success", train["success"] == 1), ("failed", train["success"] == 0)):
        blk = {}
        for w, steps in (("early", EARLY), ("late", LATE)):
            m = train["step"].isin(steps) if sm is None else train["step"].isin(steps) & sm
            blk[w] = _means_block(train, ["mix_" + c for c in F1_CATS], tarms, m)
        blk["did"] = {}
        for c in ["go to", "examine", "open", "take", "put", "invalid", "inventory", "look"]:
            blk["did"]["mix_" + c] = {a: did(train, "mix_" + c, a, mask=sm) for a in tarms if a != REF}
        res["train"][sub] = blk
    # advantage by action category (late window): mean within-trajectory-centred advantage / mean |adv|
    for arm in tarms:
        per_seed = {}
        for s in SEEDS:
            run = f"s2_{arm}_s{s}"
            if run not in advtab:
                continue
            t = advtab[run]
            out = {}
            for w in ("early", "late"):
                sa, na = t["absum"][w]
                if not na:
                    continue
                scale = sa / na
                out[w] = {k: dict(centred=v[0] / v[1] / scale if v[1] else None, raw=v[2] / v[1] / scale if v[1] else None,
                                  n=int(v[1])) for k, v in t["adv"][w].items()}
            per_seed[s] = out
        res["adv"][arm] = per_seed
    return res


def family2(seen, probe, train):
    arms = present_arms(seen)
    res = dict(seen=dict(stage_dist={}, means=_means_block(seen, F2_RATES + F2_STEPS, arms),
                         diffs=_cmp_block(seen, F2_RATES, arms),
                         steps_success=_cmp_block(seen, F2_STEPS, arms, seen["success"] == 1),
                         steps_success_means=_means_block(seen, F2_STEPS, arms, seen["success"] == 1)))
    for a in arms:
        d = seen[seen["arm"] == a]
        res["seen"]["stage_dist"][a] = {s: float((d["stage"] == s).mean()) for s in STAGES}
    # stage shares as 0/1 columns -> paired diffs
    for s in STAGES:
        seen["st_" + s] = (seen["stage"] == s).astype(float)
        probe["st_" + s] = (probe["stage"] == s).astype(float)
        train["st_" + s] = (train["stage"] == s).astype(float)
    res["seen"]["stage_diffs"] = _cmp_block(seen, ["st_" + s for s in ("not_seen", "seen_not_held",
                                                                        "held_not_processed", "held_no_lamp",
                                                                        "ready_not_placed")], arms)
    res["probe"] = dict(diffs=_cmp_block(probe, F2_RATES[:4] + ["drops", "wrong_take"], present_arms(probe)))
    tarms = present_arms(train)
    res["train"] = {w: _means_block(train, F2_RATES + F2_STEPS + ["st_not_held", "st_held_not_processed",
                                                                 "st_held_no_lamp", "st_ready_not_placed"],
                                    tarms, train["step"].isin(st)) for w, st in (("early", EARLY), ("late", LATE))}
    res["train"]["did"] = {c: {a: did(train, c, a) for a in tarms if a != REF}
                           for c in ["held", "proc_given_hold", "finish_given_ready", "wrong_take", "drops"]}
    return res


def family3(seen, probe, train):
    arms = present_arms(seen)
    succ = seen["success"] == 1
    res = dict(seen=dict(all=dict(means=_means_block(seen, F3, arms), diffs=_cmp_block(seen, F3, arms)),
                         success=dict(means=_means_block(seen, F3, arms, succ), diffs=_cmp_block(seen, F3, arms, succ))))
    res["probe"] = dict(all=_cmp_block(probe, ["steps_to_hold", "wasted", "seen_not_held"], present_arms(probe)),
                        success=_cmp_block(probe, ["len_ratio", "wasted"], present_arms(probe), probe["success"] == 1))
    tarms = present_arms(train)
    res["train"] = {w: _means_block(train, ["steps_to_hold", "len_ratio", "wasted", "search_eff", "exec_eff"], tarms,
                                    train["step"].isin(st)) for w, st in (("early", EARLY), ("late", LATE))}
    res["train"]["did"] = {c: {a: did(train, c, a, mask=m) for a in tarms if a != REF}
                           for c, m in (("steps_to_hold", None), ("len_ratio", None),
                                        ("wasted", train["success"] == 1), ("search_eff", None))}
    return res


def family4(seen, probe, train):
    arms = present_arms(seen)
    res = dict(seen=dict(all=dict(means=_means_block(seen, F4, arms), diffs=_cmp_block(seen, F4, arms)),
                         success=dict(means=_means_block(seen, F4, arms, seen["success"] == 1),
                                      diffs=_cmp_block(seen, F4, arms, seen["success"] == 1)),
                         failed=dict(means=_means_block(seen, F4, arms, seen["success"] == 0),
                                     diffs=_cmp_block(seen, F4, arms, seen["success"] == 0))),
               noop_by_cat=_means_block(seen, ["noopof_" + c for c in ("go to", "take", "put", "open", "examine",
                                                                        "heat", "cool", "clean", "use")], arms))
    res["probe"] = _cmp_block(probe, ["noop", "no_new_state", "osc", "repeat", "fmt_invalid"], present_arms(probe))
    tarms = present_arms(train)
    res["train"] = {w: _means_block(train, F4, tarms, train["step"].isin(st)) for w, st in (("early", EARLY), ("late", LATE))}
    res["train"]["did"] = {c: {a: did(train, c, a) for a in tarms if a != REF}
                           for c in ["noop", "no_new_state", "return", "osc", "repeat", "fmt_invalid"]}
    return res


def family5(seen):
    arms = present_arms(seen)
    return dict(all=dict(means=_means_block(seen, F5, arms), diffs=_cmp_block(seen, F5, arms)),
                success=dict(means=_means_block(seen, F5, arms, seen["success"] == 1)),
                failed=dict(means=_means_block(seen, F5, arms, seen["success"] == 0)))


PAIR_FEATS = ["T", "held", "located", "seen_not_held", "steps_to_locate", "steps_to_hold", "locate_to_hold", "noop",
              "no_new_state", "osc", "repeat", "fmt_invalid", "wrong_take", "drops", "wrong_proc", "examine_share",
              "goto_share", "think_words", "think_obj"]


def family6(seen):
    seen = seen.copy()
    seen["examine_share"] = seen["mix_examine"]
    seen["goto_share"] = seen["mix_go to"]
    gs = seen.groupby(["arm", "game"])["success"].mean()
    res = {}
    for a in METHODS + OTHERS:
        if not (seen["arm"] == a).any():
            continue
        sa = set(seen.loc[seen["arm"] == a, "seed"]) & set(seen.loc[seen["arm"] == REF, "seed"])
        d = seen[seen["seed"].isin(sa)]
        g = d.groupby(["arm", "game"])["success"].mean()
        ga, gr = g.loc[a], g.loc[REF]
        common = sorted(set(ga.index) & set(gr.index))
        win = [x for x in common if ga[x] >= 0.5 and gr[x] == 0]
        lose = [x for x in common if gr[x] >= 0.5 and ga[x] == 0]
        blk = dict(n_games=len(common), seeds=sorted(int(x) for x in sa))
        for name, games, w_arm, l_arm in (("method_wins", win, a, REF), ("c0_wins", lose, REF, a)):
            dw = d[(d["arm"] == w_arm) & d["game"].isin(games)]
            dl = d[(d["arm"] == l_arm) & d["game"].isin(games)]
            b = dict(n=len(games), games=games, tasks=dict(Counter(x.split("-")[0] for x in games)),
                     winner_success=float(dw["success"].mean()) if len(dw) else None,
                     loser_stage=dict(Counter(dl["stage"])) if len(dl) else {},
                     winner_stage=dict(Counter(dw["stage"])) if len(dw) else {})
            feats = {}
            for c in PAIR_FEATS:
                feats[c] = dict(winner_all=_mean(dw[c].tolist()), loser_all=_mean(dl[c].tolist()),
                                winner_success=_mean(dw.loc[dw["success"] == 1, c].tolist()),
                                loser_failed=_mean(dl.loc[dl["success"] == 0, c].tolist()))
            b["features"] = feats
            blk[name] = b
        res[a] = blk
    # pooled over the six methods (a game counted once per method)
    pooled = {}
    for name in ("method_wins", "c0_wins"):
        st_l, st_w, feats = Counter(), Counter(), defaultdict(lambda: defaultdict(list))
        n = 0
        for a in METHODS:
            if a not in res:
                continue
            b = res[a][name]
            n += b["n"]
            st_l.update(b["loser_stage"])
            st_w.update(b["winner_stage"])
            for c, v in b["features"].items():
                for k, x in v.items():
                    if x is not None and not math.isnan(x):
                        feats[c][k].append((x, b["n"]))
        pooled[name] = dict(n_game_method_pairs=n, loser_stage=dict(st_l), winner_stage=dict(st_w),
                            features={c: {k: (float(np.average([x for x, _ in v], weights=[w for _, w in v]))
                                              if sum(w for _, w in v) else None) for k, v in kv.items()}
                                      for c, kv in feats.items()})
    res["pooled_methods"] = pooled
    return res


F7 = ["success", "held", "steps_to_hold", "proc_given_hold", "finish_given_ready", "seen_not_held", "noop",
      "no_new_state", "osc", "len_ratio", "st_ready_not_placed", "st_held_not_processed", "st_seen_not_held",
      "st_not_seen"]


def family7(seen, probe):
    out = {}
    for t in TASKS:
        mt = seen["ttype"] == t
        blk = dict(n_games=int(seen.loc[mt & (seen["arm"] == REF), "game"].nunique()))
        cmp_ = {}
        for c in F7:
            m = mt & (seen["success"] == 1) if c == "len_ratio" else mt
            cmp_[c] = {a: compare(seen, c, a, mask=m) for a in METHODS + OTHERS if (seen["arm"] == a).any()}
        blk["diffs"] = cmp_
        blk["means"] = _means_block(seen, F7, present_arms(seen), mt)
        mp = probe["ttype"] == t
        blk["probe_success"] = {a: compare(probe, "success", a, mask=mp) for a in METHODS + OTHERS
                                if (probe["arm"] == a).any()}
        out[t] = blk
    return out


# ---------------------------------------------------------------- training curves (figures)
def train_curves(train, cols=("noop", "success", "steps_to_hold", "no_new_state", "fmt_invalid", "held", "osc",
                               "wrong_take")):
    out = {}
    train = train.copy()
    train["bin"] = train["step"] // 5 * 5
    for c in cols:
        out[c] = {}
        for a in present_arms(train):
            d = train[train["arm"] == a]
            per_seed = d.groupby(["seed", "bin"])[c].mean().unstack(0)
            out[c][a] = {int(b): float(v) for b, v in per_seed.mean(1).items()}
    return out


# ---------------------------------------------------------------- driver
def coverage_summary(seen_cov, probe_cov, train_cov):
    miss = dict(seen=[k for k, v in seen_cov.items() if v == "missing"],
                probe=[k for k, v in probe_cov.items() if v == "missing"],
                train_missing_steps={k: v["missing_steps"] for k, v in train_cov.items() if v["missing_steps"]},
                train_runs_absent=[f"s2_{a}_s{s}" for a in ARMS for s in SEEDS if f"s2_{a}_s{s}" not in train_cov])
    return miss


def load_all():
    """Per-episode frames. FX_PATTERNS_CACHE=<dir> (optional, dev) stores/reuses them as pickles."""
    cache = os.environ.get("FX_PATTERNS_CACHE")
    if cache and os.path.exists(f"{cache}/frames.pkl"):
        print(f"using cached frames in {cache}", flush=True)
        return pd.read_pickle(f"{cache}/frames.pkl")
    t0 = time.time()
    print("loading valid_seen ...", flush=True)
    seen, seen_cov = load_eval_split("seen")
    print(f"  {len(seen)} episodes ({time.time() - t0:.0f}s)", flush=True)
    print("loading train-probe ...", flush=True)
    probe, probe_cov = load_eval_split("probe")
    print(f"  {len(probe)} episodes ({time.time() - t0:.0f}s)", flush=True)
    print("loading training dumps ...", flush=True)
    train, train_cov, advtab = load_training()
    print(f"  {len(train)} trajectories ({time.time() - t0:.0f}s)", flush=True)
    out = (seen, probe, train, dict(seen=seen_cov, probe=probe_cov, train=train_cov), advtab)
    if cache:
        os.makedirs(cache, exist_ok=True)
        pd.to_pickle(out, f"{cache}/frames.pkl")
    return out


def compute():
    t0 = time.time()
    seen, probe, train, cov, advtab = load_all()
    res = dict(meta=dict(
        generated_by="PYTHONPATH=src python -m analysis.patterns", n_boot=N_BOOT, ref=REF, methods=METHODS,
        others=OTHERS, labels=LABEL, early_steps=list(EARLY), late_steps=list(LATE), quick=QUICK,
        coverage=cov, missing=coverage_summary(cov["seen"], cov["probe"], cov["train"]),
        n_episodes=dict(seen=int(len(seen)), probe=int(len(probe)), train=int(len(train))),
        sanity=sanity(seen, probe, train)))
    res["success"] = dict(seen={a: arm_mean(seen, "success", a) for a in ["base"] + present_arms(seen)},
                          probe={a: arm_mean(probe, "success", a) for a in ["base"] + present_arms(probe)},
                          train_late={a: arm_mean(train, "success", a, train["step"].isin(LATE))
                                      for a in present_arms(train)},
                          seen_diffs={a: compare(seen, "success", a) for a in METHODS + OTHERS},
                          probe_diffs={a: compare(probe, "success", a) for a in METHODS + OTHERS
                                       if (probe["arm"] == a).any()})
    print("family 1 ...", flush=True)
    res["f1_action_mix"] = family1(seen, train, advtab)
    print("family 2 ...", flush=True)
    res["f2_subgoals"] = family2(seen, probe, train)
    print("family 3 ...", flush=True)
    res["f3_search"] = family3(seen, probe, train)
    print("family 4 ...", flush=True)
    res["f4_loops"] = family4(seen, probe, train)
    print("family 5 ...", flush=True)
    res["f5_reasoning"] = family5(seen)
    print("family 6 ...", flush=True)
    res["f6_paired_games"] = family6(seen)
    print("family 7 ...", flush=True)
    res["f7_task_types"] = family7(seen, probe)
    res["train_late_cmp"] = _cmp_block(train, TRAIN_METRICS, present_arms(train), train["step"].isin(LATE))
    res["train_late_cmp_success"] = _cmp_block(train, ["len_ratio", "wasted", "noop", "no_new_state", "T"],
                                               present_arms(train), train["step"].isin(LATE) & (train["success"] == 1))
    res["train_curves"] = train_curves(train)
    print(f"computed ({time.time() - t0:.0f}s)", flush=True)
    return res, seen, probe, train


def sanity(seen, probe, train):
    s = {}
    for name, df in (("seen", seen), ("probe", probe), ("train", train)):
        succ = df[df["success"] == 1]
        s[name] = dict(
            success_with_hold=float(succ["held"].mean()) if len(succ) else None,
            success_in_order_defined=float(succ["in_order"].notna().mean()) if len(succ) else None,
            goal_parse_fail=float(df["stage"].isna().mean()),
            hstar_missing_episodes=float(df["h0"].isna().mean()),
        )
        if "located" in df:
            s[name]["success_located"] = float(succ["located"].mean()) if len(succ) else None
    return s


def _jsonable(o):
    if isinstance(o, dict):
        return {str(k): _jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_jsonable(v) for v in o]
    if isinstance(o, (np.floating, float)):
        return None if (o is None or math.isnan(o) or math.isinf(o)) else round(float(o), 6)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def main():
    res, seen, probe, train = compute()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_JSON, "w") as fh:
        json.dump(_jsonable(res), fh, indent=1)
    print(f"wrote {OUT_JSON}")


if __name__ == "__main__":
    main()
