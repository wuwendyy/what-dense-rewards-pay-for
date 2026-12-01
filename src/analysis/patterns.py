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

import os

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):   # small mat-vecs: threads only hurt
    os.environ.setdefault(_v, "1")

import gzip
import json
import math
import re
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
# Run names are PREFIX + arm + _s<seed>; a single arm may override the prefix, which is how a Stage 5
# comparison reuses Stage 2's C0 runs as its reference without re-running them (PREREG_v2 §2).
PREFIX = "s2_"
ARM_PREFIX: dict[str, str] = {}
STEP = 50                                    # the eval checkpoint both Stage 2 and Stage 5 wave 2 end on


def run_name(arm, seed):
    return f"{ARM_PREFIX.get(arm, PREFIX)}{arm}_s{seed}"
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
    # go-to oscillation A->B->A. osc_any counts every return to the location visited two moves earlier (this
    # includes purposeful fetch-and-return trips); osc counts only idle ones, where nothing effective other than
    # examine/look/inventory happened at B.
    visits = []                                   # [location, did_something_there]
    for (c, args), n in zip(parsed, noop):
        if n:
            continue
        if c == "go to":
            visits.append([args[0], False])
        elif c in ("take", "put", "open", "close", "heat", "cool", "clean", "use") and visits:
            visits[-1][1] = True
    gseq = [v[0] for v in visits]
    f["n_goto_eff"] = float(len(gseq))
    f["osc_any"] = (sum(gseq[i] == gseq[i - 2] != gseq[i - 1] for i in range(2, len(gseq))) / len(gseq)
                    if len(gseq) >= 3 else nan)
    f["osc"] = (sum(gseq[i] == gseq[i - 2] != gseq[i - 1] and not visits[i - 1][1] for i in range(2, len(gseq)))
                / len(gseq) if len(gseq) >= 3 else nan)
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
    return _check_path(f"{W}/eval/{split}_{run_name(arm, seed)}_step{STEP}.jsonl")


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
    run = run_name(arm, seed)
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
    jobs = [(a, s) for a in ARMS for s in SEEDS if os.path.isdir(f"{W}/runs/{run_name(a, s)}/fx/traj")]
    rows, cov, advtab = [], {}, {}
    nproc = max(1, min(len(jobs), len(os.sched_getaffinity(0))))      # CPUs actually allocated to this process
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


def _slice(df, col, arms, mask=None):
    """Minimal-column view: rows of the given arms (and mask) with a finite value of col."""
    m = df["arm"].isin(arms)
    if mask is not None:
        m &= mask
    d = df.loc[m, ["arm", "seed", "gid", col]]
    return d[np.isfinite(d[col].to_numpy(float))]


def _boot_diff(d, col, arm, ref):
    games, inv = np.unique(d["gid"].to_numpy(), return_inverse=True)
    G = len(games)
    v = d[col].to_numpy(float)
    arms = d["arm"].to_numpy()
    ia, ir = arms == arm, arms == ref
    s_a, c_a = np.bincount(inv[ia], weights=v[ia], minlength=G), np.bincount(inv[ia], minlength=G).astype(float)
    s_r, c_r = np.bincount(inv[ir], weights=v[ir], minlength=G), np.bincount(inv[ir], minlength=G).astype(float)
    P = _weights(G) @ np.stack([s_a, c_a, s_r, c_r], axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        bs = P[:, 0] / P[:, 1] - P[:, 2] / P[:, 3]
    return games, s_a, c_a, s_r, c_r, bs


def compare(df, col, arm, ref=REF, mask=None, seeds=None, min_n=1, with_boot=False):
    """Game-paired bootstrap of mean(col | arm) - mean(col | ref) on the seeds both arms have."""
    d = _slice(df, col, [arm, ref], mask)
    sa = set(df.loc[df["arm"] == arm, "seed"]) & set(df.loc[df["arm"] == ref, "seed"])
    if seeds is not None:
        sa &= set(seeds)
    d = d[d["seed"].isin(sa)]
    da, dr = d[d["arm"] == arm], d[d["arm"] == ref]
    if len(da) < min_n or len(dr) < min_n:
        return (None, None) if with_boot else None
    games, s_a, c_a, s_r, c_r, bs = _boot_diff(d, col, arm, ref)
    ma, mr = s_a.sum() / c_a.sum(), s_r.sum() / c_r.sum()
    lo, hi = np.nanpercentile(bs, [2.5, 97.5])
    per_seed = {}
    for s in sorted(sa):
        xa, xr = da.loc[da["seed"] == s, col], dr.loc[dr["seed"] == s, col]
        if len(xa) and len(xr):
            per_seed[int(s)] = float(xa.mean() - xr.mean())
    diff = float(ma - mr)
    clear = bool(lo > 0 or hi < 0)
    same_sign = len(per_seed) >= 2 and all(np.sign(v) == np.sign(diff) for v in per_seed.values())
    r = dict(arm=arm, ref=ref, metric=col, ref_mean=float(mr), arm_mean=float(ma), diff=diff,
             ci95=[float(lo), float(hi)], per_seed=per_seed, n_games=len(games), n_ep_arm=int(len(da)),
             n_ep_ref=int(len(dr)), seeds=sorted(int(x) for x in sa), clear=clear,
             robust=bool(clear and same_sign and len(games) >= 20))
    return (r, bs) if with_boot else r


def did(df, col, arm, ref=REF, mask=None):
    """(arm - ref)_late - (arm - ref)_early with independent game bootstraps in the two windows."""
    out, boots = {}, {}
    for w, steps in (("early", EARLY), ("late", LATE)):
        m = df["step"].isin(steps)
        if mask is not None:
            m &= mask
        out[w], boots[w] = compare(df, col, arm, ref, mask=m, with_boot=True)
        if out[w] is None:
            return None
    rng = np.random.default_rng(7)
    b = boots["late"] - boots["early"][rng.permutation(len(boots["early"]))]
    lo, hi = np.nanpercentile(b, [2.5, 97.5])
    out["did"] = dict(diff=out["late"]["diff"] - out["early"]["diff"], ci95=[float(lo), float(hi)],
                      clear=bool(lo > 0 or hi < 0))
    return out


def arm_mean(df, col, arm, mask=None):
    d = _slice(df, col, [arm], mask)
    per = {int(s): float(v) for s, v in d.groupby("seed")[col].mean().items()}
    return dict(mean=float(d[col].mean()) if len(d) else None, n=int(len(d)), per_seed=per)


def present_arms(df):
    """Arms present in a frame; the untrained base (eval splits only) first, as a descriptive reference."""
    return [a for a in ["base"] + ARMS if (df["arm"] == a).any()]


# ---------------------------------------------------------------- families
F1_CATS = ["go to", "examine", "open", "close", "take", "put", "use", "heat", "cool", "clean", "look", "inventory",
           "invalid"]
F2_RATES = ["success", "held", "proc_given_hold", "finish_given_ready", "in_order", "direct", "lamp_first",
            "premature_place", "drops_given_hold", "wrong_take", "wrong_proc", "retakes_given_hold"]
F2_STEPS = ["steps_to_hold", "hold_to_proc", "ready_to_end"]
F3 = ["steps_to_hold", "steps_to_locate", "locate_to_hold", "seen_not_held", "len_ratio", "excess", "wasted",
      "search_eff", "exec_eff", "search_wasted", "exec_wasted"]
F4 = ["noop", "noop_wellformed", "no_new_state", "return", "osc", "osc_any", "repeat", "max_run", "fmt_invalid",
      "mix_invalid", "last_progress_frac"]
F5 = ["think_words", "think_trunc", "think_obj", "think_recep", "think_copy_adm", "think_agree", "think_intent"]
TRAIN_METRICS = ["success", "T", "held", "steps_to_hold", "proc_given_hold", "finish_given_ready", "len_ratio",
                 "wasted", "noop", "noop_wellformed", "no_new_state", "return", "osc", "osc_any", "repeat", "max_run",
                 "fmt_invalid", "mix_invalid", "drops", "wrong_take", "search_eff", "exec_eff"]


def _cmp_block(df, cols, arms, mask=None):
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
        if sub == "all":
            blk["did"] = {"mix_" + c: {a: did(train, "mix_" + c, a) for a in tarms if a != REF}
                          for c in ["go to", "examine", "open", "take", "put", "invalid"]}
        res["train"][sub] = blk
    # advantage by action category (late window): mean within-trajectory-centred advantage / mean |adv|
    for arm in tarms:
        per_seed = {}
        for s in SEEDS:
            run = run_name(arm, s)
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
    res["probe"] = dict(diffs=_cmp_block(probe, F2_RATES[:4] + ["wrong_take", "retakes_given_hold"], present_arms(probe)))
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
                           for c in ["noop", "no_new_state", "return", "osc", "osc_any", "repeat", "fmt_invalid",
                                     "mix_invalid"]}
    return res


def family5(seen):
    arms = present_arms(seen)
    return dict(all=dict(means=_means_block(seen, F5, arms), diffs=_cmp_block(seen, F5, arms)),
                success=dict(means=_means_block(seen, F5, arms, seen["success"] == 1)),
                failed=dict(means=_means_block(seen, F5, arms, seen["success"] == 0)))


PAIR_FEATS = ["T", "held", "located", "seen_not_held", "steps_to_locate", "steps_to_hold", "locate_to_hold", "noop",
              "no_new_state", "osc", "repeat", "fmt_invalid", "wrong_take", "drops", "wrong_proc", "examine_share",
              "goto_share", "think_words", "think_obj"]


def _pairs(seen, arm_w, arm_l, seeds):
    """(seed, game) units where arm_w's seed-s model solves >= 2 of its 4 attempts and arm_l's seed-s model 0 of 4."""
    g = seen[seen["seed"].isin(seeds)].groupby(["arm", "seed", "game"])["success"].mean()
    out = []
    for sd in sorted(seeds):
        gw, gl = g.loc[arm_w, sd], g.loc[arm_l, sd]
        out += [(int(sd), x) for x in sorted(set(gw.index) & set(gl.index)) if gw[x] >= 0.5 and gl[x] == 0]
    return out


def _sel(seen, arm, pairs):
    if not pairs:
        return seen.iloc[0:0]
    key = pd.MultiIndex.from_tuples(pairs, names=["seed", "game"])
    d = seen[seen["arm"] == arm]
    return d[pd.MultiIndex.from_arrays([d["seed"], d["game"]]).isin(key)]


