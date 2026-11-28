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
            if getattr(self, "fx_split", "train") == "train":
                _STATE["manager"] = self
            else:
                self.fx_val = [dict(game=_game(i), won=False, T=0, done=False, invalid=0) for i in infos]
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
                "fx_game": np.array([_game(i) for i in infos], dtype=object),
            }
            if getattr(self, "fx_split", "train") != "train":
                self.fx_rows = None
                _val_track(self, infos, dones, rewards)
            self.fx_before = after
            self.fx_step += 1
            return nxt, rewards, dones, infos

    return FxAlfWorldEnvironmentManager


def _game(info):
    g = info.get("fx_game", info.get("extra.gamefile"))
    if isinstance(g, str) and "/" in g:
        g = "/".join(g.split("/")[-3:-1])       # <task dir>/<trial dir>
    return None if g is None else str(g)


def _val_track(m, infos, dones, rewards):
    """Per-game dev-eval outcome (Q4 acquisition/retention over training).  Rewritten after every val
    env step so the file is complete whenever validation ends; dev split only (never sealed)."""
    for k, (i, d) in enumerate(zip(infos, dones)):
        v = m.fx_val[k]
        if v["done"]:
            continue
        v["T"] += 1
        v["invalid"] += int(not bool(i.get("is_action_valid", True)))
        v["won"] = v["won"] or bool(i.get("won", False))
        if "fx_score" in i:
            v["score"] = float(i.get("fx_score") or 0.0)
        v["done"] = bool(d)
    cfg = _STATE["config"].fx
    d = os.path.join(cfg.log_dir, "val")
    os.makedirs(d, exist_ok=True)
    tmp = os.path.join(d, f".val_step{_STATE['step']:03d}.tmp")
    with open(tmp, "w") as f:
        for k, v in enumerate(m.fx_val):
            f.write(json.dumps(dict(v, idx=k, step=_STATE["step"])) + "\n")
    os.replace(tmp, os.path.join(d, f"val_step{_STATE['step']:03d}.jsonl"))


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
    va_m.fx_split = "val"
    _STATE["train_envs"] = tr
    return tr_m, va_m


def _make_ws_envs(config):
    from functools import partial
    from agent_system.environments.env_package.webshop import webshop_projection
    from fluxpo_verl.webshop_envs import FxWebshopEnvs
    fx = config.fx
    import agent_system
    ws_dir = fx.get("ws_dir", os.path.join(list(agent_system.__path__)[0],
                                           "environments/env_package/webshop/webshop"))
    group_n = config.env.rollout.n if config.env.rollout.n > 0 else 1
    cpus = config.env.resources_per_worker.get("num_cpus", 0.1)
    tr = FxWebshopEnvs(fx.src_path, ws_dir, config.env.seed, config.data.train_batch_size, group_n, "train", num_cpus=cpus)
    va = FxWebshopEnvs(fx.src_path, ws_dir, config.env.seed + 1000, config.data.val_batch_size, 1,
                       fx.get("val_split", "dev"), num_cpus=cpus, fixed=True)
    M = _fx_manager_cls("webshop")
    proj = partial(webshop_projection)
    _STATE["train_envs"] = tr
    tr_m, va_m = M(tr, proj, config), M(va, proj, config)
    va_m.fx_split = "val"
    return tr_m, va_m


# ------------------------------------------------------------------ advantage
def rows_to_groups(data):
    """Rebuild Trajectory objects from step rows.  Returns (groups, row_index) where
    row_index[(uid, traj_uid, step)] = list of row ids (exact copies)."""
    from fluxpo.types import Trajectory
    nt = data.non_tensor_batch
    uids, tids, steps = nt["uid"], nt["traj_uid"], nt["fx_step"]
    tokens = data.batch["response_mask"].sum(-1).cpu().numpy().astype(np.float64)
    nll = None
    if "old_log_probs" in data.batch.keys():          # mean token NLL of each turn under the rollout policy
        m = data.batch["response_mask"].float()
        nll = (-(data.batch["old_log_probs"].float() * m).sum(-1) / m.sum(-1).clamp(min=1)).cpu().numpy()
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
                                "row_keys": [(u, t, s) for s in ss],
                                "game": str(nt["fx_game"][reps[0]]) if "fx_game" in nt else None,
                                "row_adv": [float(_row_adv(data, rows[(u, t, s)][0])) for s in ss]
                                if "advantages" in data.batch.keys() else None,
                                "nll": [float(nll[rows[(u, t, s)][0]]) for s in ss] if nll is not None else None})
        if _STATE.get("outcome") == "score" and "fx_score" in nt:
            tr.extras["outcome"] = float(np.nanmax([nt["fx_score"][r] for r in reps]))
        groups[u].append(tr)
    return list(groups.values()), rows


