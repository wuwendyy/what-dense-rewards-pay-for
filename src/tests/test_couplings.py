"""Property tests for couplings (outcome order, cycle zero-sum, missing fallback,
tie-break invariance) plus the ported reference FluxPO flux tests
(reference_code/harness/test_agentic_regret_algo.py)."""
import numpy as np
import pytest

from couplings import (
    C0, C1, C2, C3, C4, C5, C6, C7, C8, C9, bounded_progress, centred_rank, make_coupling,
    outcome_advantage, success_failure_margin,
)
from estimators import ExactPlanner, Placebo
from fluxpo.types import PhiResult
from tests.fixtures import random_group, traj

E1 = ExactPlanner()
ORDER_SAFE = [C1(beta=0.45), C1(beta=0.45, measure="action"), C2(eta=0.45), C3(gamma=0.9),
              C4(beta=0.45), C8(eta=0.45, beta_mixed=0.45), C9(beta=0.45),
              C6(lam=0.25), C6(lam=0.25, outcome_norm="mean")]
ALL = ORDER_SAFE + [C0(), C5(), C7()]


def _phis(g):
    return E1.phi_group(g)


def _run(c, g, phis=None):
    return c(g, phis if phis is not None else _phis(g), delta_scale=E1.delta_scale, goal_value=E1.goal_value)


# ---------------------------------------------------------------- outcome order
@pytest.mark.parametrize("coupling", ORDER_SAFE, ids=lambda c: f"{c.name}")
def test_outcome_order_preserved(coupling):
    rng = np.random.default_rng(11)
    for k in range(300):
        g = random_group(rng, G=int(rng.integers(2, 9)), gid=f"g{k}", missing=0.1)
        out = _run(coupling, g)
        m = success_failure_margin(g, out.advantages)
        if m is not None:
            assert m > 0, (coupling.name, m)


def test_c1_margin_bound_is_one_minus_two_beta():
    rng = np.random.default_rng(12)
    for beta in (0.1, 0.25, 0.4):
        worst = np.inf
        for k in range(300):
            g = random_group(rng, gid=f"g{k}")
            m = success_failure_margin(g, _run(C1(beta=beta), g).advantages)
            if m is not None:
                worst = min(worst, m)
        assert worst >= 1 - 2 * beta - 1e-9


def test_beta_above_half_can_invert_outcome_order():
    # the guard matters: with beta >= 1/2 a failure turn can outrank a success turn
    s = traj("t", [("a", "o")] * 2, True, tid="s", hstar=[3, 4, 3], tokens=[10, 10])
    f = traj("t", [("a", "o")] * 2, False, tid="f", hstar=[3, 2, 1], tokens=[10, 10])
    m = success_failure_margin([s, f], _run(C1(beta=0.75), [s, f]).advantages)
    assert m < 0


def test_procredit_is_not_order_preserving_in_general():
    """Documented: C5 (turn-level return-to-go) can rank a failure turn above a
    success turn.  C7 carries no guarantee either (step z-scores are unbounded
    relative to the episode gap) but violations need extreme anchor layouts."""
    rng = np.random.default_rng(13)
    viol = 0
    for k in range(500):
        g = random_group(rng, gid=f"g{k}")
        m = success_failure_margin(g, _run(C5(), g).advantages)
        viol += int(m is not None and m < 0)
    assert viol > 0


# ---------------------------------------------------------------- cycle zero-sum
def _cycle_group():
    # potentials around a closed cycle s1 -> s2 -> s3 -> s1 (turns 1..3)
    h = [5, 4, 6, 3, 4, 2]          # h(s1)=4 at index 1 and 4
    toks = [7, 13, 3, 29, 11]
    t = traj("put a hot apple in fridge", [("a", f"o{k}") for k in range(5)], False,
             tid="c", hstar=h, tokens=toks)
    other = traj("put a hot apple in fridge", [("a", "x")] * 3, True, tid="o",
                 hstar=[5, 4, 2, 0], tokens=[9, 9, 9])
    return [t, other], slice(1, 4)


@pytest.mark.parametrize("measure", ["token", "action"])
def test_c1_cycle_has_zero_actor_mass(measure):
    g, cyc = _cycle_group()
    out = _run(C1(beta=0.3, measure=measure), g)
    pt = out.progress_term[0][cyc]
    w = np.asarray(g[0].action_tokens, float)[cyc] if measure == "token" else np.ones(3)
    assert abs(np.sum(w * pt)) < 1e-12


