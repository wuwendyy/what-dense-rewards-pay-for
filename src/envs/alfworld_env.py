"""ALFWorld text environment with explicit game selection, exact h* and state hashes.

* Game choice is explicit (``reset(gamefile)``), so the driver decides which
  game every group plays from (run seed, step, group index): resuming after a
  Slurm requeue replays the same game sequence, and splits are controlled by a
  manifest (``game_manifest``).
* Each step returns the true-state hash and, if enabled, the exact unit-cost
  distance h* (``envs.alfworld_hstar``).  h* is a *measurement instrument*
  (DECISIONS D5): planner-free estimators never read it.
* ``valid_unseen`` is refused unless FLUXPO_UNSEAL=1 (set only after the
  preregistration is committed and training is frozen).
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
from typing import Optional

ALF = os.environ.get("ALFWORLD_DATA", f"/data/user_data/{os.environ.get('USER')}/fluxpo_work/alfworld_data")
SPLITS = ("train", "valid_seen", "valid_unseen")


def _h(s: str) -> int:
    return int.from_bytes(hashlib.sha1(s.encode()).digest()[:8], "little")


def game_manifest(dev_frac: float = 0.06) -> dict:
    """Deterministic split of the train games into rl_train / dev (held out for model selection).

    Game ids are relative paths '<task-folder>/<trial>'."""
    games = sorted(glob.glob(f"{ALF}/json_2.1.1/train/*/*/game.tw-pddl"))
    rel = [os.path.relpath(os.path.dirname(g), f"{ALF}/json_2.1.1/train") for g in games]
    # split by task folder (scene/object/recep), so dev games are not trials of an rl_train task
    folders = sorted({r.split("/")[0] for r in rel})
    dev_folders = {f for f in folders if (_h("dev|" + f) % 10_000) / 10_000 < dev_frac}
    out = {"rl_train": [r for r in rel if r.split("/")[0] not in dev_folders],
           "dev": [r for r in rel if r.split("/")[0] in dev_folders]}
    vs = sorted(glob.glob(f"{ALF}/json_2.1.1/valid_seen/*/*/game.tw-pddl"))
    out["valid_seen"] = [os.path.relpath(os.path.dirname(g), f"{ALF}/json_2.1.1/valid_seen") for g in vs]
    return out


def gamefile(split: str, game_id: str) -> str:
    if split == "valid_unseen" and os.environ.get("FLUXPO_UNSEAL") != "1":
        raise PermissionError("valid_unseen is sealed until the preregistration is frozen")
    sp = "train" if split in ("rl_train", "dev") else split
    return f"{ALF}/json_2.1.1/{sp}/{game_id}/game.tw-pddl"


class AlfworldTextEnv:
    def __init__(self, compute_hstar: bool = True):
        self.compute_hstar = compute_hstar
        self.env = None
        self.goal = None
        self.gamefile: Optional[str] = None

    def _infos(self):
        import textworld
        return textworld.EnvInfos(won=True, admissible_commands=True, facts=True, extras=["gamefile"])

    def reset(self, gamefile_path: str) -> dict:
        import textworld
        from alfworld.agents.environment.alfred_tw_env import AlfredDemangler, AlfredInfos
        from envs.alfworld_hstar import goal_from_gamefile
        if self.env is not None:
            self.env.close()
        self.gamefile = gamefile_path
        self.goal = goal_from_gamefile(gamefile_path)
        self.env = textworld.start(gamefile_path, self._infos(), wrappers=[AlfredDemangler(), AlfredInfos])
        st = self.env.reset()
        return self._pack(st, done=False)

    def step(self, command: str) -> dict:
        st, _, done = self.env.step(command)
        return self._pack(st, done=bool(done or st["won"]))

    def _pack(self, st, done: bool) -> dict:
        from envs.alfworld_hstar import STATS, World, hstar
        w = World(st["facts"])
        h = None
        capped0 = STATS["capped"]
        if self.compute_hstar:
            h = 0 if st["won"] else hstar(w, self.goal)
        return {
            "obs": st.feedback,
            "admissible": [c for c in st["admissible_commands"] if c != "help"],
            "won": bool(st["won"]),
            "done": done,
            "hstar": h,
            "hstar_capped": STATS["capped"] > capped0,
            "state_hash": hashlib.sha1(json.dumps(w.key(), default=str).encode()).hexdigest()[:16],
        }

    def close(self):
        if self.env is not None:
            self.env.close()
            self.env = None
