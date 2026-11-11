import numpy as np

from estimators import ExactPlanner, Placebo, StageRules
from stage0.metrics import bootstrap, per_group_records, summarize
from tests.fixtures import random_group


def _groups(n=30, seed=0):
    rng = np.random.default_rng(seed)
    gs = [random_group(rng, gid=f"g{i}", p_success=0.3) for i in range(n)]
    for g in gs:
        for t in g:
            # true state hash: h* value plus a coarse position so cycles exist
            t.extras["state_hash"] = [f"{int(h)}" for h in t.hstar]
    return gs


def test_exact_estimator_scores_perfectly():
    gs = _groups()
    s = summarize(per_group_records(gs, ExactPlanner()), 1.0)
    assert s["sign_agreement"] == 1.0 and s["event_precision"] == 1.0 and s["event_recall"] == 1.0
    assert s["cycle_violation_rate"] == 0.0 and s["coupled_sign_C1"] == 1.0
    assert abs(s["spearman_delta"] - 1.0) < 1e-9


def test_shuffle_placebo_is_worse_and_breaks_cycles():
    gs = _groups()
    est = Placebo(ExactPlanner(), "shuffle", seed=0)
    phis = est.phi_batch(gs)
    s = summarize(per_group_records(gs, est, phis), 1.0)
    assert s["sign_agreement"] < 0.8 and s["cycle_violation_rate"] > 0.2


def test_bootstrap_returns_intervals():
    gs = _groups(10)
    recs = per_group_records(gs, ExactPlanner())
    ci = bootstrap(recs, 1.0, ["sign_agreement", "event_recall"], n_boot=50)
    assert ci["sign_agreement"][0] <= 1.0


def test_text_estimator_runs_without_hstar_text():
    gs = _groups(3)
    s = summarize(per_group_records(gs, StageRules()), 0.25)
    assert "coverage_state" in s
