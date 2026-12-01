"""Turn-level GAE for the teammate track (Turn-PPO, arXiv 2512.17008; plan: shared/specs/teammate/07_TRACK_PLAN_v1.md B2).

verl-agent stores one row per turn: prompt = history + current observation, response = the action. Its shipped PPO
(`adv_estimator=gae`) writes the whole episode reward onto the last token of *every* turn's row and runs GAE inside
each row, so value never flows from one turn to the next. Here the MDP is the turn sequence of one trajectory:

    v_h      critic value of turn h's state = data.batch["values"][row_h, 0]
             (dp_critic slices values[:, -L-1:-1], so position 0 is the last prompt token, i.e. before any action token)
    r_h      o * 1[h = T-1], with o in {0, 1} the main line's binary outcome; v_T = 0
    delta_h  r_h + gamma * v_{h+1} - v_h
    A_h      delta_h + gamma * lam * A_{h+1}
    R_h      A_h + v_h                     (critic target, before whitening)

A_h is broadcast to every response token of turn h and whitened over the batch exactly as verl's GAE whitens
(verl_F.masked_whiten over response_mask). Every response position of turn h gets the critic target R_h, so verl's
critic loss runs unchanged. Exact padding copies of a row (same uid, traj_uid, step) share one value and one target.

The numpy core (`turn_gae`, `explained_variance`) has no torch/verl dependency and is unit-tested on the Mac;
`apply_turn_gae` / `install` run inside verl-agent's TaskRunner on Babel.
"""
from __future__ import annotations

from typing import Optional, Sequence

import numpy as np


# ------------------------------------------------------------------ numpy core
def turn_gae(values: Sequence[float], outcome: float, gamma: float = 0.99, lam: float = 0.9):
    """Advantages and critic targets for one trajectory of T turns.

    values: v_0..v_{T-1} (critic value of each turn's state). outcome: terminal reward paid on the last turn.
    Returns (adv[T], ret[T], delta[T])."""
    v = np.asarray(values, dtype=np.float64).reshape(-1)
    T = v.size
    if T == 0:
        z = np.zeros(0)
        return z, z, z
    nxt = np.append(v[1:], 0.0)                    # v_T = 0: the episode ends (won, failed or truncated)
    r = np.zeros(T)
    r[-1] = float(outcome)
    delta = r + gamma * nxt - v
    adv = np.zeros(T)
    run = 0.0
    for h in range(T - 1, -1, -1):
        run = delta[h] + gamma * lam * run
        adv[h] = run
    return adv, adv + v, delta


def explained_variance(pred: np.ndarray, target: np.ndarray) -> Optional[float]:
    """1 - Var(target - pred) / Var(target); None if the target is constant."""
    pred, target = np.asarray(pred, float), np.asarray(target, float)
    var = float(np.var(target))
    if target.size < 2 or var < 1e-12:
        return None
    return 1.0 - float(np.var(target - pred)) / var


def turn_diagnostics(trajs, per_traj_values, per_traj_adv, per_traj_delta) -> dict:
    """Track-specific per-step diagnostics (plan B4 T1/T2); merged into the fx record by _diag_only.

    trajs: Trajectory list (needs .success, .group_id); the other three are aligned per-trajectory arrays."""
    o = np.array([1.0 if t.success else 0.0 for t in trajs])
    v0 = np.array([v[0] if len(v) else np.nan for v in per_traj_values])
    allv = np.concatenate([np.asarray(v, float) for v in per_traj_values]) if per_traj_values else np.zeros(0)
    mc = np.concatenate([np.full(len(v), oi) for v, oi in zip(per_traj_values, o)]) if per_traj_values else np.zeros(0)
    adv = np.concatenate([np.asarray(a, float) for a in per_traj_adv]) if per_traj_adv else np.zeros(0)
    dl = np.concatenate([np.asarray(d, float) for d in per_traj_delta]) if per_traj_delta else np.zeros(0)
    # all-fail groups: does the critic still differentiate turns where outcome-only GRPO gives exactly zero?
    by_group: dict = {}
    for i, t in enumerate(trajs):
        by_group.setdefault(t.group_id, []).append(i)
    af = [i for ids in by_group.values() if o[ids].max() == 0 for i in ids]
    af_adv = np.concatenate([np.asarray(per_traj_adv[i], float) for i in af]) if af else np.zeros(0)
    out = {
        "turn_v_mean": float(np.mean(allv)) if allv.size else None,
        "turn_v0_mean": float(np.nanmean(v0)) if v0.size else None,
        "turn_v0_mean_success": float(np.nanmean(v0[o == 1])) if np.any(o == 1) else None,
        "turn_v0_mean_fail": float(np.nanmean(v0[o == 0])) if np.any(o == 0) else None,
        "turn_ev_vs_outcome": explained_variance(allv, mc),           # how well V predicts the trajectory's outcome
        "turn_td_abs_mean": float(np.mean(np.abs(dl))) if dl.size else None,
        "turn_adv_raw_std": float(np.std(adv)) if adv.size else None,
        "turn_allfail_adv_abs_mean": float(np.mean(np.abs(af_adv))) if af_adv.size else None,
        "turn_allfail_frac_traj": len(af) / max(len(trajs), 1),
    }
    return out