def _row_adv(data, r):
    m = data.batch["response_mask"][r]
    return float((data.batch["advantages"][r] * m).sum() / m.sum().clamp(min=1))


def _dump_traj(groups, phis=None, outs=None):
    """Per-trajectory, per-turn record of one training batch -> fx/traj/step_NNN.jsonl.gz
    (training-dynamics analysis: per-game/task curves, advantage geometry, progress vs outcome)."""
    import gzip
    cfg = _STATE["config"].fx
    d = os.path.join(cfg.log_dir, "traj")
    os.makedirs(d, exist_ok=True)
    fl = lambda a: None if a is None else [None if not np.isfinite(x) else round(float(x), 5) for x in np.asarray(a, float)]
    tmp = os.path.join(d, f".step_{_STATE['step']:03d}.tmp")
    with gzip.open(tmp, "wt") as f:
        for gi, g in enumerate(groups):
            for ti, t in enumerate(g):
                rec = dict(step=_STATE["step"], group=gi, uid=t.group_id, game=t.extras.get("game"), task=t.task,
                           success=bool(t.success), outcome=t.extras.get("outcome"), T=t.T,
                           hstar=fl(t.hstar), state_hash=list(map(str, t.extras["state_hash"])),
                           valid=t.extras["valid"], tokens=fl(t.action_tokens), actions=list(map(str, t.actions)),
                           noop=[str(o).strip().lower().startswith("nothing happens") for o in t.observations[1:]])
                if phis is not None:
                    r = phis[gi][ti]
                    rec.update(phi=fl(r.values), phi_complete=bool(r.complete))
                if outs is not None:
                    o = outs[gi]
                    rec.update(adv=fl(o.advantages[ti]), outcome_adv=fl(o.outcome_adv[ti]))
                if t.extras.get("row_adv") is not None:
                    rec.update(adv_native=fl(t.extras["row_adv"]))
                f.write(json.dumps(rec) + "\n")
    os.replace(tmp, os.path.join(d, f"step_{_STATE['step']:03d}.jsonl.gz"))


def _traj_rows(groups, rows):
    """[(trajectory, [row ids per turn])] for every trajectory in the batch."""
    return [(t, [rows[key] for key in t.extras["row_keys"]]) for g in groups for t in g]


def _post_adjust(data, groups, rows, fx, diag):
    """Stage 5 add-ons applied to data.batch['advantages'] after any coupling (also the native GiGPO path):
      native_plus_beta  + beta * p_t (FluxPO bounded progress of the run's estimator, token measure)  [N3]
      tmn               BATON Trajectory Mass Normalization: every trajectory gets equal total loss mass
                        (advantage x mean_j N_j / N_i, N = action tokens of the trajectory)          [B5, N3]
      dapo_rescale      DAPO-lite: rescale so zero-advantage rows do not dilute the token-mean loss  [B6]"""
    import torch
    from couplings import bounded_progress
    adv, mask = data.batch["advantages"], data.batch["response_mask"]
    beta = float(fx.get("native_plus_beta", 0.0) or 0.0)
    if beta > 0:
        est = _STATE["estimator"]
        add = torch.zeros(adv.shape[0], dtype=adv.dtype, device=adv.device)
        for g in groups:
            ps, _ = bounded_progress(g, est.phi_group(g), est.delta_scale, "token")
            for t, p in zip(g, ps):
                for key, val in zip(t.extras["row_keys"], p):
                    for r in rows[key]:
                        add[r] = float(val)
        adv = adv + beta * add.unsqueeze(-1) * mask
        diag["native_plus_beta"] = beta
    if fx.get("tmn", False):
        tr = _traj_rows(groups, rows)
        N = np.array([float(np.sum(t.action_tokens)) for t, _ in tr])
        w = N.mean() / np.maximum(N, 1.0)
        scale = torch.ones(adv.shape[0], dtype=adv.dtype, device=adv.device)
        for (t, rr), wi in zip(tr, w):
            for rs in rr:
                for r in rs:
                    scale[r] = float(wi)
        adv = adv * scale.unsqueeze(-1)
        diag["tmn_weight_cv"] = float(w.std() / max(w.mean(), 1e-9))
    if fx.get("dapo_rescale", False):
        rowmag = (adv.abs() * mask).sum(-1)
        tok = mask.sum(-1).float()
        nz = tok[rowmag > 1e-9].sum()
        f = float(tok.sum() / nz) if nz > 0 else 1.0
        adv = adv * f
        diag["dapo_factor"] = f
    data.batch["advantages"] = adv
    if "returns" in data.batch.keys():
        data.batch["returns"] = adv
    return data


