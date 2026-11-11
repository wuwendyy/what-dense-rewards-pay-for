"""Validate the fast exact h* solver against TextWorld's Fast Downward replanner.

For random train games, take a random walk (admissible commands, biased toward
goal-relevant commands so that held objects / opened receptacles / processed
objects occur), and at sampled states compare
  ours  = alfworld_hstar.hstar(World(facts), goal)
  fd    = len(policy_commands)            (TextWorld replan; A* over full PDDL)
Writes a JSON summary with agreement rate, mismatches and timing.

Usage: python -m envs.validate_hstar --n-games 60 --states-per-game 6 --out results/babel/env/hstar_validation.json
Only the train split is used.
"""
from __future__ import annotations

import argparse
import glob
import json
import multiprocessing as mp
import os
import random
import time

ALF = os.environ.get("ALFWORLD_DATA", "/data/user_data/wendywu2/fluxpo_work/alfworld_data")


def run_game(args):
    gf, seed, n_states, walk_len = args
    import textworld
    from alfworld.agents.environment.alfred_tw_env import AlfredDemangler, AlfredInfos
    from envs.alfworld_hstar import World, goal_from_gamefile, hstar
    rng = random.Random(seed)
    goal = goal_from_gamefile(gf)
    infos = textworld.EnvInfos(won=True, admissible_commands=True, facts=True, policy_commands=True)
    env = textworld.start(gf, infos, wrappers=[AlfredDemangler(), AlfredInfos])
    st = env.reset()
    sample_at = set(rng.sample(range(walk_len + 1), min(n_states, walk_len + 1)))
    rows = []
    obj = goal.otype.replace("type", "")
    for k in range(walk_len + 1):
        if k in sample_at:
            t0 = time.time(); ours = hstar(World(st["facts"]), goal); t_ours = time.time() - t0
            fd = len(st["policy_commands"]) if not st["won"] else 0
            rows.append(dict(game=gf, step=k, ours=ours, fd=fd, won=bool(st["won"]), t_ours=t_ours,
                             held=World(st["facts"]).held))
        if st["won"]:
            break
        cmds = [c for c in st["admissible_commands"] if c not in ("help", "look", "inventory")]
        rel = [c for c in cmds if obj in c or any(w in c for w in ("open", "heat", "cool", "clean", "use", "move"))]
        pool = rel if (rel and rng.random() < 0.5) else cmds
        # follow the planner sometimes so that later stages are reached
        if st["policy_commands"] and rng.random() < 0.35:
            cmd = st["policy_commands"][0]
        else:
            cmd = rng.choice(pool)
        st, _, _ = env.step(cmd)
    env.close()
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-games", type=int, default=60)
    ap.add_argument("--states-per-game", type=int, default=6)
    ap.add_argument("--walk-len", type=int, default=20)
    ap.add_argument("--procs", type=int, default=os.cpu_count())
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    games = sorted(glob.glob(f"{ALF}/json_2.1.1/train/*/*/game.tw-pddl"))
    rng = random.Random(a.seed)
    pick = rng.sample(games, a.n_games)
    jobs = [(g, a.seed * 1000 + i, a.states_per_game, a.walk_len) for i, g in enumerate(pick)]
    t0 = time.time()
    with mp.get_context("spawn").Pool(a.procs) as pool:
        rows = [r for rs in pool.imap_unordered(run_game, jobs) for r in rs]
    agree = [r for r in rows if r["ours"] == r["fd"]]
    lower = [r for r in rows if r["ours"] is not None and r["ours"] < r["fd"]]
    higher = [r for r in rows if r["ours"] is None or r["ours"] > r["fd"]]
    summary = dict(
        n_states=len(rows), n_games=len({r["game"] for r in rows}),
        agreement=len(agree) / max(1, len(rows)),
        ours_lower_than_fd=len(lower), ours_higher_than_fd_or_none=len(higher),
        held_states=sum(r["held"] is not None for r in rows),
        mean_time_ours_s=sum(r["t_ours"] for r in rows) / max(1, len(rows)),
        wall_s=time.time() - t0,
        mismatches=[r for r in rows if r["ours"] != r["fd"]][:50],
        hstar_hist={str(k): sum(1 for r in rows if r["fd"] == k) for k in sorted({r["fd"] for r in rows})},
    )
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(summary, open(a.out, "w"), indent=1, default=str)
    print(json.dumps({k: v for k, v in summary.items() if k != "mismatches"}, indent=1))


if __name__ == "__main__":
    main()
