"""Patches applied inside verl-agent's TaskRunner process (never edits verl-agent files).

1. ``make_envs``  -> fluxpo_verl.envs.make_envs (explicit game schedule, h* logging)
2. per-row fields -> each training row gets fx_step, fx_hstar_before/after,
   fx_hash_before/after, fx_next_obs, fx_cmd (via the env manager + a wrapper on
   rollout_loop.to_list_of_dict, the point where step rows are materialised)
3. ``compute_advantage`` -> when config.fx.coupling is set, rows are regrouped
   into trajectories, the configured estimator gives Phi, the coupling gives a
   per-turn advantage, broadcast over the row's response tokens.  Exact padding
   copies (same traj_uid, same step) share one advantage and their token mass is
   folded (FluxPO token measure).
4. resume: after checkpoint load, env reset counter := global_steps-1, so the
   game sequence continues; at step 1 the rollout-diversity assertion runs.
Per-step diagnostics are written as jsonl to config.fx.log_dir.
"""
from __future__ import annotations

import json
import os
import time
from collections import defaultdict

import numpy as np

_STATE = {"manager": None, "config": None, "estimator": None, "coupling": None, "step": 0}


def _fx_manager_cls(kind="alfworld"):
    from agent_system.environments.env_manager import AlfWorldEnvironmentManager, WebshopEnvironmentManager
    Base = WebshopEnvironmentManager if kind == "webshop" else AlfWorldEnvironmentManager

    class FxAlfWorldEnvironmentManager(Base):
        def reset(self, kwargs):
            t0 = time.time()
            out, infos = super().reset(kwargs)
            _STATE["env_reset_s"] = time.time() - t0
            _STATE["env_step_s"] = 0.0
            self.fx_step = 0
            self.fx_before = [dict(h=i.get("fx_hstar"), s=i.get("fx_state_hash")) for i in infos]
            self.fx_rows = None
            _STATE["manager"] = self
            return out, infos

        def step(self, text_actions):
            t0 = time.time()
            nxt, rewards, dones, infos = super().step(text_actions)
            _STATE["env_step_s"] = _STATE.get("env_step_s", 0.0) + time.time() - t0
            after = [dict(h=i.get("fx_hstar"), s=i.get("fx_state_hash")) for i in infos]
            n = len(infos)
            self.fx_rows = {
                "fx_step": np.full(n, self.fx_step, dtype=np.int64),
                "fx_hstar_before": np.array([np.nan if b["h"] is None else b["h"] for b in self.fx_before], dtype=np.float64),
                "fx_hstar_after": np.array([np.nan if a["h"] is None else a["h"] for a in after], dtype=np.float64),
                "fx_hash_before": np.array([b["s"] for b in self.fx_before], dtype=object),
                "fx_hash_after": np.array([a["s"] for a in after], dtype=object),
                "fx_next_obs": np.array(list(nxt["anchor"]), dtype=object),
                "fx_cmd": np.array([i.get("fx_cmd") for i in infos], dtype=object),
                "fx_task": np.array(list(self.tasks), dtype=object),
                "fx_score": np.array([float(i.get("fx_score", np.nan) or 0.0) for i in infos], dtype=np.float64),
            }
            self.fx_before = after
            self.fx_step += 1
            return nxt, rewards, dones, infos

    return FxAlfWorldEnvironmentManager


def _wrap_to_list_of_dict(orig):
    def to_list_of_dict(batch):
        m = _STATE["manager"]
        if m is not None and m.fx_rows is not None and len(batch) == len(m.fx_rows["fx_step"]):
            for k, v in m.fx_rows.items():
                batch.non_tensor_batch[k] = v
            m.fx_rows = None
        return orig(batch)
    return to_list_of_dict


