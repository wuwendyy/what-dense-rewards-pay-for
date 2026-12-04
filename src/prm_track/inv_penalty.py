"""Invalid-action penalty for the fx couplings (analysis/babel_prm/REVIEW_2026-12-03.md §2, §8).

Why a hook and not verl-agent's flag: `actor_rollout_ref.actor.use_invalid_action_penalty=True` subtracts its
coefficient from the per-turn reward in `token_level_scores`. Every fx coupling except `native`
(fluxpo_verl.patches.fx_compute_advantage) rebuilds the advantage from trajectory outcome and Phi and never reads
`token_level_scores`, so for C0, C1L and the rest that flag is a silent no-op. It only takes effect for
coupling=native (verl-agent's own advantage code), which is how the literal "verl-agent GRPO as shipped" control runs.

What this adds, when `+fx.inv_kappa=c` is set (c > 0): after the coupling, each turn's advantage becomes

    A_t  <-  A_t - c * (inv_t - mean over all turns of the group of inv)

with inv_t = 1 when the turn's action was invalid (verl-agent's is_action_valid == False). This is the construction of
C1L's anti-loop term (couplings/stage5.py, C1L.compute), centred within the group so it moves credit away from invalid
turns instead of shifting every turn. With c = kappa = 0.15 the two penalties differ only in which turns they hit:
revisits of a state (anti-loop) or invalid actions (this). It applies to every trajectory, including those where a
Phi-using coupling fell back to the outcome advantage, since it does not depend on Phi.

Logged: `inv_rate` (the group's invalid-turn share) in coupling_diag. Like C1L's anti-loop term, the penalty is part of
the non-outcome advantage, so it is included in progress_term and therefore in the cycle_mass diagnostic.
"""
from __future__ import annotations

import numpy as np


def invalid_flags(t) -> np.ndarray:
    v = t.extras.get("valid")
    if v is None or len(v) != t.T:
        raise ValueError(f"{t.traj_id}: extras['valid'] must hold one flag per turn (got {None if v is None else len(v)})")
    return 1.0 - np.asarray(v, dtype=np.float64)


def apply_inv_penalty(group, out, c: float):
    """Subtract c * (inv_t - group mean) from every turn's advantage, in place on `out`. Returns `out`."""
    inv = [invalid_flags(t) for t in group]
    flat = np.concatenate(inv) if inv else np.zeros(0)
    m = float(flat.mean()) if flat.size else 0.0
    out.advantages[:] = [np.asarray(a, dtype=np.float64) - c * (v - m) for a, v in zip(out.advantages, inv)]
    out.diagnostics["inv_rate"] = m
    return out


class InvPenalty:
    """Wraps an fx coupling; forwards everything else (begin_batch, order_preserving, ...) to it."""

    def __init__(self, inner, c: float):
        self.inner, self.c = inner, float(c)
        self.name = f"{inner.name}+inv{self.c:g}"

    def __getattr__(self, k):
        return getattr(self.inner, k)

    def __call__(self, group, phis, **kw):
        group = list(group)
        return apply_inv_penalty(group, self.inner(group, phis, **kw), self.c)


def install(config) -> None:
    c = float(config.fx.get("inv_kappa", 0) or 0)
    if c <= 0:
        return
    import fluxpo_verl.patches as P
    if P._STATE.get("coupling") is None:
        raise ValueError("+fx.inv_kappa needs an fx coupling. For coupling=native use verl-agent's own "
                         "actor_rollout_ref.actor.use_invalid_action_penalty instead.")
    P._STATE["coupling"] = InvPenalty(P._STATE["coupling"], c)
    print(f"[prm] invalid-action penalty on: {P._STATE['coupling'].name}", flush=True)