def _pair_summary(dw, dl, pairs):
    n_l = max(1, len(dl))
    b = dict(n_pairs=len(pairs), n_games=len({g for _, g in pairs}), pairs=[list(p) for p in pairs],
             tasks=dict(Counter(g.split("-")[0] for _, g in pairs)),
             winner_success=float(dw["success"].mean()) if len(dw) else None,
             loser_stage={k: v / n_l for k, v in Counter(dl["stage"]).items()},
             winner_stage={k: v / max(1, len(dw)) for k, v in Counter(dw["stage"]).items()})
    b["features"] = {c: dict(winner_all=_mean(dw[c].tolist()), loser_all=_mean(dl[c].tolist()),
                             winner_success=_mean(dw.loc[dw["success"] == 1, c].tolist()),
                             loser_failed=_mean(dl.loc[dl["success"] == 0, c].tolist()))
                     for c in PAIR_FEATS}
    return b


def family6(seen):
    """Seed-matched paired games on valid_seen: the method's seed-s model solves a game in >= 2 of 4 attempts while
    C0's seed-s model fails all 4 (and the reverse). Pooling seeds first leaves no game with C0 at 0/12 and a
    method at >= 6/12, so the unit is (seed, game)."""
    seen = seen.copy()
    seen["examine_share"] = seen["mix_examine"]
    seen["goto_share"] = seen["mix_go to"]
    res, allw, alll, allp = {}, defaultdict(list), defaultdict(list), defaultdict(list)
    g = seen.groupby(["arm", "game"])["success"].mean()
    for a in METHODS + OTHERS:
        if not (seen["arm"] == a).any():
            continue
        sa = sorted(set(seen.loc[seen["arm"] == a, "seed"]) & set(seen.loc[seen["arm"] == REF, "seed"]))
        blk = dict(seeds=[int(x) for x in sa],
                   strict_pooled_games=int(sum(1 for x in g.loc[a].index if g.loc[a][x] >= .5 and g.loc[REF][x] == 0)))
        for name, w_arm, l_arm in (("method_wins", a, REF), ("c0_wins", REF, a)):
            pairs = _pairs(seen, w_arm, l_arm, sa)
            dw, dl = _sel(seen, w_arm, pairs), _sel(seen, l_arm, pairs)
            blk[name] = _pair_summary(dw, dl, pairs)
            if a in METHODS:
                allw[name].append(dw)
                alll[name].append(dl)
                allp[name] += pairs
        res[a] = blk
    # D59: pool only over the methods that actually have paired games. With no method present at all -
    # which PREREG_v2 §6a explicitly allows, since an arm can lose every seed - pd.concat raised
    # "No objects to concatenate" and took the whole pattern analysis down with it.
    pooled = {}
    for name in ("method_wins", "c0_wins"):
        if allw[name] and alll[name]:
            pooled[name] = _pair_summary(pd.concat(allw[name]), pd.concat(alll[name]), allp[name])
            pooled[name].pop("pairs", None)
        else:
            pooled[name] = dict(n_pairs=0, note="no method arm had paired games; nothing to pool")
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
                               "wrong_take", "mix_examine", "mix_take")):
    out = {}
    train = train.copy()
    train["bin"] = train["step"] // 5 * 5
    for c in cols:
        out[c] = {}
        for a in present_arms(train):
            d = train[train["arm"] == a]
            per_seed = d.groupby(["seed", "bin"])[c].mean().unstack(0)
            out[c][a] = {int(b): float(v) for b, v in per_seed.mean(axis=1).items()}
    return out


# ---------------------------------------------------------------- driver
def coverage_summary(seen_cov, probe_cov, train_cov):
    miss = dict(seen=[k for k, v in seen_cov.items() if v == "missing"],
                probe=[k for k, v in probe_cov.items() if v == "missing"],
                train_missing_steps={k: v["missing_steps"] for k, v in train_cov.items() if v["missing_steps"]},
                train_runs_absent=[run_name(a, s) for a in ARMS for s in SEEDS if run_name(a, s) not in train_cov])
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
    for df in (seen, probe, train):
        df["arm"] = df["arm"].astype(str)
        df["gid"] = pd.factorize(df["game"])[0]
        held = df["held"] == 1
        df["retakes_given_hold"] = df["retakes"].where(held)     # per episode that ever held the target
        df["drops_given_hold"] = df["drops"].where(held)
    res = dict(meta=dict(
        generated_by="PYTHONPATH=src python -m analysis.patterns", n_boot=N_BOOT, ref=REF, methods=METHODS,
        others=OTHERS, labels=LABEL, early_steps=list(EARLY), late_steps=list(LATE), quick=QUICK,
        coverage=cov, missing=coverage_summary(cov["seen"], cov["probe"], cov["train"]),
        n_episodes=dict(seen=int(len(seen)), probe=int(len(probe)), train=int(len(train))),
        sanity=sanity(seen, probe, train)))
    res["success"] = dict(seen={a: arm_mean(seen, "success", a) for a in present_arms(seen)},
                          probe={a: arm_mean(probe, "success", a) for a in present_arms(probe)},
                          train_late={a: arm_mean(train, "success", a, train["step"].isin(LATE))
                                      for a in present_arms(train)},
                          seen_diffs={a: compare(seen, "success", a) for a in METHODS + OTHERS},
                          probe_diffs={a: compare(probe, "success", a) for a in METHODS + OTHERS
                                       if (probe["arm"] == a).any()})
    curves_src = train
    train = train[train["step"].isin(EARLY + LATE)].reset_index(drop=True)   # windows used by every comparison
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
    res["train_curves"] = train_curves(curves_src)
    print("casebook ...", flush=True)
    res["casebook"] = build_casebook(seen, res["f6_paired_games"])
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


# ---------------------------------------------------------------- figures (Okabe-Ito; one axis per chart)
OKABE = {"black": "#000000", "orange": "#E69F00", "sky": "#56B4E9", "green": "#009E73", "yellow": "#F0E442",
         "blue": "#0072B2", "vermillion": "#D55E00", "purple": "#CC79A7", "grey": "#999999"}
ARM_COLOR = {"01_C0": OKABE["black"], "04_E3C1": OKABE["blue"], "11_E3C6l025": OKABE["vermillion"],
             "09_E3C5c05": OKABE["orange"], "13_GiGPOw1": OKABE["green"], "14_GiGPOw05": OKABE["purple"],
             "02_E1C1": OKABE["sky"], "06_E3C2": OKABE["yellow"], "05_E3shufC1": OKABE["grey"], "base": OKABE["grey"]}
ARM_MARKER = {"01_C0": "o", "04_E3C1": "s", "11_E3C6l025": "D", "09_E3C5c05": "^", "13_GiGPOw1": "v",
              "14_GiGPOw05": "P", "02_E1C1": "X", "06_E3C2": "<", "05_E3shufC1": ">"}


def _style(ax):
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color("#888888")
        ax.spines[sp].set_linewidth(0.6)
    ax.tick_params(colors="#333333", width=0.6)
    ax.grid(axis="both", color="#e6e6e6", linewidth=0.6)
    ax.set_axisbelow(True)


def fig_train_curve(res, metric, ylabel, fname, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cur = res["train_curves"][metric]
    fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=150)
    ends = []
    for a in [REF] + METHODS:
        if a not in cur:
            continue
        d = {int(k): v for k, v in cur[a].items()}   # JSON keys are strings
        xs = sorted(d)
        ys = [d[x] for x in xs]
        xs_c = [x + 2 for x in xs]       # bin centre
        ax.plot(xs_c, ys, color=ARM_COLOR[a], lw=2 if a == REF else 1.6, marker=ARM_MARKER[a], ms=5,
                label=LABEL[a], zorder=3 if a == REF else 2)
        ends.append((ys[-1], a, xs_c[-1]))
    # direct labels at the line ends, nudged apart
    ends.sort()
    lo, hi = ax.get_ylim()
    gap = (hi - lo) * 0.045
    placed = []
    for y, a, x in ends:
        yy = y if not placed else max(y, placed[-1] + gap)
        placed.append(yy)
        ax.annotate(LABEL[a], (x, y), xytext=(x + 1.6, yy), fontsize=7.5, color="#222222", va="center",
                    arrowprops=dict(arrowstyle="-", color="#bbbbbb", lw=0.5))
    ax.set_xlim(0, 58)
    ax.set_xlabel("training step (5-step bins, mean over seeds 1-3)")
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontsize=10, loc="left")
    _style(ax)
    ax.legend(fontsize=7, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=4)
    fig.tight_layout()
    fig.savefig(FIGS / fname, bbox_inches="tight")
    plt.close(fig)
    return f"analysis/babel/figs/{fname}"


