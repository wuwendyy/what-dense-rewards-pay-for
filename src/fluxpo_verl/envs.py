"""verl-agent environment for ALFWorld with explicit, resumable game schedule and h* logging.

Replaces verl-agent's ``build_alfworld_envs``.  Differences:
  * game for (reset #k, group j) = deterministic draw from the manifest split
    seeded by (run seed, k, j) -> after a Slurm requeue the trainer sets
    ``reset_idx`` from the restored global step and the game sequence continues;
  * each step's info carries ``fx_hstar`` (exact distance, instrument only),
    ``fx_state_hash`` and ``fx_cmd`` (the command actually executed);
  * validation games come from 'dev' (held-out train tasks) or 'valid_seen';
    valid_unseen is refused while sealed (envs.alfworld_env.gamefile).
"""
from __future__ import annotations

import hashlib

import numpy as np
import ray


def _seed(*parts) -> int:
    return int.from_bytes(hashlib.sha1("|".join(map(str, parts)).encode()).digest()[:8], "little")


class _Worker:
    def __init__(self, src_path: str, compute_hstar: bool):
        import sys
        if src_path not in sys.path:
            sys.path.insert(0, src_path)
        from envs.alfworld_env import AlfworldTextEnv
        self.env = AlfworldTextEnv(compute_hstar=compute_hstar)
        self.last = None

    def reset(self, gamefile):
        r = self.env.reset(gamefile)
        self.last = r
        return r

    def step(self, cmd):
        if self.last is not None and self.last["done"]:
            return self.last  # finished env: no-op (verl-agent masks inactive rows)
        r = self.env.step(cmd)
        r["cmd"] = cmd
        self.last = r
        return r


class FxAlfworldEnvs:
    def __init__(self, src_path, seed, env_num, group_n, split, compute_hstar, num_cpus=0.1, fixed=False):
        from envs.alfworld_env import game_manifest
        if not ray.is_initialized():
            ray.init()
        self.games = game_manifest()[split]
        self.split = split
        self.seed, self.env_num, self.group_n = seed, env_num, group_n
        self.fixed = fixed            # validation: same game list every time
        self.reset_idx = 0
        self.num_processes = env_num * group_n
        W = ray.remote(num_cpus=num_cpus)(_Worker)
        self.workers = [W.remote(src_path, compute_hstar) for _ in range(self.num_processes)]
        self.prev_admissible_commands = [None] * self.num_processes
        self.current_games = []

    def _pick(self):
        if self.fixed:
            idx = [i % len(self.games) for i in range(self.env_num)]
        else:
            rng = np.random.default_rng(_seed(self.seed, self.split, self.reset_idx))
            idx = rng.choice(len(self.games), size=self.env_num, replace=False).tolist()
        return [self.games[i] for i in idx]

    def _info(self, r, gf):
        return {"won": r["won"], "admissible_commands": r["admissible"], "extra.gamefile": gf,
                "fx_hstar": r["hstar"], "fx_hstar_capped": r.get("hstar_capped", False), "fx_state_hash": r["state_hash"], "fx_cmd": r.get("cmd")}

    def reset(self):
        from envs.alfworld_env import gamefile
        games = self._pick()
        self.reset_idx += 1
        self.current_games = games
        gfs = [gamefile(self.split, games[i // self.group_n]) for i in range(self.num_processes)]
        res = ray.get([w.reset.remote(g) for w, g in zip(self.workers, gfs)])
        infos = [self._info(r, g) for r, g in zip(res, gfs)]
        self.prev_admissible_commands = [r["admissible"] for r in res]
        self._gfs = gfs
        return [r["obs"] for r in res], None, infos

    def step(self, actions):
        assert len(actions) == self.num_processes
        res = ray.get([w.step.remote(a) for w, a in zip(self.workers, actions)])
        obs, rewards, dones, infos = [], [], [], []
        for r, g in zip(res, self._gfs):
            obs.append(r["obs"]); dones.append(r["done"])
            rewards.append(10.0 * float(r["won"]))
            infos.append(self._info(r, g))
        self.prev_admissible_commands = [r["admissible"] for r in res]
        return obs, None, rewards, dones, infos

    @property
    def get_admissible_commands(self):
        return self.prev_admissible_commands

    def close(self):
        for w in self.workers:
            ray.kill(w)