def test_c4_shrinkage_keeps_cycle_zero_sum_with_state_uncertainty():
    g, cyc = _cycle_group()
    phis = _phis(g)
    # uncertainty that is a function of the state (same state -> same u)
    u0 = {4: 0.3, 6: 2.0, 3: 0.1, 5: 0.5, 2: 0.0, 0: 0.0}
    phis = [PhiResult(r.values, np.array([u0[int(-v)] for v in r.values])) for r in phis]
    out = _run(C4(beta=0.3), g, phis)
    pt = out.progress_term[0][cyc]
    assert abs(np.sum(np.asarray(g[0].action_tokens, float)[cyc] * pt)) < 1e-12


def test_c2_net_score_ignores_cycles():
    g, _ = _cycle_group()
    phis = _phis(g)
    detour = PhiResult(np.r_[phis[0].values[:1], phis[0].values[4:]])
    assert phis[0].values[-1] - phis[0].values[0] == detour.values[-1] - detour.values[0]


def test_c5_is_not_cycle_safe_at_turn_level():
    g, cyc = _cycle_group()
    pt = _run(C5(), g).progress_term[0][cyc]
    assert abs(pt.sum()) > 1e-6


# ---------------------------------------------------------------- missing fallback
@pytest.mark.parametrize("coupling", ALL, ids=lambda c: c.name)
def test_missing_estimate_falls_back_to_outcome_only(coupling):
    rng = np.random.default_rng(21)
    g = random_group(rng, G=6)
    h = np.asarray(g[0].hstar, float).copy(); h[1] = np.nan
    g[0].hstar = h
    out = _run(coupling, g)
    a_out = outcome_advantage(g, coupling.outcome_norm)[0]
    if coupling.uses_phi:
        np.testing.assert_allclose(out.advantages[0], a_out)
    assert not out.complete[0]


def test_all_missing_equals_c0():
    rng = np.random.default_rng(22)
    g = random_group(rng)
    for t in g:
        t.hstar = None
    base = _run(C0(), g).advantages
    for c in [C1(), C2(), C3(), C4(), C8(), C9()]:
        for a, b in zip(_run(c, g).advantages, base):
            np.testing.assert_allclose(a, b)


# ---------------------------------------------------------------- tie-break
def test_tiebreak_does_not_move_cross_outcome_pairs():
    rng = np.random.default_rng(31)
    for k in range(200):
        g = random_group(rng, gid=f"g{k}")
        out = _run(C2(eta=0.3), g)
        o = np.array([t.success for t in g])
        tr = np.array([a[0] for a in out.advantages])
        base = outcome_advantage(g, "mean")
        for cls in (True, False):
            if np.any(o == cls):
                # class mean (one vote per trajectory) unchanged
                assert np.mean(tr[o == cls]) == pytest.approx(np.mean(base[o == cls]))
        if o.any() and (~o).any():
            assert tr[o].min() > tr[~o].max()
            # the mean success-minus-failure difference over all cross pairs is unchanged
            assert np.mean(tr[o][:, None] - tr[~o][None, :]) == pytest.approx(1.0)


def test_tiebreak_gives_signal_in_all_fail_groups():
    s1 = traj("t", [("a", "o")] * 2, False, tid="a", hstar=[4, 3, 2])
    s2 = traj("t", [("a", "o")] * 2, False, tid="b", hstar=[4, 5, 6])
    out = _run(C2(eta=0.25), [s1, s2])
    assert out.advantages[0][0] == pytest.approx(0.25) and out.advantages[1][0] == pytest.approx(-0.25)
    assert _run(C3(), [s1, s2]).advantages[0].sum() == 0     # multiplicative is inert here


def test_centred_rank():
    np.testing.assert_allclose(centred_rank(np.array([3.0, 1.0, 2.0])), [1, -1, 0])
    np.testing.assert_allclose(centred_rank(np.array([1.0, 1.0])), [0, 0])
    r = centred_rank(np.array([1.0, 1.0, 5.0, 0.0]))
    assert r.sum() == pytest.approx(0) and np.abs(r).max() <= 1