def fig_stacked(rows, segs, seg_labels, seg_colors, fname, title, xlabel):
    """rows: list of (label, {seg: share}); one horizontal stacked bar per row."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7.6, 0.42 * len(rows) + 1.6), dpi=150)
    ys = np.arange(len(rows))[::-1]
    for y, (lab, d) in zip(ys, rows):
        left = 0.0
        for sgm in segs:
            v = d.get(sgm, 0.0)
            ax.barh(y, v, left=left, color=seg_colors[sgm], height=0.62, edgecolor="white", linewidth=1.2)
            if v >= 0.07:
                ax.text(left + v / 2, y, f"{v:.2f}", ha="center", va="center", fontsize=6.5,
                        color="white" if seg_colors[sgm] in (OKABE["black"], OKABE["blue"], OKABE["vermillion"],
                                                            OKABE["green"], OKABE["purple"]) else "#111111")
            left += v
    ax.set_yticks(ys)
    ax.set_yticklabels([r[0] for r in rows], fontsize=8)
    ax.set_xlim(0, 1)
    ax.set_xlabel(xlabel)
    ax.set_title(title, fontsize=10, loc="left")
    _style(ax)
    ax.grid(axis="y", visible=False)
    handles = [plt.Rectangle((0, 0), 1, 1, color=seg_colors[sgm]) for sgm in segs]
    ax.legend(handles, [seg_labels[sgm] for sgm in segs], fontsize=7, frameon=False, ncol=3,
              loc="upper center", bbox_to_anchor=(0.5, -0.12 - 0.6 / max(4, len(rows))))
    fig.tight_layout()
    fig.savefig(FIGS / fname, bbox_inches="tight")
    plt.close(fig)
    return f"analysis/babel/figs/{fname}"


def fig_forest(items, fname, title, xlabel):
    """items: list of (label, arm, diff, lo, hi) - one metric, method minus C0."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.4, 0.42 * len(items) + 1.2), dpi=150)
    ys = np.arange(len(items))[::-1]
    for y, (lab, a, d, lo, hi) in zip(ys, items):
        ax.plot([lo, hi], [y, y], color=ARM_COLOR.get(a, "#333333"), lw=2, solid_capstyle="round")
        ax.plot([d], [y], marker=ARM_MARKER.get(a, "o"), color=ARM_COLOR.get(a, "#333333"), ms=8,
                markeredgecolor="white", markeredgewidth=1.2)
        ax.text(hi, y, f"  {d:+.2f} [{lo:+.2f}, {hi:+.2f}]", fontsize=6.5, color="#333333", ha="left", va="center")
    ax.axvline(0, color="#666666", lw=0.8)
    lo_all = min(i[3] for i in items)
    hi_all = max(i[4] for i in items)
    ax.set_xlim(min(lo_all, 0) - 0.05 * (hi_all - lo_all), hi_all + 0.45 * (hi_all - lo_all))
    ax.set_yticks(ys)
    ax.set_yticklabels([i[0] for i in items], fontsize=8)
    ax.set_xlabel(xlabel)
    ax.set_title(title, fontsize=10, loc="left")
    _style(ax)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(FIGS / fname, bbox_inches="tight")
    plt.close(fig)
    return f"analysis/babel/figs/{fname}"


# ---------------------------------------------------------------- casebook
_LINES: dict = {}


def get_episode(arm, seed, line, split="seen"):
    key = (split, arm, seed)
    if key not in _LINES:
        with open(eval_path(split, arm, seed)) as fh:
            _LINES[key] = fh.readlines()
    return json.loads(_LINES[key][line])


def _think(raw, n=170):
    m = _THINK.search((raw or "").lower())
    th = " ".join((m.group(1) if m else (raw or "")).split())
    return th[:n] + ("…" if len(th) > n else "")


def trace_lines(ep, max_rows=15):
    """Trimmed step table: step 0, every h* change, every effective milestone command, first target sighting,
    and the last step; skipped stretches are summarised."""
    goal = parse_goal(ep["task"])
    acts, obs, h = ep["actions"], ep["observations"], ep["hstar"]
    noop = eval_noop(obs)
    T = len(acts)
    sight = None
    if goal is not None:
        for k, o in enumerate(obs):
            if any(obj_type(x) == goal.obj for x in visible_instances(o)):
                sight = k
                break
    key = {0, T - 1}
    for t in range(T):
        c, args = parse_action(acts[t])
        if h[t] is not None and h[t + 1] is not None and h[t + 1] != h[t]:
            key.add(t)
        if not noop[t] and c in ("take", "put", "heat", "cool", "clean", "use"):
            key.add(t)
        if sight is not None and t == sight - 1:
            key.add(t)
    key = sorted(k for k in key if 0 <= k < T)
    if len(key) > max_rows:   # keep the first 5, the last 5 and the milestone commands in between
        mil = [k for k in key if parse_action(acts[k])[0] in ("take", "put", "heat", "cool", "clean", "use")
               and not noop[k]]
        keep = set(key[:5]) | set(key[-5:]) | set(mil[: max(0, max_rows - 10)])
        key = sorted(keep)
    out, prev = [], -1
    for k in key:
        if k - prev > 1:
            seg = list(range(prev + 1, k))
            cc = Counter(acts[i] for i in seg)
            top, n = cc.most_common(1)[0]
            nn = sum(noop[i] for i in seg)
            out.append(f"   … {len(seg)} steps skipped ({nn} 'Nothing happens'; most frequent: '{top}' x{n})")
        tag = " [Nothing happens]" if noop[k] else ""
        if sight is not None and k == sight - 1:
            tag += f" (target {goal.obj} first visible)"
        hh = lambda x: "?" if x is None else str(int(x))
        out.append(f"{k:>3}  {acts[k][:44]:<44} h* {hh(h[k])}->{hh(h[k + 1])}{tag}")
        prev = k
    if sight == 0:
        out.insert(0, f"     (target {goal.obj} visible in the initial observation)")
    return out


def diagnose(f):
    bits = [f"furthest stage: {f['stage'].replace('_', ' ')}"]
    if not math.isnan(f.get("steps_to_locate", float("nan"))):
        bits.append(f"target first visible after {int(f['steps_to_locate'])} steps")
    if not math.isnan(f.get("steps_to_hold", float("nan"))):
        bits.append(f"first held at step {int(f['steps_to_hold'])}")
    bits.append(f"{f['noop']:.0%} 'Nothing happens'")
    bits.append(f"{f['no_new_state']:.0%} steps without a new state")
    if f.get("wrong_take", 0) > 0:
        bits.append(f"{int(f['wrong_take'])} take(s) of a non-target object")
    if f.get("drops", 0) > 0:
        bits.append(f"{int(f['drops'])} drop(s) of the target outside the goal receptacle")
    if not math.isnan(f.get("osc", float("nan"))) and f["osc"] > 0.15:
        bits.append(f"idle A-B-A go-to oscillation on {f['osc']:.0%} of moves")
    return "; ".join(bits)


def build_casebook(seen, f6, n_per_method=2, n_reverse=3):
    """Deterministic picks from the seed-matched pairs of family 6: per method, the pairs where its seed-s model
    has the highest success on the game, distinct task types, each game used once; winner = its shortest
    successful episode, loser = the first failed C0 episode of the same seed."""
    cases, used = [], set()

    def pick(arm_w, arm_l, pairs, kind, n_max):
        out, tasks_used = [], set()
        for sd, g in pairs:
            t = g.split("-")[0]
            if g in used or t in tasks_used:
                continue
            dw = seen[(seen["arm"] == arm_w) & (seen["seed"] == sd) & (seen["game"] == g) & (seen["success"] == 1)]
            dl = seen[(seen["arm"] == arm_l) & (seen["seed"] == sd) & (seen["game"] == g) & (seen["success"] == 0)]
            if not len(dw) or not len(dl):
                continue
            w = dw.sort_values(["T", "line"]).iloc[0]
            l = dl.sort_values(["line"]).iloc[0]
            used.add(g)
            tasks_used.add(t)
            ew = get_episode(arm_w, sd, int(w["line"]))
            el = get_episode(arm_l, sd, int(l["line"]))
            dec_t = int(w["steps_to_hold"]) - 1 if not math.isnan(w["steps_to_hold"]) else 0
            loser_t = None
            if not math.isnan(l.get("steps_to_locate", float("nan"))):
                loser_t = min(int(l["steps_to_locate"]), len(el["raw_responses"]) - 1)
            out.append(dict(
                kind=kind, game=g, task=ew["task"], ttype=t, winner=arm_w, loser=arm_l, seed=sd,
                winner_rate=float(seen[(seen["arm"] == arm_w) & (seen["seed"] == sd) & (seen["game"] == g)]["success"].mean()),
                loser_rate=float(seen[(seen["arm"] == arm_l) & (seen["seed"] == sd) & (seen["game"] == g)]["success"].mean()),
                h0=ew["hstar"][0], winner_T=len(ew["actions"]), loser_T=len(el["actions"]),
                winner_trace=trace_lines(ew), loser_trace=trace_lines(el),
                winner_diag=diagnose(w.to_dict()), loser_diag=diagnose(l.to_dict()),
                winner_think=[dec_t, _think(ew["raw_responses"][dec_t])],
                loser_think=[loser_t, _think(el["raw_responses"][loser_t])] if loser_t is not None else None))
            if len(out) >= n_max:
                break
        return out

    for a in METHODS:
        if a not in f6:
            continue
        pairs = [tuple(p) for p in f6[a]["method_wins"]["pairs"]]
        rate = seen[seen["arm"] == a].groupby(["seed", "game"])["success"].mean()
        pairs.sort(key=lambda p: (-rate.get(p, 0.0), p[1], p[0]))
        cases += pick(a, REF, pairs, "method_wins", n_per_method)
    rev = 0
    for a in METHODS:
        if rev >= n_reverse or a not in f6:
            continue
        pairs = sorted(tuple(p) for p in f6[a]["c0_wins"]["pairs"])
        got = pick(REF, a, pairs, "c0_wins", 1)
        cases += got
        rev += len(got)
    return cases


# ---------------------------------------------------------------- report helpers
def L(a):
    return LABEL.get(a, a)


def num(x, d=3):
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "—"
    return f"{x:.{d}f}"


def ci(r, d=3, seeds=True):
    """'diff [lo, hi]' ; bold = CI excludes 0 and every seed agrees in sign (>=20 games);
    '[unverified]' = CI excludes 0 but seeds disagree or few games."""
    if not r:
        return "—"
    txt = f"{r['diff']:+.{d}f} [{r['ci95'][0]:+.{d}f}, {r['ci95'][1]:+.{d}f}]"
    if r["robust"]:
        txt = f"**{txt}**"
    elif r["clear"]:
        txt += " [unverified]"
    if seeds and r.get("per_seed"):
        txt += "<br><sub>seeds " + "/".join(f"{v:+.{max(1, d - 1)}f}" for v in r["per_seed"].values()) + "</sub>"
    return txt


def did_cell(x, d=3):
    if not x:
        return "—"
    dd = x["did"]
    txt = f"{dd['diff']:+.{d}f} [{dd['ci95'][0]:+.{d}f}, {dd['ci95'][1]:+.{d}f}]"
    return f"**{txt}**" if dd["clear"] else txt


