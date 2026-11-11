"""E6 learned value regressor and E7 frozen-LLM scorer.

E6  A bootstrap ensemble of ridge regressors on hashed text features of the
    current state predicts y = gamma^(steps remaining to success) for states of
    successful rollouts and y = 0 for states of failed rollouts (a Monte-Carlo
    success-discounted value; with gamma<1 it rewards being *closer*).  Phi is
    the ensemble mean, uncertainty the ensemble std.  Fit on earlier data only
    (previous training steps online; other games under cross-fitting offline),
    so the current rollout's own outcome never leaks into its Phi.
    Design note: the research design names "frozen backbone embeddings"; we use
    hashed n-gram + parsed-state features instead, because they run inside the
    CPU env workers without a second GPU model and are deterministic.  A
    backbone-embedding variant is listed as future work in DECISIONS.md.
E7  Frozen LLM: Phi(s) = P("Yes" | task, history-free state description,
    "Is the task almost complete?") from a local <=4B model via vLLM logprobs.
    Scores are computed in a batch (``score_trajectories_vllm``) and stored in
    ``trace.extras['llm_phi']``; the estimator only reads them.
"""
from __future__ import annotations

import hashlib
import math
import re
from typing import Iterable, Optional, Sequence

import numpy as np

from fluxpo.alfworld_text import obj_type, parse_goal, state_trace, visible_instances
from fluxpo.types import PhiResult, Trajectory

from .base import Estimator, nan_result

_TOK = re.compile(r"[a-z]+")


def _h(s: str, dim: int) -> int:
    return int.from_bytes(hashlib.blake2b(s.encode(), digest_size=8).digest(), "little") % dim


def state_features(trace: Trajectory, dim: int = 4096) -> np.ndarray:
    """(T+1, dim) hashed features: goal x parsed-state indicators + obs unigrams."""
    goal = parse_goal(trace.task) or parse_goal(trace.observations[0])
    gt = goal.task_type if goal else "none"
    states = state_trace(trace.observations)
    X = np.zeros((len(states), dim), dtype=np.float32)
    for k, (st, obs) in enumerate(zip(states, trace.observations)):
        feats = [f"tt={gt}", "bias"]
        if goal:
            vis = {obj_type(x) for x in visible_instances(obs)}
            hold = obj_type(st.holding) if st.holding else "none"
            feats += [
                f"{gt}|hold_target={hold == goal.obj}",
                f"{gt}|hold_any={st.holding is not None}",
                f"{gt}|target_visible={goal.obj in vis}",
                f"{gt}|recep_visible={(goal.recep or '-') in vis}",
                f"{gt}|lamp_visible={(goal.lamp or '-') in vis}",
                f"{gt}|at_recep={bool(st.location) and obj_type(st.location) == goal.recep}",
                f"{gt}|lamp_on={len(st.lamp_on) > 0}",
                f"{gt}|loc={obj_type(st.location) if st.location else 'none'}",
            ]
            if st.holding:
                for a in sorted(st.attrs.get(st.holding, ())):
                    feats.append(f"{gt}|held_attr={a}|target={hold == goal.obj}")
            n_ok = sum(1 for i, r in st.placed.items()
                       if obj_type(i) == goal.obj and goal.recep and obj_type(r) == goal.recep)
            feats.append(f"{gt}|placed={min(n_ok, 2)}")
        words = _TOK.findall((obs or "").lower())
        feats += [f"w={w}" for w in set(words[:200])]
        for f in feats:
            X[k, _h(f, dim)] += 1.0
        X[k] /= max(1.0, math.sqrt(len(feats)))
    return X


def value_targets(trace: Trajectory, gamma: float) -> np.ndarray:
    T = trace.T
    if not trace.success:
        return np.zeros(T + 1)
    return gamma ** (T - np.arange(T + 1, dtype=np.float64))


