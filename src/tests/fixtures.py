"""Synthetic ALFWorld-style trajectories for unit tests."""
from __future__ import annotations

import numpy as np

from fluxpo.types import Trajectory

INIT = ("-= Welcome to TextWorld, ALFRED! =-\n\nYou are in the middle of a room. Looking quickly "
        "around you, you see a countertop 1, a fridge 1, a microwave 1, and a cabinet 1.\n\n"
        "Your task is to: {task}.")


def traj(task, steps, success, gid="g", tid="t", hstar=None, tokens=None, **extras):
    """steps: list of (action, observation-after)."""
    obs = [INIT.format(task=task)] + [o for _, o in steps]
    acts = [a for a, _ in steps]
    return Trajectory(gid, tid, task, obs, acts, success, hstar=hstar,
                      action_tokens=tokens, extras=dict(extras))


HEAT_SUCCESS = [
    ("go to countertop 1", "You arrive at countertop 1. On the countertop 1, you see a apple 1, and a mug 2."),
    ("take apple 1 from countertop 1", "You pick up the apple 1 from the countertop 1."),
    ("go to microwave 1", "You arrive at microwave 1. The microwave 1 is closed."),
    ("heat apple 1 with microwave 1", "You heat the apple 1 using the microwave 1."),
    ("go to fridge 1", "You arrive at fridge 1. The fridge 1 is closed."),
    ("move apple 1 to fridge 1", "You move the apple 1 to the fridge 1."),
]

# pick up the apple and put it back where it was: a closed abstract-state cycle
CYCLE = [
    ("go to countertop 1", "You arrive at countertop 1. On the countertop 1, you see a apple 1, and a mug 2."),
    ("take apple 1 from countertop 1", "You pick up the apple 1 from the countertop 1."),
    ("move apple 1 to countertop 1", "You move the apple 1 to the countertop 1."),
    ("go to cabinet 1", "You arrive at cabinet 1. The cabinet 1 is closed."),
]

WANDER = [
    ("go to cabinet 1", "You arrive at cabinet 1. The cabinet 1 is closed."),
    ("open cabinet 1", "Nothing happens."),
    ("go to countertop 1", "You arrive at countertop 1. On the countertop 1, you see a apple 1, and a mug 2."),
]


def random_group(rng, G=8, gid="g", p_success=0.5, missing=0.0, T_range=(3, 12), with_tokens=True):
    """Random group with integer potentials (as -h*) and token counts; text is generic."""
    out = []
    for i in range(G):
        T = int(rng.integers(*T_range))
        h0 = int(rng.integers(3, 9))
        h = [h0]
        for _ in range(T):
            h.append(max(0, h[-1] + int(rng.choice([-1, -1, 0, 1, 2]))))
        h = np.array(h, dtype=float)
        if missing and rng.random() < missing:
            h[rng.integers(0, T + 1)] = np.nan
        steps = [(f"a{k}", f"You arrive at loc {k}.") for k in range(T)]
        toks = list(rng.integers(5, 120, size=T)) if with_tokens else None
        out.append(traj("put a hot apple in fridge", steps, bool(rng.random() < p_success),
                        gid=gid, tid=f"{gid}-{i}", hstar=h, tokens=toks))
    return out
