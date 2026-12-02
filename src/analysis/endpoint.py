"""Endpoint statistics per PREREG_v1 §4: per-game success, seeds pooled by averaging per-game success,
game-paired bootstrap (10k) of the difference in means, seed-level differences, Holm over the primary set.

Inputs are evaluator jsonl files (stage0.collect_rollouts output: one trajectory per line with
game/group_id and success). For the sealed primary endpoint this module is only called by
`analysis.unseal` after the sha256 manifest check (PREREG §5.3); it can be used directly on
unsealed splits (dev / valid_seen / train-probe).
"""
from __future__ import annotations

import json
from collections import defaultdict

import numpy as np


def per_game(path):
    acc = defaultdict(list)
    for line in open(path):
        r = json.loads(line)
        acc[r["game"] if "game" in r else r["group_id"]].append(float(r["success"]))
    return {g: float(np.mean(v)) for g, v in acc.items()}


def pooled(paths):
    """Average per-game success over seeds (files)."""
    per = [per_game(p) for p in paths]
    games = sorted(set.intersection(*(set(d) for d in per)))
    return {g: float(np.mean([d[g] for d in per])) for g in games}


def paired_diff(a: dict, b: dict, n_boot=10000, seed=0):
    games = sorted(set(a) & set(b))
    x = np.array([a[g] - b[g] for g in games])
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), size=(n_boot, len(x)))
    bs = x[idx].mean(1)
    return dict(n_games=len(games), mean_a=float(np.mean([a[g] for g in games])),
                mean_b=float(np.mean([b[g] for g in games])), diff=float(x.mean()),
                ci95=[float(np.quantile(bs, .025)), float(np.quantile(bs, .975))],
                p_le0=float((bs <= 0).mean()), boot=bs)


def holm(results: dict, alpha=0.05):
    """Holm step-down on one-sided bootstrap p (P[diff<=0]); also Holm-adjusted lower bounds:
    the k-th smallest p gets a one-sided (alpha/(m-k)) lower quantile."""
    names = sorted(results, key=lambda k: results[k]["p_le0"])
    m = len(names)
    out, stop = {}, False
    for k, n in enumerate(names):
        a_k = alpha / (m - k)
        bs = results[n]["boot"]
        lb = float(np.quantile(bs, a_k / 2))          # two-sided (1 - a_k) interval's lower end
        rej = (not stop) and results[n]["p_le0"] < a_k / 2
        stop = stop or not rej
        out[n] = dict(holm_alpha=a_k, holm_lower=lb, beneficial=bool(rej and lb > 0))
    return out


def compare(arms: dict[str, list[str]], pairs: list[tuple[str, str]], n_boot=10000):
    """arms: name -> list of per-seed jsonl paths (same seeds for all arms)."""
    empty = [k for k, v in arms.items() if not v]
    if empty:
        raise ValueError(f"compare(): these arms have no per-seed files: {empty}. An arm "
                         f"with no seeds cannot be compared; drop it from `pairs` and report "
                         f"it as not confirmed (PREREG_v2 §6a).")
    pool = {k: pooled(v) for k, v in arms.items()}
    res = {}
    for a, b in pairs:
        r = paired_diff(pool[a], pool[b], n_boot)
        seeds = []
        for pa, pb in zip(arms[a], arms[b]):
            s = paired_diff(per_game(pa), per_game(pb), 2000)
            s.pop("boot")
            seeds.append(s)
        r["seed_level"] = seeds
        res[f"{a} - {b}"] = r
    h = holm(res)
    for k in res:
        res[k].update(h[k])
        res[k].pop("boot")
    return res