def fx_compute_advantage(data, adv_estimator, *args, **kwargs):
    import torch
    from couplings import batch_diagnostics
    cfg = _STATE["config"].fx
    if cfg.coupling == "native":
        # baseline arms (e.g. GiGPO) use verl-agent's own advantage code unchanged;
        # we only log the same diagnostics (with C0 as the reference decomposition).
        data = _STATE["orig_compute_advantage"](data, adv_estimator, *args, **kwargs)
        if any(cfg.get(k) for k in ("native_plus_beta", "tmn", "dapo_rescale")):
            groups, rows = rows_to_groups(data)
            extra: dict = {}
            data = _post_adjust(data, groups, rows, cfg, extra)
            _STATE["post_diag"] = extra
        _diag_only(data)
        return data
    if "response_mask" not in data.batch:
        from verl.trainer.ppo.ray_trainer import compute_response_mask
        data.batch["response_mask"] = compute_response_mask(data)
    t0 = time.time()
    groups, rows = rows_to_groups(data)
    est, cp = _STATE["estimator"], _STATE["coupling"]
    if hasattr(cp, "begin_batch"):
        cp.begin_batch(groups)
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
    post: dict = {}
    if any(cfg.get(k) for k in ("native_plus_beta", "tmn", "dapo_rescale")):
        data = _post_adjust(data, groups, rows, cfg, post)
    # ---- diagnostics
    diag = batch_diagnostics(groups, outs)
    diag.update(post)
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
    _safe(_dump_traj, groups, phis, outs)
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
    d.update(_STATE.pop("post_diag", {}))
    d.update(step=_STATE["step"], success=float(np.mean([t.success for t in trajs])),
             native_zero_adv_rate=float((a.abs() < 1e-9).float().mean().item()),
             repeated_state_rate=float(np.mean([1 - len(set(t.extras["state_hash"])) / len(t.extras["state_hash"]) for t in trajs])),
             invalid_rate=float(1 - np.mean([v for t in trajs for v in t.extras["valid"]])),
             env_reset_s=_STATE.get("env_reset_s"), env_step_s=_STATE.get("env_step_s"))
    _log(d)
    _safe(_dump_traj, groups, [_STATE["estimator"].phi_group(g) for g in groups], outs)
    _STATE["step"] += 1


def _safe(fn, *a):
    """Logging must never kill a training run."""
    try:
        fn(*a)
    except Exception as e:  # noqa: BLE001
        print(f"[fx] logging error in {fn.__name__}: {e!r}", flush=True)


def _flat_numeric(d, prefix="fx/"):
    out = {}
    for k, v in d.items():
        if isinstance(v, dict):
            out.update(_flat_numeric(v, f"{prefix}{k}/"))
        elif isinstance(v, (bool, int, float, np.integer, np.floating)) and np.isfinite(float(v)):
            out[f"{prefix}{k}"] = float(v)
    return out


def _wandb_log(d):
    """fx diagnostics -> the same WandB run verl logs to, at the step verl is about to log (commit=False merges)."""
    try:
        import wandb
    except ImportError:
        return
    if getattr(wandb, "run", None) is None:
        return
    wandb.log(_flat_numeric(d), step=int(_STATE["step"]) + 1, commit=False)


def _log(d):
    cfg = _STATE["config"].fx
    os.makedirs(cfg.log_dir, exist_ok=True)
    with open(os.path.join(cfg.log_dir, "fx_steps.jsonl"), "a") as f:
        f.write(json.dumps(d, default=lambda x: None) + "\n")
    _safe(_wandb_log, d)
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
