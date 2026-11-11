"""E1 exact planner, E2 subgoal certificate, E3 stage rules.

E1  Phi(s) = -h*(s), h* = optimal plan length from the PDDL planner (computed
    in the environment worker and attached to the trajectory as ``hstar``).
E2  planner-free ordered-subgoal certificate (re-implementation of the old
    cluster's detector: parse the goal into ordered subgoals, accumulate the
    environment's templated confirmation sentences, Phi = satisfied prefix
    length).  History-based: Phi never decreases, so it is NOT cycle-safe
    (pick up X then put it back leaves the world unchanged but keeps the
    'take' credit).  Measured in Stage 0 as cycle zero-sum violation.
E3  stage rules on the parsed *current* abstract state (holding the target,
    processed, placed, target visible here).  State-based, hence cycle-safe
    with respect to the text-state abstraction.
"""
from __future__ import annotations

import numpy as np

from fluxpo.alfworld_text import (
    Goal, TextState, feedback_events, goal_satisfied_instances, obj_type, parse_goal,
    state_trace, visible_instances,
)
from fluxpo.types import PhiResult, Trajectory

from .base import Estimator, nan_result


def _goal_of(trace: Trajectory) -> Goal | None:
    return parse_goal(trace.task) or parse_goal(trace.observations[0])


class ExactPlanner(Estimator):
    """E1: Phi = -h*(s).  NaN where the planner timed out / was unavailable."""
    name = "E1"
    goal_value = 0.0
    delta_scale = 1.0
    state_based = True

    def phi(self, trace: Trajectory) -> PhiResult:
        if trace.hstar is None:
            return nan_result(trace.T, reason="no_hstar")
        h = np.asarray(trace.hstar, dtype=np.float64)
        return PhiResult(-h, None, {"h0": float(h[0]) if np.isfinite(h[0]) else None})


# ---------------------------------------------------------------- E2
_PROC_EVENT = {"clean": "clean", "heat": "heat", "cool": "cool"}


def _subgoals(goal: Goal) -> list[tuple]:
    o, r = goal.obj, goal.recep
    if goal.task_type == "pick_and_place":
        return [("take", o), ("put", o, r)]
    if goal.task_type in _PROC_EVENT:
        return [("take", o), (_PROC_EVENT[goal.task_type], o), ("put", o, r)]
    if goal.task_type == "pick_two":
        return [("take", o), ("put", o, r), ("take", o), ("put", o, r)]
    if goal.task_type == "look_in_light":
        return [("take", o), ("lamp_on", goal.lamp)]
    return []


def _fact(name: str, d: dict) -> tuple | None:
    if name == "take":
        return ("take", obj_type(d["o"]), d["o"])
    if name == "put":
        return ("put", obj_type(d["o"]), obj_type(d["r"]), d["o"])
    if name in ("heat", "cool", "clean"):
        return (name, obj_type(d["o"]), d["o"])
    if name == "lamp_on":
        return ("lamp_on", obj_type(d["o"]), d["o"])
    return None


def satisfied_prefix(goal: Goal, facts: list[tuple]) -> int:
    """Length of the longest prefix of the ordered subgoals matched, in order,
    by the accumulated facts.  Instance binding: process/put must refer to the
    instance that was taken; pick_two's second pair needs a new instance.
    look_in_light subgoals are unordered (take + lamp in either order)."""
    subs = _subgoals(goal)
    if goal.task_type == "look_in_light":
        took = any(f[0] == "take" and f[1] == goal.obj for f in facts)
        lamp = any(f[0] == "lamp_on" and f[1] == goal.lamp for f in facts)
        return int(took) + int(lamp)
    k = 0
    bound = None          # instance currently bound to the open subgoal chain
    placed = set()
    for f in facts:
        if k >= len(subs):
            break
        want = subs[k]
        if want[0] == "take" and f[0] == "take" and f[1] == want[1] and f[2] not in placed:
            bound = f[2]
            k += 1
        elif want[0] in _PROC_EVENT.values() and f[0] == want[0] and f[2] == bound:
            k += 1
        elif want[0] == "put" and f[0] == "put" and f[1] == want[1] and f[2] == want[2] and f[3] == bound:
            placed.add(bound)
            bound = None
            k += 1
    return k


class SubgoalCertificate(Estimator):
    """E2: Phi(s_t) = (#ordered subgoals certified by feedback up to s_t) / K."""
    name = "E2"
    goal_value = 1.0
    state_based = False

    def __init__(self) -> None:
        self.delta_scale = 0.25

    def phi(self, trace: Trajectory) -> PhiResult:
        goal = _goal_of(trace)
        if goal is None:
            return nan_result(trace.T, reason="goal_unparsed")
        K = max(1, len(_subgoals(goal)))
        facts: list[tuple] = []
        vals = []
        for obs in trace.observations:
            for name, d in feedback_events(obs):
                f = _fact(name, d)
                if f is not None:
                    facts.append(f)
            vals.append(satisfied_prefix(goal, facts) / K)
        return PhiResult(np.asarray(vals), None, {"K": K, "task_type": goal.task_type})


# ---------------------------------------------------------------- E3
_ATTR = {"clean": "clean", "heat": "hot", "cool": "cool"}


def stage_value(goal: Goal, st: TextState, obs: str) -> tuple[float, int]:
    """(stage reached, number of stages K) for the current abstract state."""
    visible = {obj_type(x) for x in visible_instances(obs)}
    holding_t = st.holding is not None and obj_type(st.holding) == goal.obj
    need = _ATTR.get(goal.task_type)
    if goal.task_type == "look_in_light":
        K = 3
        lamp_on = any(obj_type(l) == goal.lamp for l in st.lamp_on)
        if holding_t and lamp_on:
            return 3.0, K
        if holding_t:
            return 2.0, K
        return (1.0 if goal.obj in visible else 0.0), K
    n_placed = goal_satisfied_instances(goal, st)
    if goal.task_type == "pick_two":
        K = 6
        base = 3.0 * min(n_placed, 2)
        if n_placed >= 2:
            return 6.0, K
        if holding_t and st.holding not in st.placed:
            return base + 2.0, K
        return base + (1.0 if goal.obj in visible else 0.0), K
    # single-object tasks: [visible, holding, (processed), placed]
    K = 4 if need else 3
    if n_placed >= 1:
        return float(K), K
    if holding_t:
        if need and need in st.attrs.get(st.holding, frozenset()):
            return float(K - 1), K
        return 2.0, K
    return (1.0 if goal.obj in visible else 0.0), K


class StageRules(Estimator):
    """E3: Phi = completed task stage of the current parsed state / K."""
    name = "E3"
    goal_value = 1.0
    state_based = True

    def __init__(self) -> None:
        self.delta_scale = 0.25

    def phi(self, trace: Trajectory) -> PhiResult:
        goal = _goal_of(trace)
        if goal is None:
            return nan_result(trace.T, reason="goal_unparsed")
        states = state_trace(trace.observations)
        vals, K = [], 1
        for st, obs in zip(states, trace.observations):
            v, K = stage_value(goal, st, obs)
            vals.append(v)
        return PhiResult(np.asarray(vals) / K, None, {"K": K, "task_type": goal.task_type})