def _make_envs(config):
    from functools import partial
    if "webshop" in config.env.env_name.lower():
        return _make_ws_envs(config)
    from agent_system.environments.env_package.alfworld import alfworld_projection
    from fluxpo_verl.envs import FxAlfworldEnvs
    fx = config.fx
    group_n = config.env.rollout.n if config.env.rollout.n > 0 else 1
    cpus = config.env.resources_per_worker.get("num_cpus", 0.1)
    tr = FxAlfworldEnvs(fx.src_path, config.env.seed, config.data.train_batch_size, group_n,
                        "rl_train", compute_hstar=True, num_cpus=cpus)
    va = FxAlfworldEnvs(fx.src_path, config.env.seed + 1000, config.data.val_batch_size, 1,
                        fx.get("val_split", "dev"), compute_hstar=False, num_cpus=cpus, fixed=True)
    M = _fx_manager_cls()
    proj = partial(alfworld_projection)
    tr_m, va_m = M(tr, proj, config), M(va, proj, config)
    _STATE["train_envs"] = tr
    return tr_m, va_m


def _make_ws_envs(config):
    from functools import partial
    from agent_system.environments.env_package.webshop import webshop_projection
    from fluxpo_verl.webshop_envs import FxWebshopEnvs
    fx = config.fx
    ws_dir = fx.get("ws_dir", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(
        __import__("agent_system").__file__))), "agent_system/environments/env_package/webshop/webshop"))
    group_n = config.env.rollout.n if config.env.rollout.n > 0 else 1
    cpus = config.env.resources_per_worker.get("num_cpus", 0.1)
    tr = FxWebshopEnvs(fx.src_path, ws_dir, config.env.seed, config.data.train_batch_size, group_n, "train", num_cpus=cpus)
    va = FxWebshopEnvs(fx.src_path, ws_dir, config.env.seed + 1000, config.data.val_batch_size, 1,
                       fx.get("val_split", "dev"), num_cpus=cpus, fixed=True)
    M = _fx_manager_cls("webshop")
    proj = partial(webshop_projection)
    _STATE["train_envs"] = tr
    return M(tr, proj, config), M(va, proj, config)


# ------------------------------------------------------------------ advantage
def rows_to_groups(data):
    """Rebuild Trajectory objects from step rows.  Returns (groups, row_index) where
    row_index[(uid, traj_uid, step)] = list of row ids (exact copies)."""
    from fluxpo.types import Trajectory
    nt = data.non_tensor_batch
    uids, tids, steps = nt["uid"], nt["traj_uid"], nt["fx_step"]
    tokens = data.batch["response_mask"].sum(-1).cpu().numpy().astype(np.float64)
    rows = defaultdict(list)
    for r in range(len(uids)):
        rows[(uids[r], tids[r], int(steps[r]))].append(r)
    traj_steps = defaultdict(list)
    for (u, t, s) in rows:
        traj_steps[(u, t)].append(s)
    groups = defaultdict(list)
    for (u, t), ss in traj_steps.items():
        ss = sorted(ss)
        assert ss == list(range(len(ss))), f"non-contiguous steps for {t}: {ss[:10]}"
        reps = [rows[(u, t, s)][0] for s in ss]
        obs = [nt["anchor_obs"][reps[0]]] + [nt["fx_next_obs"][r] for r in reps]
        h = [nt["fx_hstar_before"][reps[0]]] + [nt["fx_hstar_after"][r] for r in reps]
        sh = [nt["fx_hash_before"][reps[0]]] + [nt["fx_hash_after"][r] for r in reps]
        toks = [float(sum(tokens[c] for c in rows[(u, t, s)])) for s in ss]   # fold padding copies
        tr = Trajectory(str(u), str(t), str(nt["fx_task"][reps[0]]), [str(o) for o in obs],
                        [str(nt["fx_cmd"][r]) for r in reps],
                        bool(float(nt["episode_rewards"][reps[0]]) > 0),
                        hstar=np.asarray(h, dtype=np.float64), action_tokens=[max(1.0, x) for x in toks],
                        extras={"state_hash": sh, "valid": [bool(nt["is_action_valid"][r]) for r in reps],
                                "row_keys": [(u, t, s) for s in ss]})
        if _STATE.get("outcome") == "score" and "fx_score" in nt:
            tr.extras["outcome"] = float(np.nanmax([nt["fx_score"][r] for r in reps]))
        groups[u].append(tr)
    return list(groups.values()), rows


