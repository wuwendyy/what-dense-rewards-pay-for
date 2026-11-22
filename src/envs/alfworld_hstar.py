"""Fast exact unit-cost distance-to-goal h*(s) for ALFWorld (TextWorld PDDL).

TextWorld's built-in replanner (Fast Downward, A* with h_max) takes 0.5-20 s
per state on ALFWorld problems because it grounds and searches the full
problem.  Here we run breadth-first search on a *goal-relevant projection* of
the same PDDL dynamics (alfred.pddl), which is exact because the dropped
parts cannot shorten a plan:

  * objects of other types never enter the goal and never block anything
    (receptacles have no capacity in this domain: ``full`` is commented out),
    so the only way they matter is if the agent is holding one; that object is
    kept in the projection so the plan pays for putting it down;
  * close / look / examine / inventory / slice never help reach the goal;
  * process actions other than the one the task needs (e.g. cooling in a heat
    task) only remove goal attributes;
  * opening a receptacle is modelled only where it can matter (receptacles
    holding a goal-type object, goal receptacles, or any receptacle while the
    hand holds a non-target object that must be put down).

Every action has unit cost (the PDDL problems declare no :metric, so the
planner is unit-cost too).  ``h*(s)`` is the number of commands of a shortest
plan.  Correctness is checked against the Fast Downward planner on sampled
states by ``src/envs/validate_hstar.py`` (results in results/babel/env/).
"""
from __future__ import annotations

import os
import re
from collections import deque
from dataclasses import dataclass
from typing import Iterable, Optional

TASK_OF_FOLDER = {
    "pick_and_place_simple": "pick_and_place",
    "look_at_obj_in_light": "look_in_light",
    "pick_clean_then_place_in_recep": "clean",
    "pick_heat_then_place_in_recep": "heat",
    "pick_cool_then_place_in_recep": "cool",
    "pick_two_obj_and_place": "pick_two",
}
_ATTR = {"clean": "isclean", "heat": "ishot", "cool": "iscool"}
_APPLIANCE = {"clean": "sinkbasintype", "heat": "microwavetype", "cool": "fridgetype"}
_ABLE = {"clean": "cleanable", "heat": "heatable", "cool": "coolable"}


@dataclass(frozen=True)
class GoalSpec:
    task: str            # one of TASK_OF_FOLDER values
    otype: str           # e.g. 'appletype'
    rtype: Optional[str]  # e.g. 'countertoptype' (None for look_in_light)
    lamp: Optional[str]  # 'desklamptype' / 'floorlamptype' for look_in_light


def goal_from_gamefile(gamefile: str) -> GoalSpec:
    """Parse '<task>-<Obj>-<MovableRecep>-<Recep>-<scene>' from the game folder name."""
    folder = os.path.basename(os.path.dirname(os.path.dirname(os.path.abspath(gamefile))))
    parts = folder.split("-")
    task = TASK_OF_FOLDER[parts[0]]
    obj, recep = parts[1].lower() + "type", parts[3].lower() + "type"
    if task == "look_in_light":
        return GoalSpec(task, obj, None, recep)
    return GoalSpec(task, obj, recep, None)


def _n(x: str) -> str:
    return x.strip().lower()


class World:
    """Static + dynamic facts parsed from a TextWorld fact list."""

    def __init__(self, facts: Iterable):
        self.agent_loc = None
        self.rec_loc: dict[str, str] = {}
        self.in_rec: dict[str, set] = {}   # PDDL allows an object in several receptacles
        self.otype: dict[str, str] = {}
        self.rtype: dict[str, str] = {}
        self.cancontain: set = set()
        self.props: dict[str, set] = {k: set() for k in (
            "openable", "opened", "pickupable", "heatable", "coolable", "cleanable",
            "toggleable", "ishot", "iscool", "isclean", "istoggled", "holds")}
        for f in facts:
            name = f.name.lower()
            args = [_n(v.name) for v in f.arguments]
            if name == "atlocation":
                self.agent_loc = args[1]
            elif name == "receptacleatlocation":
                self.rec_loc[args[0]] = args[1]
            elif name == "inreceptacle":
                self.in_rec.setdefault(args[0], set()).add(args[1])
            elif name == "objecttype":
                self.otype[args[0]] = args[1]
            elif name == "receptacletype":
                self.rtype[args[0]] = args[1]
            elif name == "cancontain":
                self.cancontain.add((args[0], args[1]))
            elif name == "holds":
                self.props["holds"].add(args[1])
            elif name in self.props:
                self.props[name].add(args[0])
        self.loc_recs: dict[str, list] = {}
        for r, l in self.rec_loc.items():
            self.loc_recs.setdefault(l, []).append(r)
        self.held = next(iter(self.props["holds"]), None)

    def key(self) -> tuple:
        """Hashable true-state key (for cycle detection)."""
        return (self.agent_loc, self.held, tuple(sorted((o, tuple(sorted(r))) for o, r in self.in_rec.items())),
                tuple(sorted(self.props["opened"])),
                tuple(sorted(self.props["ishot"])), tuple(sorted(self.props["iscool"])),
                tuple(sorted(self.props["isclean"])), tuple(sorted(self.props["istoggled"])))