def table(header, rows):
    esc = lambda c: str(c).replace("|", "\\|")
    out = ["| " + " | ".join(esc(h) for h in header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(esc(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def means_diff_table(block_means, block_diffs, cols, col_names, arms, d=3, ref_label="C0 (mean)"):
    """Rows: C0 mean, then each arm's difference vs C0 (with CI)."""
    rows = [[f"{ref_label}"] + [num(block_means[c][REF]["mean"], d) if c in block_means else "—" for c in cols]]
    for a in arms:
        if a == REF:
            continue
        rows.append([f"{L(a)} − C0"] + [ci(block_diffs.get(c, {}).get(a), d) for c in cols])
    return table(["arm"] + col_names, rows)


def make_figures(res):
    FIGS.mkdir(parents=True, exist_ok=True)
    out = {}
    order = ["base", REF] + METHODS + OTHERS
    f2 = res["f2_subgoals"]["seen"]["stage_dist"]
    rows = []
    for a in order:
        if a in f2:
            d = dict(f2[a])
            d["held_stalled"] = d.pop("held_not_processed", 0) + d.pop("held_no_lamp", 0)
            rows.append((L(a), d))
    segs = ["not_seen", "seen_not_held", "held_stalled", "ready_not_placed", "success"]
    out["stages"] = fig_stacked(
        rows, segs,
        {"not_seen": "never saw target", "seen_not_held": "saw target, never took it",
         "held_stalled": "held, not processed / lamp not used", "ready_not_placed": "ready, never placed",
         "success": "success"},
        {"not_seen": OKABE["vermillion"], "seen_not_held": OKABE["orange"], "held_stalled": OKABE["yellow"],
         "ready_not_placed": OKABE["sky"], "success": OKABE["green"]},
        "patterns_stages_seen.png", "Furthest milestone reached per episode (valid_seen, step 50, seeds pooled)",
        "share of episodes")
    mix = res["f1_action_mix"]["seen"]["all"]["means"]
    rows = []
    for a in order:
        if ("grp_navigate" in mix) and a in mix["grp_navigate"]:
            rows.append((L(a), {g: mix["grp_" + g][a]["mean"] for g in GROUPS}))
    out["mix"] = fig_stacked(
        rows, GROUPS,
        {"navigate": "go to", "search": "examine / open / close / look / inventory", "manipulate": "take / put",
         "process": "heat / cool / clean / use", "invalid": "malformed command"},
        {"navigate": OKABE["blue"], "search": OKABE["sky"], "manipulate": OKABE["green"], "process": OKABE["orange"],
         "invalid": OKABE["vermillion"]},
        "patterns_action_mix_seen.png", "Action-type mix (valid_seen, all episodes, share of steps)", "share of steps")
    items = []
    for a in METHODS + OTHERS:
        r = res["f3_search"]["seen"]["all"]["diffs"].get("locate_to_hold", {}).get(a)
        if r:
            items.append((L(a), a, r["diff"], r["ci95"][0], r["ci95"][1]))
    out["latency"] = fig_forest(items, "patterns_see_to_take_seen.png",
                                "Sighting → taking the target: method − C0 (valid_seen)",
                                "difference in steps (negative = grabs sooner); 95% game-paired bootstrap CI")
    items = []
    for a in METHODS + OTHERS:
        r = res["f2_subgoals"]["seen"]["diffs"].get("held", {}).get(a)
        if r:
            items.append((L(a), a, r["diff"], r["ci95"][0], r["ci95"][1]))
    out["held"] = fig_forest(items, "patterns_held_seen.png",
                             "Episodes that ever hold the target: method − C0 (valid_seen)",
                             "difference in share; 95% game-paired bootstrap CI")
    out["train_held"] = fig_train_curve(res, "held", "share of trajectories that hold the target",
                                        "patterns_train_held.png",
                                        "Training rollouts: share of trajectories that ever take the target object")
    out["train_examine"] = fig_train_curve(res, "no_new_state", "share of steps that reach no new state",
                                           "patterns_train_nonew.png",
                                           "Training rollouts: steps that reach no new true state (revisits + no-ops)")
    return out


# ---------------------------------------------------------------- report
J = "results/babel/patterns/stage2_patterns.json"


def _span(block, metric, arms=None, d=3, tag=" across methods"):
    """'lo to hi (k/n robust)' over the methods' differences vs C0."""
    arms = arms or METHODS
    rs = [block.get(metric, {}).get(a) for a in arms]
    rs = [r for r in rs if r]
    if not rs:
        return "—"
    lo, hi = min(r["diff"] for r in rs), max(r["diff"] for r in rs)
    k = sum(r["robust"] for r in rs)
    return f"{lo:+.{d}f} to {hi:+.{d}f}{tag}, robust in {k}/{len(rs)}"


def _r(block, metric, arm):
    return block.get(metric, {}).get(arm)


def _ci_short(r, d=3):
    return "—" if not r else f"{r['diff']:+.{d}f} [{r['ci95'][0]:+.{d}f}, {r['ci95'][1]:+.{d}f}]"


def _lead(block, metric, arm="04_E3C1", d=3):
    """'E3·C1 +x [lo, hi]' for the confirmed method."""
    return f"{L(arm)} {_ci_short(_r(block, metric, arm), d)}"


def _ref(block, metric):
    for a in METHODS:
        r = block.get(metric, {}).get(a)
        if r:
            return r["ref_mean"]
    return float("nan")


def headline(res):
    f2, f3, f4, f1 = res["f2_subgoals"], res["f3_search"], res["f4_loops"], res["f1_action_mix"]
    sd2, sd3a, sd3s, sd4 = f2["seen"]["diffs"], f3["seen"]["all"]["diffs"], f3["seen"]["success"]["diffs"], f4["seen"]["all"]["diffs"]
    tl = res["train_late_cmp"]
    pr2 = f2["probe"]["diffs"]
    st = f2["seen"]["stage_dist"]
    p6 = res["f6_paired_games"]["pooled_methods"]["method_wins"]
    out = []
    out.append(
        f"- **Taking the target object is the most consistent reinforced behaviour.** Every method holds the target in "
        f"more valid_seen episodes than C0 (C0 {_ref(sd2, 'held'):.3f}; {_lead(sd2, 'held')}; {_span(sd2, 'held')}). "
        f"The same shift appears in late training rollouts ({_span(tl, 'held')}) and on train-probe "
        f"({_span(pr2, 'held')}). "
        f"Evidence: `{J}` → `f2_subgoals.seen.diffs.held`, `train_late_cmp.held`, `f2_subgoals.probe.diffs.held`.")
    out.append(
        f"- **Grab-when-seen: the gap between first seeing the target and taking it shrinks.** C0 needs "
        f"{_ref(sd3a, 'locate_to_hold'):.1f} steps from first sighting to pick-up; the methods change this by "
        f"{_span(sd3a, 'locate_to_hold', d=2)} ({_lead(sd3a, 'locate_to_hold', d=2)} steps). The share of episodes that see the target but never take it falls from "
        f"{st[REF]['seen_not_held']:.3f} (C0) by {_span(f2['seen']['stage_diffs'], 'st_seen_not_held')}. "
        f"Evidence: `f3_search.seen.all.diffs.locate_to_hold`, `f2_subgoals.seen.stage_diffs.st_seen_not_held`, "
        f"figure `analysis/babel/figs/patterns_see_to_take_seen.png`.")
    out.append(
        f"- **Fewer steps without real progress.** The share of steps where h* does not decrease drops by "
        f"{_span(sd3a, 'wasted')} (C0 {_ref(sd3a, 'wasted'):.3f}; {_lead(sd3a, 'wasted')}), and the share of steps that reach no new true state by "
        f"{_span(sd4, 'no_new_state')} (C0 {_ref(sd4, 'no_new_state'):.3f}). In training rollouts the drop in "
        f"no-new-state steps is present for every method ({_span(tl, 'no_new_state')}). "
        f"Evidence: `f3_search.seen.all.diffs.wasted`, `f4_loops.seen.all.diffs.no_new_state`, `train_late_cmp.no_new_state`.")
    ex = f1["seen"]["all"]["diffs"]
    dd = f1["train"]["all"]["did"]

    def did_span(metric, arms):
        xs = [dd[metric][a]["did"] for a in arms if dd[metric].get(a)]
        k = sum(1 for x in xs if x["clear"])
        return (f"{min(x['diff'] for x in xs):+.3f} to {max(x['diff'] for x in xs):+.3f}, "
                f"CI excluding 0 in {k}/{len(xs)}")
    sharp = ["11_E3C6l025", "09_E3C5c05", "13_GiGPOw1", "14_GiGPOw05"]
    out.append(
        f"- **Examining in place is traded for moving and, under C5/C6/GiGPO, for take/put.** Between training steps "
        f"0–9 and 40–49 every method lowers its examine share relative to C0 (difference-in-differences "
        f"{did_span('mix_examine', METHODS)}) and raises its go-to share ({did_span('mix_go to', METHODS)}). The take "
        f"share rises only under C5/C6/GiGPO ({did_span('mix_take', sharp)}; E3·C1 "
        f"{dd['mix_take']['04_E3C1']['did']['diff']:+.3f}, E1·C1 {dd['mix_take']['02_E1C1']['did']['diff']:+.3f}). "
        f"On valid_seen the direction is the same (examine {_span(ex, 'mix_examine')}; take {_span(ex, 'mix_take')}), "
        f"but only the GiGPO arms agree across all three seeds on examine. Evidence: `f1_action_mix.train.all.did`, "
        f"`f1_action_mix.seen.all.diffs`, figure `analysis/babel/figs/patterns_action_mix_seen.png`.")
    e3 = ["04_E3C1", "11_E3C6l025", "09_E3C5c05"]
    oth = ["13_GiGPOw1", "14_GiGPOw05", "02_E1C1"]
    out.append(
        f"- **E3 couplings get the agent to the object; GiGPO and E1·C1 also improve the last step.** Given a ready object "
        f"(held and, if needed, processed), the chance of finishing rises for GiGPO(1), GiGPO(.5) and E1·C1 "
        f"({_span(sd2, 'finish_given_ready', oth, tag='')}) but barely for the three E3 arms "
        f"({_span(sd2, 'finish_given_ready', e3, tag='')}). Their extra progress partly ends as 'ready, never placed' "
        f"({_span(f2['seen']['stage_diffs'], 'st_ready_not_placed', e3, tag='')}). "
        f"This split is specific to valid_seen: in late training rollouts every method finishes a ready object more "
        f"often than C0 ({_span(tl, 'finish_given_ready')}). Evidence: `f2_subgoals.seen.diffs.finish_given_ready`, "
        f"`f2_subgoals.seen.stage_diffs.st_ready_not_placed`, figure `analysis/babel/figs/patterns_stages_seen.png`.")
    g1 = _r(sd2, "wrong_take", "13_GiGPOw1")
    e1 = _r(sd2, "wrong_take", "02_E1C1")
    io = _r(sd2, "in_order", "13_GiGPOw1")
    out.append(
        f"- **GiGPO(1) also reinforced indiscriminate taking.** It takes {g1['diff']:+.2f} more non-target objects per "
        f"episode than C0 ({g1['ref_mean']:.2f}; CI [{g1['ci95'][0]:+.2f}, {g1['ci95'][1]:+.2f}]) and its successes are "
        f"less often in canonical order ({_ci_short(io)}). E1·C1, whose credit comes from the exact planner, is the only "
        f"arm that takes fewer wrong objects ({_ci_short(e1)}). Evidence: `f2_subgoals.seen.diffs.wrong_take`, "
        f"`f2_subgoals.seen.diffs.in_order`.")
    rs5 = res["f5_reasoning"]["all"]["diffs"]
    fi = _r(sd4, "fmt_invalid", "04_E3C1")
    gi = _r(rs5, "think_intent", "14_GiGPOw05")
    go = _r(rs5, "think_obj", "14_GiGPOw05")
    ei = _r(rs5, "think_intent", "04_E3C1")
    ci5 = _r(rs5, "think_intent", "09_E3C5c05")
    out.append(
        f"- **Surface style is not what changed consistently.** 'Nothing happens' rate ({_span(sd4, 'noop')}), format "
        f"failures ({_span(sd4, 'fmt_invalid')}), think length in words ({_span(rs5, 'think_words', d=1)}) and target "
        f"mentions in the think text ({_span(rs5, 'think_obj')}) move in different directions across methods. They also "
        f"move in different directions across seeds of one method (E3·C1 format-failure seed differences "
        f"{'/'.join(f'{v:+.2f}' for v in fi['per_seed'].values())}). Regex-level reasoning features do not explain the gains. "
        f"GiGPO(.5) is the only arm whose think text names the target more often on every seed ({_ci_short(go)}), "
        f"with more explicit next-step intent phrases ({_ci_short(gi)}). Intent phrases also move seed-consistently for "
        f"E3·C1 ({_ci_short(ei)}) but in the opposite direction for E3·C5 ({_ci_short(ci5)}). "
        f"Evidence: `f4_loops.seen.all.diffs`, `f5_reasoning.all.diffs`.")
    lw = p6["loser_stage"]
    out.append(
        f"- **Where C0 loses the games the methods win.** In {p6['n_pairs']} seed-matched (seed, game) pairs where a method "
        f"solves ≥ 2 of 4 attempts and C0 0 of 4, C0's failed episodes break down as: never saw the target "
        f"{lw.get('not_seen', 0):.0%}, saw it but never took it {lw.get('seen_not_held', 0):.0%}, held but not "
        f"processed {lw.get('held_not_processed', 0):.0%}, ready but not placed {lw.get('ready_not_placed', 0):.0%}. "
        f"The winners' episodes locate the target in {p6['features']['located']['winner_all']:.0%} of attempts vs "
        f"{p6['features']['located']['loser_all']:.0%} for C0, and spend {p6['features']['no_new_state']['winner_all']:.0%} "
        f"vs {p6['features']['no_new_state']['loser_all']:.0%} of steps without reaching a new state. These numbers are "
        f"descriptive: the pairs are selected on outcome. Evidence: `f6_paired_games.pooled_methods`.")
    return out


GLOSSARY = [
    ("held", "episode ever executes an effective `take <target type> N` (not 'Nothing happens')"),
    ("locate / steps_to_locate", "first observation listing an instance of the target type (eval only; observation text)"),
    ("locate_to_hold", "steps from first sighting to first effective take of the target (episodes with both)"),
    ("seen_not_held", "target seen at least once, never taken"),
    ("proc_given_hold", "heat/cool/clean tasks: the required processing happens, among episodes that held the target"),
    ("finish_given_ready", "target placed in a goal-type receptacle (look tasks: lamp used while holding), among episodes "
                           "with a ready object (held and processed if required)"),
    ("in_order / direct", "successes only: hold → (process) → place in that order / in order with no wrong takes, drops "
                          "elsewhere or re-takes (look tasks: undefined, either order of take/lamp is optimal)"),
    ("premature_place", "processing tasks: target put into the goal receptacle before it was processed"),
    ("wrong_take", "effective takes of a non-target object type per episode"),
    ("retakes_given_hold", "re-takes of an instance already held before, per episode that held the target"),
    ("wasted", "share of steps after which h* did not decrease (h* = exact full-information PDDL distance)"),
    ("search_eff / exec_eff", "h* decrease per step before / after the first take of the target"),
    ("len_ratio / excess", "successes: episode length / h*(s0), and length − h*(s0)"),
    ("noop", "share of steps answered 'Nothing happens' (inadmissible or ineffective command)"),
    ("no_new_state / return", "share of steps whose resulting true state was already visited / was visited earlier "
                              "but differs from the current one"),
    ("osc / osc_any", "idle A→B→A go-to returns (nothing effective done at B) / all A→B→A returns, per effective go-to"),
    ("repeat / max_run", "share of steps repeating the previous command / longest run of identical commands"),
    ("fmt_invalid", "verl-agent format check failed (missing <think>/<action> tags or CJK text); the `valid` field"),
    ("malformed (mix_invalid)", "command text matches no ALFWorld command template"),
]


def render(res, figs):
    m = res["meta"]
    lines = []
    A = lambda *x: lines.extend(x)
    arms_tab = METHODS + OTHERS
    A("# Stage 2 behaviour patterns: what training reinforced relative to C0",
      "",
      "Auto-generated by `PYTHONPATH=src python -m analysis.patterns` (all numbers in "
      f"`{J}`). Qwen2.5-1.5B-Instruct, ALFWorld, 50 training steps, seeds 1–3.",
      "",
      "- **Data:** training trajectory dumps (`runs/s2_*/fx/traj`, temperature 1.0), valid_seen evaluations at step 50 "
      "(140 games × 4 attempts, T = 0.4) and train-probe evaluations (128 games × 2). No sealed valid_unseen file "
      "and no primary-endpoint file was opened; the loader refuses `sealed_*` paths.",
      "- **Statistics:** methods are compared with C0 on the same seeds. Seeds are pooled per game, and the 95% CI is a "
      f"game-paired bootstrap ({m['n_boot']} resamples of games; the same games for both arms). Training comparisons "
      "are paired as well, because all arms play the same game schedule for a given (seed, step). Early = training "
      "steps 0–9, late = 40–49. 'DiD' = (method − C0)_late − (method − C0)_early.",
      "- **Cell format:** `diff [95% CI]` with the per-seed differences underneath. **Bold** ('robust') = the CI excludes 0, all "
      "seeds agree in sign and there are ≥ 20 games. '[unverified]' = the CI excludes 0 but seeds disagree or there are "
      "few games. The bootstrap resamples games, not seeds: a tight CI with seeds of opposite sign means the difference "
      "is run-specific, not method-specific.",
      "- **Arms:** methods = E3·C1, E3·C6(.25), E3·C5(.5), GiGPO(1), GiGPO(.5), E1·C1. E3·C2 (weak) and the "
      "E3~shuffle·C1 placebo are listed for completeness only.",
      "")
    A("## What training reinforced", "")
    lines.extend(headline(res))
    A("")
    # context
    A("## Context: success and data coverage", "")
    rows = []
    for a in ["base", REF] + arms_tab:
        sv = res["success"]["seen"].get(a)
        pv = res["success"]["probe"].get(a)
        tv = res["success"]["train_late"].get(a)
        rows.append([L(a), num(sv["mean"]) if sv else "—", ci(res["success"]["seen_diffs"].get(a)) if a not in ("base", REF) else "",
                     num(pv["mean"]) if pv else "—", ci(res["success"]["probe_diffs"].get(a)) if a not in ("base", REF) else "",
                     num(tv["mean"]) if tv else "—"])
    A(table(["arm", "valid_seen success", "− C0", "train-probe success", "− C0", "train success (late, T=1)"], rows), "")
    miss = m["missing"]
    A(f"- Episodes analysed: valid_seen {m['n_episodes']['seen']}, train-probe {m['n_episodes']['probe']}, training "
      f"{m['n_episodes']['train']} (9 arms × 3 seeds × 50 steps × 128).",
      f"- Missing: train-probe {', '.join(miss['probe']) or 'none'}; training steps missing: "
      f"{miss['train_missing_steps'] or 'none'}; absent runs: {miss['train_runs_absent'] or 'none'}. GiGPO(.5) "
      "train-probe comparisons therefore use seeds 2–3 only.",
      f"- Sanity: every successful episode contains an effective take of the target "
      f"(valid_seen {m['sanity']['seen']['success_with_hold']:.3f}, training {m['sanity']['train']['success_with_hold']:.3f}) "
      f"and every valid_seen success sighted the target first ({m['sanity']['seen']['success_located']:.3f}); goal "
      f"parsing failed for {m['sanity']['seen']['goal_parse_fail']:.3f} of episodes.",
      "")
    A("<details><summary>Metric definitions</summary>", "", table(["metric", "definition"], GLOSSARY), "", "</details>", "")

    # ---------------- family 1
    f1 = res["f1_action_mix"]
    A("## 1. Action-type mix", "", f"![action mix](figs/{Path(figs['mix']).name})", "")
    mm = f1["seen"]["all"]["means"]
    cats = ["go to", "examine", "open", "close", "take", "put", "heat", "cool", "clean", "use", "look", "inventory", "invalid"]
    rows = [[L(a)] + [num(mm["mix_" + c][a]["mean"], 3) for c in cats] for a in ["base", REF] + arms_tab if a in mm["mix_go to"]]
    A("**1a. Share of steps by command type, valid_seen, all episodes** (rows sum to 1; 'invalid' = malformed command text).", "",
      table(["arm"] + cats, rows), "")
    cols = ["mix_go to", "mix_examine", "mix_open", "mix_take", "mix_put", "mix_invalid"]
    names = ["go to", "examine", "open", "take", "put", "malformed"]
    A("**1b. Difference vs C0 in command shares, valid_seen, all episodes.**", "",
      means_diff_table(f1["seen"]["all"]["means"], f1["seen"]["all"]["diffs"], cols, names, [REF] + arms_tab), "")
    rows = [["C0 (mean)"] + [num(f1["seen"][sub]["means"][c][REF]["mean"]) for sub in ("success", "failed")
                             for c in ("mix_examine", "mix_take", "mix_put")]]
    rows += [[L(a) + " − C0"] + [ci(f1["seen"][sub]["diffs"][c].get(a)) for sub in ("success", "failed")
                                  for c in ("mix_examine", "mix_take", "mix_put")] for a in arms_tab]
    A("**1c. The same split by outcome: successful vs failed valid_seen episodes.**", "",
      table(["arm", "examine (succ.)", "take (succ.)", "put (succ.)", "examine (fail.)", "take (fail.)", "put (fail.)"], rows), "")
    tr = f1["train"]
    rows = []
    for a in [REF] + arms_tab:
        if a not in tr["all"]["early"]["mix_go to"]:
            continue
        row = [L(a)]
        for c in ["go to", "examine", "take", "put", "invalid"]:
            e, l = tr["all"]["early"]["mix_" + c][a]["mean"], tr["all"]["late"]["mix_" + c][a]["mean"]
            row.append(f"{e:.3f} → {l:.3f}")
        rows.append(row)
    A("**1d. Training rollouts (T = 1), share of steps, early (0–9) → late (40–49).**", "",
      table(["arm", "go to", "examine", "take", "put", "malformed"], rows), "")
    rows = []
    for a in arms_tab:
        rows.append([L(a) + " − C0"] + [did_cell(tr["all"]["did"]["mix_" + c].get(a)) for c in ["go to", "examine", "open", "take", "put", "invalid"]])
    A("**1e. Training DiD vs C0** (bold = CI excludes 0).", "",
      table(["arm", "go to", "examine", "open", "take", "put", "malformed"], rows), "")
    rows = []
    for sub in ("success", "failed"):
        for a in [REF] + METHODS:
            row = [f"{L(a)} ({sub})"]
            for c in ["go to", "examine", "take", "put", "invalid"]:
                e = tr[sub]["early"]["mix_" + c][a]["mean"]
                l = tr[sub]["late"]["mix_" + c][a]["mean"]
                row.append(f"{e:.3f} → {l:.3f}")
            rows.append(row)
    A("**1f. Training rollouts split by outcome, early → late.**", "",
      table(["arm (episodes)", "go to", "examine", "take", "put", "malformed"], rows), "")
    keys = ["take", "put", "process", "go to", "examine", "open", "invalid", "noop", "h_progress", "h_flat", "h_regress"]
    knames = ["take", "put", "heat/cool/clean/use", "go to", "examine", "open", "malformed", "'Nothing happens'",
              "h* decreases", "h* flat", "h* increases"]

    def adv_cell(a, k, kind):
        v = []
        for sd in f1["adv"][a]:
            late = f1["adv"][a][sd].get("late")
            if not late:
                continue
            parts = [late.get(x) for x in (("heat", "cool", "clean", "use") if k == "process" else (k,))]
            parts = [x for x in parts if x and x.get(kind) is not None and x["n"]]
            if parts:      # n-weighted mean over the merged command types
                v.append(sum(x[kind] * x["n"] for x in parts) / sum(x["n"] for x in parts))
        return f"{np.mean(v):+.2f}" if v else "—"

    rows = []
    for a in [REF] + METHODS:
        for kind in ("raw", "centred"):
            if a == REF and kind == "centred":
                continue
            rows.append([f"{L(a)} {'total' if kind == 'raw' else 'within-traj.'}"] + [adv_cell(a, k, kind) for k in keys])
    A("**1g. Which steps the training signal pushed up (late training, mean over seeds).** Each cell is the mean "
      "per-turn advantage on steps of that type, divided by the run's mean |advantage| (GiGPO: verl-agent's native "
      "advantage). 'total' includes the trajectory-level outcome part. 'within-traj.' subtracts each trajectory's mean "
      "advantage, leaving only the credit that a method moves between steps of the same trajectory. That part is 0 by "
      "construction for C0, and ≈ 0 for C6, whose bonus is a trajectory-level terminal term.", "",
      table(["arm"] + knames, rows), "")
    A("Reading:",
      "- The C0 'total' row is the baseline: under outcome-only credit, steps that co-occur with success "
      "(processing, h* decreases) are the only ones above zero.",
      "- E3·C1 and E1·C1 add within-trajectory credit to h*-decreasing steps and take credit away from h*-increasing ones. "
      "For E3·C1 this credit lands on *take* (+) and away from *put* (−). Most effective puts that do not finish a task "
      "are drops or put-backs, which E3's stage rule scores as lost progress.",
      "- GiGPO's step-level groups give positive within-trajectory credit to *put* and processing commands.",
      "- C6 changes only which trajectories rank higher, not which steps: its 'total' row is shifted upward for take/put "
      "relative to C0, because failed trajectories that reached a later E3 stage get positive credit.",
      "")

    # ---------------- family 2
    f2 = res["f2_subgoals"]
    A("## 2. Subgoal structure", "", f"![stages](figs/{Path(figs['stages']).name})", "",
      f"![held](figs/{Path(figs['held']).name})", "", f"![held during training](figs/{Path(figs['train_held']).name})", "")
    rows = []
    for a in ["base", REF] + arms_tab:
        d = f2["seen"]["stage_dist"].get(a)
        if d:
            rows.append([L(a)] + [num(d.get(s, 0), 3) for s in ["not_seen", "seen_not_held", "held_not_processed", "held_no_lamp",
                                                               "ready_not_placed", "success"]])
    A("**2a. Furthest milestone per episode, valid_seen** (shares; each row sums to 1).", "",
      table(["arm", "never saw target", "saw, never took", "held, not processed", "held, lamp never used",
             "ready, never placed", "success"], rows), "")
    sd = f2["seen"]["stage_diffs"]
    A("**2b. Stage shares, difference vs C0.**", "",
      means_diff_table({("st_" + k): {REF: {"mean": f2["seen"]["stage_dist"][REF].get(k, 0)}} for k in
                        ["not_seen", "seen_not_held", "held_not_processed", "held_no_lamp", "ready_not_placed"]},
                       sd, ["st_not_seen", "st_seen_not_held", "st_held_not_processed", "st_held_no_lamp", "st_ready_not_placed"],
                       ["never saw target", "saw, never took", "held, not processed", "held, lamp never used", "ready, never placed"],
                       [REF] + arms_tab), "")
    A("**2c. Milestone transition rates and order, valid_seen.**", "",
      means_diff_table(f2["seen"]["means"], f2["seen"]["diffs"],
                       ["held", "proc_given_hold", "finish_given_ready", "in_order", "direct", "premature_place"],
                       ["held target", "processed, given held", "finished, given ready", "in order (succ.)", "direct (succ.)",
                        "premature place"], [REF] + arms_tab), "")
    A("**2d. Detours, valid_seen** (counts per episode; re-takes and drops per episode that held the target).", "",
      means_diff_table(f2["seen"]["means"], f2["seen"]["diffs"],
                       ["wrong_take", "retakes_given_hold", "drops_given_hold", "wrong_proc"],
                       ["wrong-object takes", "re-takes, given held", "drops elsewhere, given held", "wrong processing (proc. tasks)"],
                       [REF] + arms_tab), "")
    A("**2e. Steps between milestones, successful valid_seen episodes.**", "",
      means_diff_table(f2["seen"]["steps_success_means"], f2["seen"]["steps_success"],
                       ["steps_to_hold", "hold_to_proc", "ready_to_end"],
                       ["steps to first take", "take → process", "ready → end"], [REF] + arms_tab, d=2), "")
    rows = []
    for a in arms_tab:
        rows.append([L(a) + " − C0"] + [did_cell(f2["train"]["did"][c].get(a)) for c in
                                         ["held", "proc_given_hold", "finish_given_ready", "wrong_take", "drops"]])
    A("**2f. Training DiD vs C0.**", "",
      table(["arm", "held target", "processed, given held", "finished, given ready", "wrong-object takes", "drops elsewhere"], rows), "")
    A("**2g. Train-probe replication (difference vs C0).**", "",
      means_diff_table({c: {REF: {"mean": f2["probe"]["diffs"][c][METHODS[0]]["ref_mean"]}} for c in f2["probe"]["diffs"]},
                       f2["probe"]["diffs"], ["held", "proc_given_hold", "finish_given_ready", "wrong_take"],
                       ["held target", "processed, given held", "finished, given ready", "wrong-object takes"], [REF] + arms_tab), "")
    def cnt(block, metric, sign):
        rs = [block.get(metric, {}).get(a) for a in METHODS]
        rs = [r for r in rs if r]
        return (sum(1 for r in rs if np.sign(r["diff"]) == sign), sum(1 for r in rs if r["clear"] and np.sign(r["diff"]) == sign),
                sum(1 for r in rs if r["robust"] and np.sign(r["diff"]) == sign))
    a1, b1, c1 = cnt(sd, "st_seen_not_held", -1)
    a2, b2, c2 = cnt(sd, "st_not_seen", -1)
    a3, b3, c3 = cnt(f2["seen"]["diffs"], "proc_given_hold", 1)
    A("Reading:",
      f"- The milestone that moves most is the first one: finding and taking the target. 'Saw, never took' falls for "
      f"{a1}/6 methods (CI excluding 0 for {b1}, all seeds agreeing for {c1}). 'Never saw' falls for {a2}/6 (CI "
      f"excluding 0 for {b2}).",
      f"- Processing given a held object is higher for {a3}/6 methods (CI excluding 0 for {b3}, all seeds agreeing for "
      f"{c3}: the GiGPO arms). The shift is larger and clearer on train-probe and in training rollouts (2f, 2g).",
      "- Finishing given a ready object improves on valid_seen only for GiGPO and E1·C1. The E3 arms convert part of "
      "their extra progress into 'ready, never placed' episodes.",
      f"- The canonical order hold → process → place holds in {f2['seen']['means']['in_order'][REF]['mean']:.0%} of C0 "
      "successes, and no method raises it. GiGPO(1) successes are *less* often in order: it places before processing "
      "more often, and re-takes and takes wrong objects more.",
      "")

    # ---------------- family 3
    f3 = res["f3_search"]
    A("## 3. Search efficiency", "", f"![see-to-take](figs/{Path(figs['latency']).name})", "")
    A("**3a. All valid_seen episodes.**", "",
      means_diff_table(f3["seen"]["all"]["means"], f3["seen"]["all"]["diffs"],
                       ["steps_to_locate", "steps_to_hold", "locate_to_hold", "seen_not_held", "wasted", "search_eff", "exec_eff"],
                       ["steps to first sighting", "steps to first take", "sighting → take", "saw, never took",
                        "no-h*-progress steps", "h* gain/step before take", "h* gain/step after take"], [REF] + arms_tab, d=3), "")
    A("**3b. Successful valid_seen episodes.**", "",
      means_diff_table(f3["seen"]["success"]["means"], f3["seen"]["success"]["diffs"],
                       ["len_ratio", "excess", "wasted", "search_wasted", "exec_wasted", "locate_to_hold"],
                       ["length / h*(s0)", "length − h*(s0)", "no-h*-progress steps", "… before take", "… after take",
                        "sighting → take"], [REF] + arms_tab, d=3), "")
    rows = []
    for a in arms_tab:
        rows.append([L(a) + " − C0", ci(res["train_late_cmp"]["steps_to_hold"].get(a), 2),
                     did_cell(f3["train"]["did"]["steps_to_hold"].get(a), 2),
                     ci(res["train_late_cmp_success"]["len_ratio"].get(a), 2), did_cell(f3["train"]["did"]["len_ratio"].get(a), 2),
                     ci(res["train_late_cmp_success"]["wasted"].get(a)), did_cell(f3["train"]["did"]["wasted"].get(a))])
    A("**3c. Training rollouts: late difference vs C0 and DiD.**", "",
      table(["arm", "steps to first take (late)", "DiD", "length / h*(s0), succ. (late)", "DiD",
             "no-h*-progress steps, succ. (late)", "DiD"], rows), "")
    pa = f3["probe"]
    rows = [[L(a) + " − C0", ci(pa["all"]["steps_to_hold"].get(a), 2), ci(pa["all"]["seen_not_held"].get(a)),
             ci(pa["all"]["wasted"].get(a)), ci(pa["success"]["len_ratio"].get(a), 2)] for a in arms_tab]
    A("**3d. Train-probe replication.**", "",
      table(["arm", "steps to first take", "saw, never took", "no-h*-progress steps", "length / h*(s0), succ."], rows), "")
    A("Reading:",
      "- The sighting → take latency is the most uniformly improved efficiency measure: every method, robust across seeds.",
      "- Steps to first take improve for C5/C6/GiGPO.",
      "- Successful episodes are shorter relative to h*(s0) for every method on train-probe. On valid_seen every point "
      "estimate is negative, but only the GiGPO arms are robust; E3·C5's CI excludes 0 with seeds disagreeing, the other "
      "CIs include 0.",
      "- h* is a full-information distance, so search under partial observability always looks partly 'wasted'. The "
      "comparison across arms is fair; the absolute level is not a measure of the agent's error.",
      "")

    # ---------------- family 4
    f4 = res["f4_loops"]
    A("## 4. Looping and dithering", "", f"![no new state](figs/{Path(figs['train_examine']).name})", "")
    for sub, title in (("all", "all episodes"), ("failed", "failed episodes")):
        A(f"**4a-{sub}. valid_seen, {title}.**", "",
          means_diff_table(f4["seen"][sub]["means"], f4["seen"][sub]["diffs"],
                           ["noop", "no_new_state", "return", "osc", "osc_any", "repeat", "max_run", "fmt_invalid", "mix_invalid"]
                           + (["last_progress_frac"] if sub == "failed" else []),
                           ["'Nothing happens'", "no new state", "return to old state", "idle A-B-A", "any A-B-A",
                            "repeat cmd", "longest repeat run", "format fail", "malformed"]
                           + (["last h* progress (frac. of episode)"] if sub == "failed" else []), [REF] + arms_tab), "")
    rows = []
    for a in arms_tab:
        rows.append([L(a) + " − C0"] + [did_cell(f4["train"]["did"][c].get(a)) for c in
                                         ["noop", "no_new_state", "return", "osc", "osc_any", "repeat", "fmt_invalid", "mix_invalid"]])
    A("**4b. Training DiD vs C0.**", "",
      table(["arm", "'Nothing happens'", "no new state", "return to old state", "idle A-B-A", "any A-B-A", "repeat cmd",
             "format fail", "malformed"], rows), "")
    rows = []
    for a in [REF] + arms_tab:
        tl = f4["train"]
        rows.append([L(a)] + [f"{tl['early'][c][a]['mean']:.3f} → {tl['late'][c][a]['mean']:.3f}"
                              for c in ["noop", "no_new_state", "return", "osc", "mix_invalid"]])
    A("**4c. Training rollouts, early → late (absolute levels).**", "",
      table(["arm", "'Nothing happens'", "no new state", "return to old state", "idle A-B-A", "malformed"], rows), "")
    A("**4d. Train-probe replication.**", "",
      table(["arm", "'Nothing happens'", "no new state", "idle A-B-A", "repeat cmd", "format fail"],
            [[L(a) + " − C0"] + [ci(f4["probe"][c].get(a)) for c in ["noop", "no_new_state", "osc", "repeat", "fmt_invalid"]]
             for a in arms_tab]), "")
    A("Reading:",
      "- What drops consistently is time spent in states already seen (no new state), on valid_seen and in training.",
      "- The form of the remaining non-progress changes. In training rollouts every method *returns* to previously "
      "visited states more often than C0 and makes more idle A-B-A moves (DiD > 0 for all six): moving between known "
      "places replaces examining in place. On valid_seen the A-B-A and return rates are mixed in sign across methods "
      "and seeds; only GiGPO(1) has fewer idle A-B-A moves on every seed.",
      "- 'Nothing happens', repeated commands and format failures are not method-consistent at T = 0.4. Their seed-level "
      "differences often change sign within one method.",
      "- At T = 1 (training), malformed commands grow under C0 (and equally under E3·C1 and E1·C1), while the "
      "C5/C6/GiGPO couplings keep them flat or reduce them. This is consistent with the lower policy entropy of C5/C6 "
      "reported in `STAGE2_REPORT.md` §3. It is a sampling-robustness effect that does not show at T = 0.4.",
      "")

    # ---------------- family 5
    f5 = res["f5_reasoning"]
    A("## 5. Reasoning text (regex level, valid_seen)", "")
    rows = []
    for a in ["base", REF] + arms_tab:
        if a in f5["all"]["means"]["think_words"]:
            rows.append([L(a)] + [num(f5["all"]["means"][c][a]["mean"], 3 if c != "think_words" else 1) for c in F5])
    A("**5a. Per-step means.** think words; truncated think (no `</think>` or no `<action>`); think names the "
      "target object; names the target receptacle or lamp; copies the admissible list; the action's object type "
      "appears in the think (steps without list copying); explicit intent phrase ('I will', 'I need to', …).", "",
      table(["arm", "think words", "truncated", "names target", "names receptacle", "copies list", "plan–action agree",
             "intent phrase"], rows), "")
    A("**5b. Difference vs C0.**", "",
      means_diff_table(f5["all"]["means"], f5["all"]["diffs"], F5,
                       ["think words", "truncated", "names target", "names receptacle", "copies list", "plan–action agree",
                        "intent phrase"], [REF] + arms_tab, d=3), "")
    A("Reading: no reasoning feature moves in the same direction for all methods. Most per-seed differences change "
      "sign within a method, i.e. think style is run-specific drift. GiGPO(.5) is the exception: more explicit intent "
      "statements, more target and receptacle mentions and better plan–action agreement, on every seed. Intent phrases "
      "also rise on every seed for E3·C1 but fall on every seed for E3·C5. Successful episodes mention the target more than failed "
      "ones in every arm (`f5_reasoning.success/failed`), so higher success alone raises these rates a little.", "")

    # ---------------- family 6
    f6 = res["f6_paired_games"]
    A("## 6. Paired-game contrast (valid_seen, seed-matched)", "",
      "Unit = (seed, game). A *method-win* pair means the method's seed-s model solves the game in ≥ 2 of its 4 "
      "attempts while C0's seed-s model fails all 4; a *C0-win* pair is the reverse. With seeds pooled (12 attempts) no "
      "game has C0 at 0/12 and a method at ≥ 6/12, so pooling first would leave nothing to analyse (`strict_pooled_games` = "
      "0 for every method).", "")
    rows = []
    for a in arms_tab:
        b = f6.get(a)
        if not b:
            continue
        w, l = b["method_wins"], b["c0_wins"]
        ls = w["loser_stage"]
        rows.append([L(a), f"{w['n_pairs']} ({w['n_games']})", f"{l['n_pairs']} ({l['n_games']})",
                     ", ".join(f"{TASK_SHORT.get(k, k)} {v}" for k, v in sorted(w["tasks"].items(), key=lambda x: -x[1])),
                     " / ".join(f"{ls.get(k, 0):.2f}" for k in ["not_seen", "seen_not_held", "held_not_processed", "held_no_lamp", "ready_not_placed"])])
    A("**6a. Pair counts and how C0 fails in method-win pairs.** Stage shares of C0's episodes in those pairs: never "
      "saw / saw, never took / held, not processed / lamp never used / ready, never placed.", "",
      table(["method", "method-win pairs (games)", "C0-win pairs (games)", "method-win tasks", "C0 failure stages"], rows), "")
    rows = []
    for name, title in (("method_wins", "method wins"), ("c0_wins", "C0 wins")):
        b = f6["pooled_methods"][name]
        for c, nm in [("located", "target ever seen"), ("seen_not_held", "saw, never took"), ("steps_to_locate", "steps to first sighting"),
                      ("locate_to_hold", "sighting → take"), ("held", "held target"), ("wrong_take", "wrong-object takes"),
                      ("wrong_proc", "wrong processing"), ("noop", "'Nothing happens'"), ("no_new_state", "no new state"),
                      ("osc", "idle A-B-A"), ("repeat", "repeat cmd"), ("examine_share", "examine share"),
                      ("fmt_invalid", "format fail"), ("think_obj", "think names target")]:
            v = b["features"][c]
            rows.append([title, nm, num(v["winner_all"]), num(v["loser_all"]), num(v["winner_success"]), num(v["loser_failed"])])
    A("**6b. Pooled over the six methods: winner's vs loser's episodes in the same (seed, game) pairs.** For 'method "
      "wins', winner = method and loser = C0; for 'C0 wins', the reverse.", "",
      table(["pairs", "feature", "winner, all attempts", "loser, all attempts", "winner, successful", "loser, failed"], rows), "")
    pw, pl = f6["pooled_methods"]["method_wins"], f6["pooled_methods"]["c0_wins"]
    A("Reading:",
      f"- In the {pw['n_pairs']} method-win pairs, C0's attempts are dominated by search failures: "
      f"{pw['loser_stage'].get('not_seen', 0):.0%} never see the target and {pw['loser_stage'].get('seen_not_held', 0):.0%} "
      f"see it but never take it. They also spend far more steps without a new state.",
      "- The winners' attempts see the target sooner, take it sooner, take fewer wrong objects and examine less. This is "
      "the population-level shift of sections 2–4, concentrated on the games where it decides the outcome.",
      f"- The {pl['n_pairs']} C0-win pairs are mostly processing tasks ({', '.join(f'{TASK_SHORT.get(k, k)} {v}' for k, v in pl['tasks'].items())}). "
      f"There the method's attempts stall at 'held, not processed' ({pl['loser_stage'].get('held_not_processed', 0):.0%}) "
      "or take many wrong objects, e.g. cooling an object the task says to clean (casebook).",
      "")

    # ---------------- family 7
    f7 = res["f7_task_types"]
    A("## 7. Per task type (valid_seen)", "",
      "Difference vs C0 per task type; games per type in the header. Small n per type: treat single cells as "
      "[unverified] unless bold.", "")
    for t in TASKS:
        b = f7[t]
        A(f"**{t}** ({b['n_games']} games; C0 success {num(b['means']['success'][REF]['mean'])})", "")
        cols = ["success", "held", "seen_not_held", "steps_to_hold", "proc_given_hold", "finish_given_ready", "no_new_state"]
        if t not in PROC_VERB:
            cols.remove("proc_given_hold")
        nm = {"success": "success", "held": "held target", "seen_not_held": "saw, never took", "steps_to_hold": "steps to take",
              "proc_given_hold": "processed, given held", "finish_given_ready": "finished, given ready", "no_new_state": "no new state"}
        rows = [[L(a) + " − C0"] + [ci(b["diffs"][c].get(a), 2 if c == "steps_to_hold" else 3, seeds=False) for c in cols]
                for a in METHODS]
        A(table(["arm"] + [nm[c] for c in cols], rows), "")
    def g(t, c, a):
        r = f7[t]["diffs"][c].get(a)
        return r["diff"] if r else float("nan")
    two_h = [g("pick_two_obj_and_place", "held", a) for a in METHODS]
    cool_p = [g("pick_cool_then_place_in_recep", "proc_given_hold", a) for a in ("11_E3C6l025", "13_GiGPOw1", "14_GiGPOw05")]
    A("Reading:",
      f"- **simple:** every method gains, together with more holding, more finishing given a ready object and fewer "
      f"no-new-state steps.",
      f"- **two:** every method holds the first object far more often ({min(two_h):+.2f} to {max(two_h):+.2f}), but "
      f"success rises clearly only where finishing also improves (C5, C6, GiGPO).",
      f"- **cool:** the gains of E3·C6 and GiGPO come with processing given held ({min(cool_p):+.2f} to "
      f"{max(cool_p):+.2f}).",
      f"- **clean:** no E3 arm gains. E3·C6 finishes less often once the object is ready "
      f"({g('pick_clean_then_place_in_recep', 'finish_given_ready', '11_E3C6l025'):+.3f}, seeds disagree).",
      f"- **look, heat:** small n (13 and 16 games); no cell is seed-robust.",
      "",
      "Per task type, the methods whose success gain has a CI excluding 0, with the pattern differences that also "
      "exclude 0:", *task_reading(res), "")

    # ---------------- casebook
    A("## Casebook: paired examples (valid_seen, same seed, same game)", "",
      "Each case shows the winner's shortest successful attempt and the loser's first failed attempt, trimmed to the "
      "decisive steps. Every listed step is a step where h* changed, an effective take/put/process/lamp command, or the "
      "first sighting of the target, plus the first and last steps. Skipped stretches are summarised. `h* a->b` is the "
      "exact distance to goal before → after the step (an instrument; the agent never sees it). The think excerpt is "
      "from the winner's first take of the target and from the loser's step right after it first saw the target.", "")
    for i, c in enumerate(res["casebook"], 1):
        kind = "method wins" if c["kind"] == "method_wins" else "reverse: C0 wins"
        A(f"### Case {i} ({kind}): {L(c['winner'])} vs {L(c['loser'])}, seed {c['seed']}: “{c['task']}”", "",
          f"`{c['game']}` · task type {TASK_SHORT.get(c['ttype'], c['ttype'])} · h*(s0) = {c['h0']} · this seed's "
          f"success on the game: {L(c['winner'])} {c['winner_rate']:.2f}, {L(c['loser'])} {c['loser_rate']:.2f}", "",
          f"**{L(c['winner'])} (success, {c['winner_T']} steps):** {c['winner_diag']}.", "", "```", *c["winner_trace"], "```")
        if c.get("winner_think"):
            A(f"> think at step {c['winner_think'][0]}: “{c['winner_think'][1].replace('|', '/')}”", "")
        A(f"**{L(c['loser'])} (failure, {c['loser_T']} steps):** {c['loser_diag']}.", "", "```", *c["loser_trace"], "```")
        if c.get("loser_think"):
            A(f"> think at step {c['loser_think'][0]}: “{c['loser_think'][1].replace('|', '/')}”", "")
        A("")
    # ---------------- limitations
    A("## Limitations", "",
      "- **50 training steps, 1.5B model.** These are the patterns of an early phase of RL. They may change or reverse "
      "with longer training.",
      "- **3 seeds.** The game bootstrap does not resample seeds. Several surface metrics have tight CIs but per-seed "
      "differences of opposite sign: the run, not the method, explains them. Only bold cells (all seeds agree) should be "
      "read as method effects. GiGPO(.5) train-probe comparisons have 2 seeds.",
      "- **Many comparisons.** Roughly 60 metrics × 8 arms are tested without multiplicity correction. Single cells with "
      "CIs barely excluding 0 are expected by chance; the findings above rest on patterns shared by several methods "
      "and replicated on train-probe and in training rollouts.",
      "- **Temperatures differ.** Evaluations sample at T = 0.4, training rollouts at T = 1.0. Format and malformed-command "
      "rates in particular are much higher in training. Training-time patterns describe what the gradient saw, "
      "evaluation patterns what the policy does.",
      "- **h* is an instrument.** It is the exact full-information PDDL distance. Exploration that is necessary under "
      "partial observability counts as 'no progress', so 'wasted' and the efficiency ratios are comparative measures. "
      "A few states have no h* (search cap); their transitions are skipped.",
      "- **Milestones are parsed from commands and feedback text.** 'Effective' means the environment did not answer "
      "'Nothing happens'. 'Located' depends on the target type appearing in an observation's 'you see' list. Training "
      "dumps store no observations, so 'never saw' vs 'saw, never took' is only available on evaluations.",
      "- **Regex-level text analysis.** Keyword matches cannot tell a correct plan from a lucky one. 'Plan–action "
      "agreement' only checks that the action's object type is named in the think text.",
      "- **Paired-game selection.** The section 6 pairs and the casebook are selected on outcome. Their contrasts are "
      "illustrations of the population-level differences, not independent evidence.",
      "- **The `valid` field is a format check.** In the dumps and eval files it is verl-agent's format check, not "
      "admissibility. Admissibility is measured here through the 'Nothing happens' feedback.",
      "")
    A("## Reproduce", "",
      "```",
      "source /data/user_data/wendywu2/miniconda3/etc/profile.d/conda.sh && conda activate fluxpo",
      "PYTHONPATH=src python -m analysis.patterns     # ~5 min on 2 CPUs; FX_PATTERNS_CACHE=<dir> caches the episode frames",
      "```",
      f"Figures: {', '.join('`' + v + '`' for v in figs.values())}.", "")
    return "\n".join(lines)


def task_reading(res):
    """Data-driven bullets: for each task type, the methods whose success gain over C0 is clear and the pattern
    metrics that are clear for the same method."""
    f7 = res["f7_task_types"]
    out = []
    for t in TASKS:
        b = f7[t]
        gains = [a for a in METHODS if b["diffs"]["success"].get(a) and b["diffs"]["success"][a]["clear"]
                 and b["diffs"]["success"][a]["diff"] > 0]
        if not gains:
            best = max((b["diffs"]["success"][a]["diff"] for a in METHODS if b["diffs"]["success"].get(a)), default=float("nan"))
            out.append(f"- {t}: no method's success gain over C0 has a CI excluding 0 (largest {best:+.3f}).")
            continue
        bits = []
        for a in gains:
            pats = []
            for c, nm in [("held", "held"), ("seen_not_held", "saw-not-took"), ("steps_to_hold", "steps to take"),
                          ("proc_given_hold", "processed given held"), ("finish_given_ready", "finished given ready"),
                          ("no_new_state", "no-new-state")]:
                r = b["diffs"].get(c, {}).get(a)
                if r and r["clear"]:
                    pats.append(f"{nm} {r['diff']:+.2f}")
            bits.append(f"{L(a)} ({b['diffs']['success'][a]['diff']:+.3f}; " + (", ".join(pats) if pats else "no single pattern clear") + ")")
        out.append(f"- {t}: " + "; ".join(bits) + ".")
    return out


def main():
    res, seen, probe, train = compute()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_JSON, "w") as fh:
        json.dump(_jsonable(res), fh, indent=1)
    print(f"wrote {OUT_JSON}")
    res = json.load(open(OUT_JSON))            # render from the written numbers (rounded exactly as stored)
    figs = make_figures(res)
    MD.write_text(render(res, figs))
    print(f"wrote {MD} and {len(figs)} figures")


if __name__ == "__main__":
    main()
