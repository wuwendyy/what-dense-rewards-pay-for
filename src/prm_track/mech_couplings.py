"""Mechanism arms for the anti-loop term (analysis/babel_prm/REVIEW_2026-12-03.md, tiers 1-2 of the 12/4 run plan).

C1L's penalty (couplings/stage5.py) fires on any transition into a state key already seen in the trajectory. That mixes
behaviours (STAGE5_MECHANISM.md): steps that leave the state unchanged ("Nothing happens", and look/examine/inventory,
plus clean/cool whose effect the key does not encode) and genuine returns to an earlier different state. The main
line's C1Lret (D55) penalises only the genuine returns. These two arms complete the decomposition:

  C1Lself  penalises only transitions that leave the state key unchanged (key[j+1] == key[j]). Every such transition is
           also a C1L revisit, and C1Lret penalises exactly the other C1L revisits, so the two indicators sum to C1L's:
           the pair splits the anti-loop penalty exactly in two.
  C1Lshuf  placebo: C1L's own indicators, permuted across all turns of the group before centring. Same number of
           penalised turns, same group mean, same magnitude, also a nonzero signal in all-fail groups, but on random
           turns. Tests whether targeting the revisits matters, or any centred per-turn signal of that size would do.

  C1Lrn    genuine returns (as C1Lret) plus steps the environment answers "Nothing happens" (the main line's no-op test,
           fluxpo_verl/patches.py and analysis/patterns.py). Exempts the remaining unchanged-state steps: look, examine,
           inventory, and clean/cool, whose effect the state key does not encode. Added 12/5 after the split showed
           neither half alone works (returns only drove the agent into no-ops): is C1L minus its information-gathering
           penalty as good as C1L?

Same construction as C1L in every other respect: A = A_out + beta p_t - kappa (x_t - group mean of x). Importing this
module registers all three names in couplings.REGISTRY; prm_track.main imports it before the main-line patches build the
coupling. Exploratory arms, outside every pre-registered family.
"""
from __future__ import annotations

import zlib

import numpy as np

from couplings.core import REGISTRY
from couplings.stage5 import C1, C1L, state_keys


def _penalise(adv, kappa, xs):
    flat = np.concatenate(xs) if xs else np.zeros(1)
    m = float(flat.mean()) if flat.size else 0.0
    return [a - kappa * (x - m) for a, x in zip(adv, xs)], m


def revisit_indicators(group):
    """C1L's indicator per trajectory: 1 when the next state key was already seen in this trajectory."""
    out = []
    for t in group:
        ks = state_keys(t)
        seen, lp = {ks[0]}, np.zeros(t.T)
        for j in range(t.T):
            lp[j] = float(ks[j + 1] in seen)
            seen.add(ks[j + 1])
        out.append(lp)
    return out


class C1Lself(C1L):
    """C1L, but the penalty fires only when the transition leaves the state key unchanged."""
    name = "C1Lself"

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        adv, complete, d = C1.compute(self, group, phis, a_out, delta_scale, goal_value)
        xs = []
        for t in group:
            ks = state_keys(t)
            xs.append(np.array([float(ks[j + 1] == ks[j]) for j in range(t.T)]))
        out, m = _penalise(adv, self.kappa, xs)
        return out, complete, {**d, "loop_rate": m}


class C1Lshuf(C1L):
    """Placebo: C1L's revisit indicators permuted across the group's turns (seeded by group id), then centred."""
    name = "C1Lshuf"

    def __init__(self, beta: float = 0.25, kappa: float = 0.15, seed: int = 0, **kw):
        super().__init__(beta=beta, kappa=kappa, **kw)
        self.seed = int(seed)

    def permute(self, group, xs):
        lens = [len(x) for x in xs]
        flat = np.concatenate(xs) if xs else np.zeros(0)
        gid = str(group[0].group_id) if group else ""
        rng = np.random.default_rng([self.seed, zlib.crc32(f"C1Lshuf|{gid}".encode())])
        flat = flat[rng.permutation(flat.size)]
        return np.split(flat, np.cumsum(lens)[:-1]) if lens else []

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        adv, complete, d = C1.compute(self, group, phis, a_out, delta_scale, goal_value)
        real = revisit_indicators(group)
        xs = self.permute(group, real)
        hit = np.concatenate([x * r for x, r in zip(xs, real)]) if xs else np.zeros(1)
        out, m = _penalise(adv, self.kappa, xs)
        return out, complete, {**d, "loop_rate": m, "shuf_on_real_revisit": float(hit.sum() / max(m * hit.size, 1e-9))}


def is_noop(obs) -> bool:
    """The main line's no-op test: the environment answered "Nothing happens"."""
    return str(obs).strip().lower().startswith("nothing happens")


class C1Lrn(C1L):
    """C1L without the information-gathering part: penalise genuine returns and "Nothing happens" steps only."""
    name = "C1Lrn"

    def compute(self, group, phis, a_out, delta_scale, goal_value):
        adv, complete, d = C1.compute(self, group, phis, a_out, delta_scale, goal_value)
        xs, n_info = [], 0
        for t in group:
            ks = state_keys(t)
            seen, x = {ks[0]}, np.zeros(t.T)
            for j in range(t.T):
                changed = ks[j + 1] != ks[j]
                noop = is_noop(t.observations[j + 1])
                x[j] = float((changed and ks[j + 1] in seen) or noop)
                n_info += int(not changed and not noop)
                seen.add(ks[j + 1])
            xs.append(x)
        out, m = _penalise(adv, self.kappa, xs)
        tot = max(sum(t.T for t in group), 1)
        return out, complete, {**d, "loop_rate": m, "info_exempt_rate": n_info / tot}


REGISTRY.update({c.name: c for c in (C1Lself, C1Lshuf, C1Lrn)})