def fx_compute_advantage(data, adv_estimator, *args, **kwargs):
    import torch
    from couplings import batch_diagnostics
    cfg = _STATE["config"].fx
    if cfg.coupling == "native":
        # baseline arms (e.g. GiGPO) use verl-agent's own advantage code unchanged;
        # we only log the same diagnostics (with C0 as the reference decomposition).
        data = _STATE["orig_compute_advantage"](data, adv_estimator, *args, **kwargs)
        _diag_only(data)
        return data
    if "response_mask" not in data.batch:
        from verl.trainer.ppo.ray_trainer import compute_response_mask
        data.batch["response_mask"] = compute_response_mask(data)
    t0 = time.time()
    groups, rows = rows_to_groups(data)
    est, cp = _STATE["estimator"], _STATE["coupling"]
    phis = est.phi_batch(groups)
    outs = [cp(g, ph, delta_scale=est.delta_scale, goal_value=est.goal_value) for g, ph in zip(groups, phis)]
    if hasattr(est, "remember"):
        for g in groups:
            est.remember(g)
    if hasattr(est, "add") and hasattr(est, "fit"):   # E6: online fit on past data only
        est.add([t for g in groups for t in g]); est.fit()
    adv_row = np.zeros(len(data), dtype=np.float32)
    for g, o in zip(groups, outs):
        for t, a in zip(g, o.advantages):
            for key, val in zip(t.extras["row_keys"], a):
                for r in rows[key]:
                    adv_row[r] = val
    mask = data.batch["response_mask"]
    adv = torch.tensor(adv_row, dtype=torch.float32, device=mask.device).unsqueeze(-1) * mask
    data.batch["advantages"] = adv
    data.batch["returns"] = adv
    # ---- diagnostics
    diag = batch_diagnostics(groups, outs)
    cyc_mass, cyc_n, gap = 0.0, 0, []
    for g, ph, o in zip(groups, phis, outs):
        for t, r, pt in zip(g, ph, o.progress_term):
            sh = t.extras["state_hash"]
            first = {}
            for k, key in enumerate(sh):          # closed true-state cycles s_i == s_k, i < k
                if key in first:
                    cyc_mass += float(np.sum(pt[first[key]:k])); cyc_n += 1
                first[key] = k
            h = np.asarray(t.hstar, float)
            if r.complete and np.all(np.isfinite(h)) and h[0] > 0:
                est_net = (r.values[-1] - r.values[0]) / max(abs((est.goal_value if est.goal_value is not None else r.values.max()) - r.values[0]), 1e-9)
                gap.append(est_net - (h[0] - h[-1]) / h[0])
    diag.update(cycle_mass=cyc_mass, n_cycles=cyc_n,
                proxy_true_gap=float(np.mean(gap)) if gap else None)
    trajs = [t for g in groups for t in g]
    h0 = [t.hstar for t in trajs]
    rep = []
    for t in trajs:
        sh = t.extras["state_hash"]
        rep.append(1 - len(set(sh)) / len(sh))
    diag.update(step=_STATE["step"], n_traj=len(trajs), n_groups=len(groups),
                success=float(np.mean([t.success for t in trajs])),
                mean_len=float(np.mean([t.T for t in trajs])),
                mean_len_success=float(np.mean([t.T for t in trajs if t.success])) if any(t.success for t in trajs) else None,
                repeated_state_rate=float(np.mean(rep)),
                invalid_rate=float(1 - np.mean([v for t in trajs for v in t.extras["valid"]])),
                net_hstar_progress=float(np.nanmean([h[0] - h[-1] for h in h0])),
                backtrack_rate=float(np.nanmean(np.concatenate([np.diff(h) > 0 for h in h0]))),
                identical_groups=int(sum(len({tuple(t.actions) for t in g}) == 1 for g in groups if len(g) > 1)),
                adv_time_s=time.time() - t0,
                env_reset_s=_STATE.get("env_reset_s"), env_step_s=_STATE.get("env_step_s"),
                turns=int(max(t.T for t in trajs)))
    _log(diag)
    if _STATE["step"] <= 1 and len(groups) > 1:
        assert diag["identical_groups"] < 0.5 * len(groups), \
            f"rollout diversity assertion failed: {diag['identical_groups']}/{len(groups)} identical groups"
    _STATE["step"] += 1
    return data