MAX_STATES = int(__import__("os").environ.get("FX_HSTAR_MAX_STATES", 400_000))
STATS = {"calls": 0, "capped": 0}


def hstar(world: World, goal: GoalSpec, max_depth: int = 60, max_states: Optional[int] = None) -> Optional[int]:
    """Exact shortest number of commands to reach the goal.

    None if > max_depth, or if the breadth-first search exceeds ``max_states`` visited states (D16: an uncapped
    search on a few ALFWorld states grew a single env worker to ~190 GB and OOM-killed Stage 2 jobs)."""
    max_states = MAX_STATES if max_states is None else max_states
    STATS["calls"] += 1
    W = world
    targets = sorted(o for o, t in W.otype.items() if t == goal.otype)
    held0 = W.held
    rel = list(targets)
    if held0 is not None and held0 not in rel:
        rel.append(held0)
    idx = {o: i for i, o in enumerate(rel)}
    tset = set(targets)
    attr = _ATTR.get(goal.task)
    lamps = [o for o, t in W.otype.items() if goal.lamp and t == goal.lamp and o in W.props["toggleable"]]
    appl_locs = set()
    if goal.task in _APPLIANCE:
        appl_locs = {W.rec_loc[r] for r, t in W.rtype.items() if t == _APPLIANCE[goal.task] and r in W.rec_loc}
    goal_recs = {r for r, t in W.rtype.items() if goal.rtype and t == goal.rtype}
    openable = W.props["openable"]

    # initial dynamic state
    # place = (held?, frozenset of receptacles the object is in)
    place0 = tuple((o == held0, frozenset(W.in_rec.get(o, ()))) for o in rel)
    attr0 = tuple(attr is not None and o in W.props[attr] for o in targets)
    opened0 = frozenset(W.props["opened"])
    toggled0 = any(l in W.props["istoggled"] for l in lamps)
    start = (W.agent_loc, idx.get(held0, -1), place0, attr0, opened0, toggled0)

    def is_goal(s) -> bool:
        loc, h, place, at, opened, tog = s
        if goal.task == "look_in_light":
            if not (h >= 0 and rel[h] in tset and tog):
                return False
            return any(W.rec_loc.get(r) == loc for l in lamps for r in W.in_rec.get(l, ()))
        counts: dict = {}
        for i, o in enumerate(targets):
            if attr is not None and not at[i]:
                continue
            for r in place[i][1]:
                if r in goal_recs:
                    counts[r] = counts.get(r, 0) + 1
        need = 2 if goal.task == "pick_two" else 1
        return any(c >= need for c in counts.values())

    if is_goal(start):
        return 0
    locs = sorted(W.loc_recs)
    seen = {start}
    frontier = deque([(start, 0)])
    while frontier:
        s, d = frontier.popleft()
        if d >= max_depth:
            continue
        loc, h, place, at, opened, tog = s
        here = W.loc_recs.get(loc, [])
        succ = []
        # go to
        for l in locs:
            if l != loc:
                succ.append((l, h, place, at, opened, tog))
        holding_other = h >= 0 and rel[h] not in tset
        # open
        for r in here:
            if r in openable and r not in opened:
                relevant = (r in goal_recs or holding_other or
                            any(r in place[i][1] for i in range(len(rel))))
                if relevant:
                    succ.append((loc, h, place, at, opened | {r}, tog))
        accessible = [r for r in here if r not in openable or r in opened]
        # take (goal-type objects only)
        if h < 0:
            for i, o in enumerate(rel):
                if o in tset and o in W.props["pickupable"]:
                    for r in place[i][1]:
                        if r in accessible:
                            p = list(place); p[i] = (True, place[i][1] - {r})
                            succ.append((loc, i, tuple(p), at, opened, tog))
        else:
            o = rel[h]
            # put the held object into any accessible receptacle that can contain it
            for r in accessible:
                if (W.rtype.get(r), W.otype.get(o)) in W.cancontain:
                    p = list(place); p[h] = (False, place[h][1] | {r})
                    succ.append((loc, -1, tuple(p), at, opened, tog))
            # process
            if attr is not None and o in tset and loc in appl_locs and o in W.props[_ABLE[goal.task]]:
                i = targets.index(o)
                if not at[i]:
                    a = list(at); a[i] = True
                    succ.append((loc, h, place, tuple(a), opened, tog))
        # toggle a goal lamp here
        if lamps and not tog:
            if any(W.rec_loc.get(r) == loc for l in lamps for r in W.in_rec.get(l, ())):
                succ.append((loc, h, place, at, opened, True))
        for n in succ:
            if n not in seen:
                if is_goal(n):
                    return d + 1
                seen.add(n)
                frontier.append((n, d + 1))
        if len(seen) > max_states:
            STATS["capped"] += 1
            return None
    return None