class RidgeEnsembleValue(Estimator):
    """E6."""
    name = "E6"
    goal_value = 1.0
    state_based = True
    delta_scale = 0.1

    def __init__(self, dim: int = 4096, n_models: int = 5, alpha: float = 1.0,
                 gamma: float = 0.9, seed: int = 0, max_rows: int = 60000):
        self.dim, self.n_models, self.alpha, self.gamma = dim, n_models, alpha, gamma
        self.rng = np.random.default_rng(seed)
        self.max_rows = max_rows
        self.W: Optional[np.ndarray] = None   # (n_models, dim)
        self._X: list[np.ndarray] = []
        self._y: list[np.ndarray] = []
        self._g: list[np.ndarray] = []

    # -- data
    def add(self, trajs: Iterable[Trajectory]) -> None:
        for t in trajs:
            self._X.append(state_features(t, self.dim))
            self._y.append(value_targets(t, self.gamma))
            self._g.append(np.full(t.T + 1, _h(t.group_id, 2**31)))
        # keep the most recent rows
        n = sum(len(y) for y in self._y)
        while n > self.max_rows and len(self._y) > 1:
            n -= len(self._y[0])
            self._X.pop(0); self._y.pop(0); self._g.pop(0)

    def fit(self, trajs: Optional[Iterable[Trajectory]] = None) -> "RidgeEnsembleValue":
        if trajs is not None:
            self._X, self._y, self._g = [], [], []
            self.add(trajs)
        if not self._y:
            self.W = None
            return self
        X = np.concatenate(self._X).astype(np.float64)
        y = np.concatenate(self._y)
        g = np.concatenate(self._g)
        games = np.unique(g)
        Ws = []
        for _ in range(self.n_models):
            # bootstrap over games (cluster bootstrap), not rows
            pick = self.rng.choice(games, size=len(games), replace=True)
            counts = {k: c for k, c in zip(*np.unique(pick, return_counts=True))}
            w = np.array([counts.get(x, 0) for x in g], dtype=np.float64)
            Xw = X * w[:, None]
            A = X.T @ Xw + self.alpha * np.eye(self.dim)
            b = Xw.T @ y
            Ws.append(np.linalg.solve(A, b))
        self.W = np.stack(Ws)
        return self

    def phi(self, trace: Trajectory) -> PhiResult:
        if self.W is None:
            return nan_result(trace.T, reason="unfitted")
        X = state_features(trace, self.dim).astype(np.float64)
        P = X @ self.W.T          # (T+1, n_models)
        return PhiResult(P.mean(1), P.std(1), {})


# ---------------------------------------------------------------- E7
LLM_PROMPT = (
    "You are judging progress of a household robot in a text game.\n"
    "Task: {task}\n"
    "Robot is holding: {holding}\n"
    "Latest observation: {obs}\n"
    "Question: Is the robot one or two actions away from completing the task? "
    "Answer Yes or No.\nAnswer:"
)


def llm_prompts(trace: Trajectory) -> list[str]:
    goal_line = trace.task
    states = state_trace(trace.observations)
    out = []
    for st, obs in zip(states, trace.observations):
        o = re.sub(r"\s+", " ", obs or "").strip()[-600:]
        out.append(LLM_PROMPT.format(task=goal_line, holding=st.holding or "nothing", obs=o))
    return out


def score_trajectories_vllm(trajs: Sequence[Trajectory], llm, batch: int = 2048) -> None:
    """Fill trace.extras['llm_phi'] = P(Yes)/(P(Yes)+P(No)) per state using a vLLM LLM.

    ``llm`` is a ``vllm.LLM``; we read the top-20 next-token logprobs."""
    from vllm import SamplingParams  # local import: GPU only
    sp = SamplingParams(max_tokens=1, temperature=0.0, logprobs=20)
    prompts, owners = [], []
    for ti, t in enumerate(trajs):
        for k, p in enumerate(llm_prompts(t)):
            prompts.append(p)
            owners.append((ti, k))
    scores = [np.full(t.T + 1, np.nan) for t in trajs]
    for s in range(0, len(prompts), batch):
        outs = llm.generate(prompts[s:s + batch], sp, use_tqdm=False)
        for (ti, k), o in zip(owners[s:s + batch], outs):
            lp = o.outputs[0].logprobs[0] if o.outputs and o.outputs[0].logprobs else {}
            yes = no = 0.0
            for tok in lp.values():
                text = (tok.decoded_token or "").strip().lower()
                if text == "yes":
                    yes += math.exp(tok.logprob)
                elif text == "no":
                    no += math.exp(tok.logprob)
            if yes + no > 0:
                scores[ti][k] = yes / (yes + no)
    for t, sc in zip(trajs, scores):
        t.extras["llm_phi"] = sc.tolist()


class FrozenLLMScore(Estimator):
    """E7: reads precomputed P(yes) from trace.extras['llm_phi']."""
    name = "E7"
    goal_value = 1.0
    state_based = True
    delta_scale = 0.1

    def phi(self, trace: Trajectory) -> PhiResult:
        v = trace.extras.get("llm_phi")
        if v is None:
            return nan_result(trace.T, reason="unscored")
        return PhiResult(np.asarray(v, dtype=np.float64), None, {})