# ------------------------------------------------------------------ verl glue (Babel only)
def apply_turn_gae(data, gamma: float = 0.99, lam: float = 0.9) -> dict:
    """Overwrite data.batch['advantages'/'returns'] with turn-level GAE. Returns the diagnostics dict."""
    import torch
    import verl.utils.torch_functional as verl_F
    from fluxpo_verl.patches import rows_to_groups

    if "values" not in data.batch.keys():
        raise RuntimeError("turn_gae needs critic values: launch with algorithm.adv_estimator=gae")
    if "response_mask" not in data.batch.keys():
        from verl.trainer.ppo.ray_trainer import compute_response_mask
        data.batch["response_mask"] = compute_response_mask(data)
    values = data.batch["values"]
    mask = data.batch["response_mask"]
    v_row = values[:, 0].detach().float().cpu().numpy()
    groups, rows = rows_to_groups(data)
    adv_row = np.zeros(len(v_row), dtype=np.float32)
    ret_row = np.zeros(len(v_row), dtype=np.float32)
    trajs, pv, pa, pd = [], [], [], []
    for g in groups:
        for t in g:
            keys = t.extras["row_keys"]
            v = np.array([v_row[rows[k][0]] for k in keys], dtype=np.float64)
            a, ret, d = turn_gae(v, 1.0 if t.success else 0.0, gamma, lam)
            for k, ah, rh in zip(keys, a, ret):
                for r in rows[k]:                    # padding copies share one advantage and one target
                    adv_row[r], ret_row[r] = ah, rh
            trajs.append(t); pv.append(v); pa.append(a); pd.append(d)
    dev = values.device
    adv = torch.tensor(adv_row, dtype=values.dtype, device=dev).unsqueeze(-1) * mask
    ret = torch.tensor(ret_row, dtype=values.dtype, device=dev).unsqueeze(-1) * torch.ones_like(values)
    data.batch["advantages"] = verl_F.masked_whiten(adv, mask) * mask
    data.batch["returns"] = ret
    diag = turn_diagnostics(trajs, pv, pa, pd)
    diag.update(turn_gamma=gamma, turn_lam=lam)
    return diag


def install(config) -> None:
    """Wrap the compute_advantage that fluxpo_verl.patches.install() put in place.  Only acts when +fx.prm=turn_gae;
    then fx.coupling must be 'native' (the main line's install builds no coupling) and the critic must exist."""
    import verl.trainer.ppo.ray_trainer as RT
    from fluxpo_verl import patches as P

    mode = config.fx.get("prm", None)
    if not mode:
        return
    if mode != "turn_gae":
        raise ValueError(f"unknown fx.prm={mode!r}")
    if config.fx.coupling != "native":
        raise ValueError("fx.prm=turn_gae needs fx.coupling=native")
    if config.algorithm.adv_estimator != "gae":
        raise ValueError("fx.prm=turn_gae needs algorithm.adv_estimator=gae (it reads the critic's values)")
    gamma = float(config.fx.get("prm_gamma", 0.99))
    lam = float(config.fx.get("prm_lam", 0.9))

    def compute_advantage(data, adv_estimator, *args, **kwargs):
        diag = apply_turn_gae(data, gamma, lam)
        P._STATE["post_diag"] = diag           # merged into this step's fx record and WandB by _diag_only
        P._diag_only(data)
        return data

    RT.compute_advantage = compute_advantage
    print(f"[prm] installed turn-level GAE (gamma={gamma}, lam={lam}) over the fx native path", flush=True)
