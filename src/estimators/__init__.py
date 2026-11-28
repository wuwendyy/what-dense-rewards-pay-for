"""Progress estimators: phi(state_trace) -> (values, uncertainty|None)."""
from .base import Estimator, group_by, nan_result
from .group_based import GroupMonteCarlo, HindsightDistance
from .learned import FrozenLLMScore, RidgeEnsembleValue, score_trajectories_vllm
from .perturb import PLACEBOS, ErrorTypeNoise, EventFlip, Placebo, RunningMax, StateNoise
from .rule_based import ExactPlanner, StageRules, SubgoalCertificate
from .webshop import WebCertificate, WebStageRules


def make_estimator(spec: str, **kw) -> Estimator:
    """Build from a short id: E1..E7, optionally '~placebo' or '+sigma'.

    Examples: 'E1', 'E3', 'E1~shuffle', 'E1+state0.5', 'E1+flip0.9/0.3'."""
    if "~" in spec:
        base, kind = spec.split("~", 1)
        return Placebo(make_estimator(base, **kw), kind, seed=kw.get("seed", 0))
    if "+state" in spec:
        base, s = spec.split("+state", 1)
        return StateNoise(make_estimator(base, **kw), float(s), seed=kw.get("seed", 0))
    if "+err" in spec:
        base, s = spec.split("+err", 1)
        fn, fpi, fpb = (float(x) for x in s.split("/"))
        return ErrorTypeNoise(make_estimator(base, **kw), fn, fpi, fpb, seed=kw.get("seed", 0))
    if spec.endswith("+max"):
        return RunningMax(make_estimator(spec[:-4], **kw))
    if "+flip" in spec:
        base, s = spec.split("+flip", 1)
        p, r = (float(x) for x in s.split("/"))
        return EventFlip(make_estimator(base, **kw), p, r, seed=kw.get("seed", 0))
    table = {
        "E1": lambda: ExactPlanner(),
        "E2": lambda: SubgoalCertificate(),
        "E3": lambda: StageRules(),
        "E4": lambda: HindsightDistance(horizon=kw.get("horizon", 50)),
        "E4f": lambda: HindsightDistance(horizon=kw.get("horizon", 50), fill="floor"),
        "E5": lambda: GroupMonteCarlo(anchor="obs"),
        "E5a": lambda: GroupMonteCarlo(anchor="abstract"),
        "E6": lambda: RidgeEnsembleValue(seed=kw.get("seed", 0)),
        "E7": lambda: FrozenLLMScore(),
        "W2": lambda: WebCertificate(),
        "W3": lambda: WebStageRules(),
    }
    if spec not in table:
        raise KeyError(f"unknown estimator {spec!r}")
    return table[spec]()


__all__ = [
    "Estimator", "ExactPlanner", "SubgoalCertificate", "StageRules", "HindsightDistance",
    "GroupMonteCarlo", "RidgeEnsembleValue", "FrozenLLMScore", "score_trajectories_vllm",
    "WebStageRules", "WebCertificate", "StateNoise", "EventFlip", "RunningMax", "ErrorTypeNoise", "Placebo", "PLACEBOS", "make_estimator", "group_by", "nan_result",
]
