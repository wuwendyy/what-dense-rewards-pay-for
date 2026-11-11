"""Planner-free parsing of ALFWorld (TextWorld-ALFRED) observations.

Everything here uses only the text the policy itself sees: the task line,
the environment's templated feedback sentences and the action strings.  No
PDDL state, no planner.  This is what the planner-free estimators (E2, E3,
E4, E6) are allowed to read.

Goal templates (ALFWorld 2.x, six task types):
  pick_and_place   put a X in/on Y | put some X on Y
  look_in_light    look at X under the L | examine the X with the L
  clean            put a clean X in Y | clean some X and put it in Y
  heat             put a hot X in Y | heat some X and put it in Y
  cool             put a cool X in Y | cool some X and put it in Y
  pick_two         put two X in Y | find two X and put them in Y
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

TASK_TYPES = ("pick_and_place", "look_in_light", "clean", "heat", "cool", "pick_two")

_GOAL_LINE = re.compile(r"your task is to:\s*(.+?)\s*$", re.IGNORECASE | re.MULTILINE)

_GOAL_PATTERNS: list[tuple[str, re.Pattern]] = [
    ("pick_two", re.compile(r"^(?:put|place) two (?P<obj>\w+) (?:in|on|in/on) (?:the )?(?P<recep>\w+)")),
    ("pick_two", re.compile(r"^find two (?P<obj>\w+) and put them (?:in|on|in/on) (?:the )?(?P<recep>\w+)")),
    ("look_in_light", re.compile(r"^look at (?:a |an |the |some )?(?P<obj>\w+) under the (?P<lamp>\w+)")),
    ("look_in_light", re.compile(r"^examine (?:a |an |the |some )?(?P<obj>\w+) with the (?P<lamp>\w+)")),
    ("clean", re.compile(r"^put (?:a |an |some )?clean (?P<obj>\w+) (?:in|on|in/on) (?:the )?(?P<recep>\w+)")),
    ("clean", re.compile(r"^clean (?:a |an |the |some )?(?P<obj>\w+) and put it (?:in|on|in/on) (?:the )?(?P<recep>\w+)")),
    ("heat", re.compile(r"^put (?:a |an |some )?hot (?P<obj>\w+) (?:in|on|in/on) (?:the )?(?P<recep>\w+)")),
    ("heat", re.compile(r"^heat (?:a |an |the |some )?(?P<obj>\w+) and put it (?:in|on|in/on) (?:the )?(?P<recep>\w+)")),
    ("cool", re.compile(r"^put (?:a |an |some )?cool (?P<obj>\w+) (?:in|on|in/on) (?:the )?(?P<recep>\w+)")),
    ("cool", re.compile(r"^cool (?:a |an |the |some )?(?P<obj>\w+) and put it (?:in|on|in/on) (?:the )?(?P<recep>\w+)")),
    ("pick_and_place", re.compile(r"^put (?:a |an |some |the )?(?P<obj>\w+) (?:in|on|in/on) (?:the )?(?P<recep>\w+)")),
]

PROCESS_VERB = {"clean": "clean", "heat": "heat", "cool": "cool"}


@dataclass(frozen=True)
class Goal:
    task_type: str
    obj: str
    recep: Optional[str] = None  # target receptacle type (None for look_in_light)
    lamp: Optional[str] = None   # desklamp / floorlamp for look_in_light

    @property
    def n_place(self) -> int:
        return 2 if self.task_type == "pick_two" else (0 if self.task_type == "look_in_light" else 1)


def extract_task_line(text: str) -> Optional[str]:
    m = _GOAL_LINE.search(text or "")
    return m.group(1).strip().rstrip(".").strip() if m else None


def parse_goal(task: str) -> Optional[Goal]:
    """Parse a goal sentence (or a whole initial observation) into a Goal."""
    if task is None:
        return None
    line = extract_task_line(task) or task
    line = line.strip().lower().rstrip(".").strip()
    for kind, pat in _GOAL_PATTERNS:
        m = pat.match(line)
        if m:
            d = m.groupdict()
            return Goal(kind, _norm_type(d["obj"]), _norm_type(d.get("recep")), _norm_type(d.get("lamp")))
    return None


def _norm_type(name: Optional[str]) -> Optional[str]:
    if name is None:
        return None
    return name.lower().strip()


def obj_type(instance: str) -> str:
    """'apple 1' -> 'apple'."""
    return re.sub(r"\s*\d+$", "", instance.strip().lower())


# ---- feedback templates -------------------------------------------------
_RX = {
    "arrive": re.compile(r"you arrive at (?:loc \d+|(?:the )?(?P<loc>[a-z]+ \d+))", re.I),
    "take": re.compile(r"you pick up the (?P<o>[a-z]+ \d+) from the (?P<r>[a-z]+ \d+)", re.I),
    "put": re.compile(r"you (?:put|move) the (?P<o>[a-z]+ \d+) (?:in|on|in/on|to) the (?P<r>[a-z]+ \d+)", re.I),
    "heat": re.compile(r"you heat the (?P<o>[a-z]+ \d+) using the (?P<r>[a-z]+ \d+)", re.I),
    "cool": re.compile(r"you cool the (?P<o>[a-z]+ \d+) using the (?P<r>[a-z]+ \d+)", re.I),
    "clean": re.compile(r"you clean the (?P<o>[a-z]+ \d+) using the (?P<r>[a-z]+ \d+)", re.I),
    "lamp_on": re.compile(r"you turn on the (?P<o>[a-z]+ \d+)", re.I),
    "lamp_off": re.compile(r"you turn off the (?P<o>[a-z]+ \d+)", re.I),
    "open": re.compile(r"you open the (?P<r>[a-z]+ \d+)", re.I),
    "close": re.compile(r"you close the (?P<r>[a-z]+ \d+)", re.I),
    "carrying": re.compile(r"you are carrying:? (?P<items>.+?)(?:\.|$)", re.I),
}
_SEE = re.compile(r"you see (?P<items>[^.]*)", re.I)
_ITEM = re.compile(r"(?:a|an|the)\s+([a-z]+ \d+)", re.I)


def visible_instances(obs: str) -> list[str]:
    out: list[str] = []
    for m in _SEE.finditer(obs or ""):
        out.extend(x.lower() for x in _ITEM.findall(m.group("items")))
    return out


def feedback_events(obs: str) -> list[tuple[str, dict]]:
    """Templated confirmation sentences in one observation, in text order."""
    events = []
    for name, rx in _RX.items():
        for m in rx.finditer(obs or ""):
            events.append((m.start(), name, {k: (v.lower() if v else v) for k, v in m.groupdict().items()}))
    events.sort(key=lambda e: e[0])
    return [(n, d) for _, n, d in events]


@dataclass
class TextState:
    """Abstract world state reconstructed from feedback text only."""
    location: Optional[str] = None
    holding: Optional[str] = None                     # instance id, e.g. 'apple 1'
    attrs: dict = field(default_factory=dict)         # instance -> frozenset({'hot','cool','clean'})
    placed: dict = field(default_factory=dict)        # instance -> receptacle instance
    lamp_on: frozenset = frozenset()                  # lamps currently on
    seen_types: frozenset = frozenset()               # object types ever seen (monotone)

    def copy(self) -> "TextState":
        return TextState(self.location, self.holding, dict(self.attrs), dict(self.placed),
                         self.lamp_on, self.seen_types)

    def key(self, goal: Optional[Goal] = None, include_location: bool = True) -> tuple:
        """Hashable state key restricted to goal-relevant facts when a goal is given."""
        attrs = self.attrs
        placed = self.placed
        if goal is not None:
            attrs = {k: v for k, v in attrs.items() if obj_type(k) == goal.obj}
            placed = {k: v for k, v in placed.items() if obj_type(k) == goal.obj}
        return (
            self.location if include_location else None,
            self.holding,
            tuple(sorted((k, tuple(sorted(v))) for k, v in attrs.items())),
            tuple(sorted(placed.items())),
            tuple(sorted(self.lamp_on)),
        )


def step_state(state: TextState, obs: str) -> TextState:
    """Apply one observation's feedback to the abstract state."""
    s = state.copy()
    seen = set(s.seen_types)
    for inst in visible_instances(obs):
        seen.add(obj_type(inst))
    for name, d in feedback_events(obs):
        if name == "arrive" and d.get("loc"):
            s.location = d["loc"]
        elif name == "take":
            s.holding = d["o"]
            s.placed.pop(d["o"], None)
            seen.add(obj_type(d["o"]))
        elif name == "put":
            if s.holding == d["o"]:
                s.holding = None
            s.placed[d["o"]] = d["r"]
        elif name in ("heat", "cool", "clean"):
            cur = set(s.attrs.get(d["o"], frozenset()))
            if name == "heat":
                cur.discard("cool")
                cur.add("hot")
            elif name == "cool":
                cur.discard("hot")
                cur.add("cool")
            else:
                cur.add("clean")
            s.attrs[d["o"]] = frozenset(cur)
        elif name == "lamp_on":
            s.lamp_on = frozenset(set(s.lamp_on) | {d["o"]})
        elif name == "lamp_off":
            s.lamp_on = frozenset(set(s.lamp_on) - {d["o"]})
    s.seen_types = frozenset(seen)
    return s


def state_trace(observations: list[str]) -> list[TextState]:
    """TextState after each observation s_0..s_T."""
    states = []
    s = TextState()
    for obs in observations:
        s = step_state(s, obs)
        states.append(s)
    return states


_PROC_ATTR = {"clean": "clean", "heat": "hot", "cool": "cool"}


def goal_satisfied_instances(goal: Goal, state: TextState) -> int:
    """How many goal-type instances sit in a goal-type receptacle with the required attribute."""
    if goal.recep is None:
        return 0
    need = _PROC_ATTR.get(goal.task_type)
    n = 0
    for inst, recep in state.placed.items():
        if obj_type(inst) == goal.obj and obj_type(recep) == goal.recep:
            if need is None or need in state.attrs.get(inst, frozenset()):
                n += 1
    return n