def _diag_only(data):
    from couplings import C0, batch_diagnostics
    groups, _ = rows_to_groups(data)
    outs = [C0()(g, _STATE["estimator"].phi_group(g)) for g in groups]
    trajs = [t for g in groups for t in g]
    d = batch_diagnostics(groups, outs)
    adv = data.batch["advantages"]; m = data.batch["response_mask"]
    a = (adv * m).sum(-1) / m.sum(-1).clamp(min=1)
    d.update(step=_STATE["step"], success=float(np.mean([t.success for t in trajs])),
             native_zero_adv_rate=float((a.abs() < 1e-9).float().mean().item()),
             repeated_state_rate=float(np.mean([1 - len(set(t.extras["state_hash"])) / len(t.extras["state_hash"]) for t in trajs])),
             invalid_rate=float(1 - np.mean([v for t in trajs for v in t.extras["valid"]])),
             env_reset_s=_STATE.get("env_reset_s"), env_step_s=_STATE.get("env_step_s"))
    _log(d)
    _STATE["step"] += 1


def _log(d):
    cfg = _STATE["config"].fx
    os.makedirs(cfg.log_dir, exist_ok=True)
    with open(os.path.join(cfg.log_dir, "fx_steps.jsonl"), "a") as f:
        f.write(json.dumps(d, default=lambda x: None) + "\n")
    print("[fx] " + json.dumps({k: d.get(k) for k in ("step", "success", "frac_groups", "zero_advantage_rate",
                                                     "progress_to_outcome_ratio", "min_success_failure_margin",
                                                     "complete_rate", "adv_time_s")}, default=str), flush=True)


def install(config):
    import sys
    sys.path.insert(0, config.fx.src_path)
    import agent_system.environments as E
    import agent_system.multi_turn_rollout.rollout_loop as RL
    import verl.trainer.ppo.ray_trainer as RT
    from couplings import make_coupling
    from estimators import make_estimator
    _STATE["config"] = config
    _STATE["outcome"] = config.fx.get("outcome", "won")
    E.make_envs = _make_envs
    RL.to_list_of_dict = _wrap_to_list_of_dict(RL.to_list_of_dict)
    fx = config.fx
    _STATE["estimator"] = make_estimator(fx.estimator, seed=int(fx.get("seed", 0)))
    ckw = dict(fx.get("coupling_kwargs", {}) or {})
    _STATE["coupling"] = None if fx.coupling == "native" else make_coupling(fx.coupling, **ckw)
    _STATE["orig_compute_advantage"] = RT.compute_advantage
    RT.compute_advantage = fx_compute_advantage
    # resume: continue game schedule
    orig_load = RT.RayPPOTrainer._load_checkpoint

    def _load(self):
        r = orig_load(self)
        env = _STATE.get("train_envs")
        if env is not None and self.global_steps > 0:
            env.reset_idx = self.global_steps          # one train reset per step (val envs separate)
            _STATE["step"] = self.global_steps
            print(f"[fx] resumed at global_step={self.global_steps}; env reset_idx={env.reset_idx}", flush=True)
        return r
    RT.RayPPOTrainer._load_checkpoint = _load
    print(f"[fx] installed estimator={fx.estimator} coupling={fx.coupling} kwargs={ckw}", flush=True)
