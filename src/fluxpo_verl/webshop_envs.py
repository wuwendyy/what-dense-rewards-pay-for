"""verl-agent WebShop environment with a deterministic, resumable goal schedule and Phi_env logging.

Replaces ``build_webshop_envs`` (Stage 4, exploratory).  Goal ranges (WebShop session indices):
  train : 1500..6909   (verl-agent trains on 500+, we keep 500..1499 out for dev)
  dev   : 500..627     (first 128 of 500..1499; per-checkpoint evaluation)
  test  : 0..499       (WebShop's standard test goals; end-of-run only)
Each step's info carries fx_hstar := 1 - Phi_env (instrument only; estimators never see it),
fx_state_hash (page text + selected options) and fx_cmd; fx_score is the WebShop task score.
"""
from __future__ import annotations

import hashlib
import os

import numpy as np
import ray

from fluxpo_verl.envs import _seed

RANGES = {"train": (1500, 6910), "dev": (500, 628), "test": (0, 500)}


class _Slot:
    """One rollout slot.  Slots of a worker share one SimServer (products + search index, ~GBs); the
    per-slot session prefix keeps their page state apart while the goal still comes from session_int."""

    def __init__(self, env):
        self.env = env
        self.last = None
        self.idx = None

    def _phi_hash(self, obs):
        from envs.webshop_phi import phi_env
        e = self.env.unwrapped if hasattr(self.env, "unwrapped") else self.env
        sess = e.server.user_sessions.get(e.session) or {}
        key = obs + "|" + repr(sorted((sess.get("options") or {}).items()))
        return phi_env(e), hashlib.sha1(key.encode()).hexdigest()[:16]

    def reset(self, idx):
        e = self.env.unwrapped if hasattr(self.env, "unwrapped") else self.env
        e.server.user_sessions.pop(f"{e.session_prefix}{idx}", None)  # fresh session: same as a new env
        obs, info = self.env.reset(session=idx)
        phi, h = self._phi_hash(obs)
        self.idx = idx
        info = dict(info or {}, available_actions=self.env.get_available_actions(), won=False, fx_game=f"ws{idx}",
                    fx_hstar=1.0 - phi, fx_state_hash=h, fx_cmd=None, fx_score=0.0, task_score=0.0)
        self.last = None
        return obs, info

    def step(self, action):
        if self.last is not None and self.last[2]:
            return self.last
        obs, reward, done, info = self.env.step(action)
        phi, h = (float(reward), "DONE") if done else self._phi_hash(obs)
        info = dict(info or {}, available_actions=self.env.get_available_actions(), task_score=reward, fx_game=f"ws{self.idx}",
                    fx_hstar=1.0 - phi, fx_state_hash=h, fx_cmd=action, fx_score=float(reward))
        won = bool(done and reward == 1.0)
        info["won"] = won
        out = (obs, 10.0 if won else 0.0, bool(done), info)
        self.last = out
        return out


class _WSWorker:
    """Hosts ``n_slots`` environments over a single SimServer (one per process took >1 GB x 256 slots)."""

    def __init__(self, src_path, ws_dir, n_slots):
        import sys
        for p in (src_path, ws_dir):
            if p not in sys.path:
                sys.path.insert(0, p)
        os.chdir(ws_dir)
        import gym
        from web_agent_site.envs import WebAgentTextEnv  # noqa: F401
        kw = dict(observation_mode="text", num_products=None)
        first = gym.make("WebAgentTextEnv-v0", session_prefix="s0_", **kw)
        server = first.unwrapped.server
        self.slots = [_Slot(first)] + [_Slot(gym.make("WebAgentTextEnv-v0", session_prefix=f"s{i}_", server=server, **kw))
                                       for i in range(1, n_slots)]

    def reset(self, idxs):
        return [s.reset(i) for s, i in zip(self.slots, idxs)]

    def step(self, actions):
        return [s.step(a) for s, a in zip(self.slots, actions)]


class FxWebshopEnvs:
    def __init__(self, src_path, ws_dir, seed, env_num, group_n, split, num_cpus=0.1, fixed=False, n_workers=None):
        if not ray.is_initialized():
            ray.init()
        lo, hi = RANGES[split]
        self.goals = list(range(lo, hi))
        self.split, self.seed, self.env_num, self.group_n, self.fixed = split, seed, env_num, group_n, fixed
        self.num_processes = env_num * group_n
        self.reset_idx = 0
        n_workers = min(self.num_processes, n_workers or int(os.environ.get("FX_WS_WORKERS", 6)))
        self._chunks = [c.tolist() for c in np.array_split(np.arange(self.num_processes), n_workers)]
        W = ray.remote(num_cpus=num_cpus)(_WSWorker)
        self._workers = [W.remote(src_path, ws_dir, len(c)) for c in self._chunks]

    def _call(self, method, values):
        parts = ray.get([getattr(w, method).remote([values[i] for i in c]) for w, c in zip(self._workers, self._chunks)])
        return [r for part in parts for r in part]

    def _pick(self):
        if self.fixed:
            return [self.goals[i % len(self.goals)] for i in range(self.env_num)]
        rng = np.random.default_rng(_seed(self.seed, "ws", self.split, self.reset_idx))
        return [self.goals[i] for i in rng.choice(len(self.goals), size=self.env_num, replace=False)]

    def reset(self):
        g = self._pick()
        self.reset_idx += 1
        idx = np.repeat(g, self.group_n).tolist()
        res = self._call("reset", idx)
        return [r[0] for r in res], [r[1] for r in res]

    def step(self, actions):
        assert len(actions) == self.num_processes
        res = self._call("step", list(actions))
        return [r[0] for r in res], [r[1] for r in res], [r[2] for r in res], [r[3] for r in res]

    def close(self):
        for w in self._workers:
            ray.kill(w)
