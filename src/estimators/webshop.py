"""Planner-free WebShop progress estimators (Stage 0/4, exploratory; DECISIONS N4).

They read only what the agent sees: the instruction text, the page text and its own actions.
The hidden goal attributes and the reward function are NOT used; those define the instrument
Phi_env (envs/webshop_phi.py) against which these are audited.

W3 (stage rules, E3 analogue, state-based):
  start                 0
  results page          .2 + .2 * best title match among listed products
  item page / subpages  .5 + .2 * title match + .3 * fraction of the instruction's option
                        values (visible on the page) that are currently selected
  after 'buy now'       value of the item state it bought from
W2 (certificate, E2 analogue, high precision): (1[results with a title match >= .5] +
  1[item with title match >= .5] + 1[every instruction option on the page is selected]) / 3.
Title match = |title tokens ∩ instruction tokens| / |title tokens| (content tokens only).
"""
from __future__ import annotations

import re

import numpy as np

from fluxpo.types import PhiResult, Trajectory

from .base import Estimator

_STOP = set("a an and the of for with in on to is are be me find i want need looking please that this "
            "it its my by or as at from price lower than dollars less under up pack count".split())
_TOK = re.compile(r"[a-z0-9]+(?:[-'][a-z0-9]+)*")


def toks(s: str) -> set[str]:
    return {w for w in _TOK.findall(s.lower()) if w not in _STOP and not w.replace(".", "").isdigit()}


def _parts(obs: str) -> list[str]:
    return [p.strip().strip("'").strip() for p in obs.split("[SEP]")]


def page_kind(obs: str) -> str:
    ps = _parts(obs)
    low = [p.lower() for p in ps]
    if "buy now" in low:
        return "item"
    if any(p.startswith("page ") and "total results" in p for p in low):
        return "results"
    if "< prev" in low and "back to search" in low:
        return "subpage"
    if low == ["search"] or (len(low) <= 2 and "search" in low):
        return "start"
    return "other"


def _results_titles(obs: str) -> list[str]:
    ps = _parts(obs)
    out = []
    for i, p in enumerate(ps):
        if re.fullmatch(r"[A-Z0-9]{10}", p) and i + 1 < len(ps):
            out.append(ps[i + 1])
    return out


def _item_parse(obs: str) -> tuple[str, list[str]]:
    """(title, option values) from an item page."""
    ps = _parts(obs)
    try:
        j = next(i for i, p in enumerate(ps) if p.lower().startswith("price:"))
    except StopIteration:
        return "", []
    title = ps[j - 1] if j >= 1 else ""
    try:
        k = [p.lower() for p in ps].index("< prev")
    except ValueError:
        k = 0
    opts = [p.lower() for p in ps[k + 1:j - 1]]
    return title, opts


def match(title: str, task_t: set[str]) -> float:
    tt = toks(title)
    return len(tt & task_t) / len(tt) if tt else 0.0


_GROUPS = {"color", "size", "style", "fit type", "flavor", "flavor name", "pattern", "material", "scent", "capacity",
           "item package quantity", "number of items", "size name", "color name", "style name", "pattern name"}


def _wanted(opts: list[str], task_low: str) -> set[str]:
    """Option values on the page that the instruction names (word-bounded; '-' counts as a word char
    so 'large' does not match 'x-large'); option-group headers ('color', 'size', ...) are excluded."""
    out = set()
    for o in opts:
        if not o or o in _GROUPS:
            continue
        hits = [m for m in re.finditer(r"(?<![a-z0-9-])" + re.escape(o) + r"(?![a-z0-9-])", task_low)]
        if hits and not all(task_low[m.end():m.end() + 2].lstrip().startswith(":") for m in hits):
            out.add(o)
    return out


def _click_target(a: str) -> str | None:
    m = re.match(r"\s*click\[(.*)\]\s*$", a.strip(), re.S | re.I)
    return m.group(1).strip().lower() if m else None


def trace_features(trace: Trajectory):
    """Per-state dicts: kind, title match, best results match, option fraction, wanted count."""
    task_t, task_low = toks(trace.task), trace.task.lower()
    feats = []
    item_title, opts, sel = "", [], set()
    last_item = None
    for t, obs in enumerate(trace.observations):
        kind = page_kind(obs)
        prev_a = trace.actions[t - 1] if t >= 1 else ""
        bought = (_click_target(prev_a) or "") == "buy now"
        if kind == "item":
            title, o = _item_parse(obs)
            if title != item_title:
                sel = set()
            item_title, opts = title, o
            c = _click_target(prev_a)
            if c is not None and c in opts:
                sel.add(c)
        elif kind in ("results", "start"):
            item_title, opts, sel = "", [], set()
        w = _wanted(opts, task_low) if item_title else set()
        f = dict(kind=kind, bought=bought,
                 tmatch=match(item_title, task_t) if item_title else 0.0,
                 rmatch=max((match(x, task_t) for x in _results_titles(obs)), default=0.0) if kind == "results" else 0.0,
                 opt_frac=(len(sel & w) / len(w)) if w else 1.0, n_wanted=len(w))
        if bought and last_item is not None:
            f = dict(last_item, bought=True)
        if kind in ("item", "subpage") and item_title:
            last_item = f
        feats.append(f)
    return feats


class WebStageRules(Estimator):
    name = "W3"
    goal_value = 1.0
    state_based = True

    def __init__(self) -> None:
        self.delta_scale = 0.2

    def phi(self, trace: Trajectory) -> PhiResult:
        vals = []
        prev = 0.0
        for f in trace_features(trace):
            if f["kind"] == "start":
                v = 0.0
            elif f["kind"] == "results":
                v = 0.2 + 0.2 * f["rmatch"]
            elif f["kind"] in ("item", "subpage") or f["bought"]:
                v = 0.5 + 0.2 * f["tmatch"] + 0.3 * f["opt_frac"] if f["tmatch"] or f["kind"] == "item" or f["bought"] else prev
            else:
                v = prev
            vals.append(v)
            prev = v
        return PhiResult(np.asarray(vals), None, {})


class WebCertificate(Estimator):
    name = "W2"
    goal_value = 1.0
    state_based = True

    def __init__(self) -> None:
        self.delta_scale = 1 / 3

    def phi(self, trace: Trajectory) -> PhiResult:
        vals = []
        prev = 0.0
        for f in trace_features(trace):
            if f["kind"] == "start":
                v = 0.0
            elif f["kind"] == "results":
                v = (f["rmatch"] >= 0.5) / 3
            elif f["kind"] in ("item", "subpage") or f["bought"]:
                strong = f["tmatch"] >= 0.5
                v = (2 * strong + (strong and f["n_wanted"] > 0 and f["opt_frac"] >= 1.0)) / 3
            else:
                v = prev
            vals.append(v)
            prev = v
        return PhiResult(np.asarray(vals, dtype=float), None, {})