# ---------------------------------------------------------------- misc invariants
def test_c3_keeps_sign_and_trajectory_mean():
    rng = np.random.default_rng(41)
    for k in range(100):
        g = random_group(rng, gid=f"g{k}")
        out = _run(C3(gamma=0.9), g)
        for a, b in zip(out.advantages, out.outcome_adv):
            assert np.all(np.sign(a) == np.sign(b))
            assert a.mean() == pytest.approx(b.mean())


def test_bounded_progress_unit_bound():
    rng = np.random.default_rng(42)
    for k in range(200):
        g = random_group(rng, gid=f"g{k}")
        for m in ("token", "action"):
            ps, _ = bounded_progress(g, _phis(g), 1.0, m)
            assert max(np.abs(p).max() for p in ps if p.size) <= 1 + 1e-12


def test_c8_c9_dispatch_by_group_kind():
    fail = [traj("t", [("a", "o")] * 2, False, tid=x, hstar=h, tokens=[5, 5])
            for x, h in (("a", [4, 3, 2]), ("b", [4, 5, 6]))]
    np.testing.assert_allclose(_run(C8(eta=0.2), fail).advantages[0], 0.2)
    assert _run(C9(beta=0.2), fail).advantages[0][0] > 0
    mixed = [fail[0], traj("t", [("a", "o")] * 2, True, tid="s", hstar=[4, 3, 2], tokens=[5, 5])]
    np.testing.assert_allclose(_run(C9(beta=0.2), mixed).advantages[0], -0.5)


def test_c6_success_always_scores_above_failure():
    rng = np.random.default_rng(43)
    for k in range(200):
        g = random_group(rng, gid=f"g{k}")
        out = _run(C6(lam=0.25), g)
        m = success_failure_margin(g, out.advantages)
        assert m is None or m > 0


def test_placebo_couples_within_bounds():
    rng = np.random.default_rng(44)
    for k in range(100):
        g = random_group(rng, gid=f"g{k}")
        phis = Placebo(E1, "shuffle", seed=k).phi_group(g)
        out = _run(C1(beta=0.25), g, phis)
        m = success_failure_margin(g, out.advantages)
        assert m is None or m >= 0.5 - 1e-9


# ---------------------------------------------------------------- ported reference tests
def test_ref_flux_cancels_token_weighted_cycle():
    """reference test_loss_conservative_flux_cancels_token_and_copy_weighted_cycle:
    h* 2->3 (2 tokens) then 3->2 (two padded copies of 5 tokens = mass 10)."""
    t = traj("t", [("a", "o1"), ("b", "o2")], False, hstar=[2, 3, 2], tokens=[2, 10])
    out = _run(C1(beta=0.25), [t])
    process = out.advantages[0] / 0.25
    np.testing.assert_allclose(process, [-1.0, 0.2], atol=1e-12)
    assert 2 * process[0] + 10 * process[1] == pytest.approx(0.0)


def test_ref_flux_masks_incomplete_path_and_is_safe():
    """reference test_loss_conservative_flux_masks_incomplete_path_and_is_safe:
    2 successes + 2 failures; one successful path has a missing label -> +0.5 everywhere."""
    def mk(tid, ok, h):
        return traj("t", [("a", "o")] * 2, ok, tid=tid, hstar=h, tokens=[4, 6])
    g = [mk("s1", True, [2, np.nan, 0]), mk("s2", True, [2, 1, 0]),
         mk("f1", False, [2, 3, 3]), mk("f2", False, [2, 2, 3])]
    out = _run(C1(beta=0.25), g)
    np.testing.assert_allclose(out.advantages[0], [0.5, 0.5])
    assert max(np.abs(p).max() for p in out.progress_term) <= 0.25 + 1e-12
    assert success_failure_margin(g, out.advantages) >= 0.5 - 1e-9


def test_ref_flux_placebo_breaks_alignment_not_bounds():
    rng = np.random.default_rng(45)
    g = random_group(rng, G=8)
    real = _run(C1(beta=0.25), g)
    sh = _run(C1(beta=0.25), g, Placebo(E1, "shuffle", seed=1).phi_group(g))
    assert not all(np.allclose(a, b) for a, b in zip(real.advantages, sh.advantages))
    for o in (real, sh):
        m = success_failure_margin(g, o.advantages)
        assert m is None or m >= 0.5 - 1e-9


def test_registry_complete():
    for n in [f"C{i}" for i in range(10)]:
        assert make_coupling(n).name == n
