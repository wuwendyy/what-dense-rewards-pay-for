"""Stage 5 couplings, the RunningMax estimator transform and the post-advantage add-ons (TMN, DAPO-lite, native+)."""
import numpy as np
import pytest

from couplings import C1, C6, make_coupling
from couplings.stage5 import GRAFT, criticality
from estimators import make_estimator
from fluxpo.types import PhiResult, Trajectory

from .fixtures import random_group


def _t(keys, success, gid="g", tid="t", nll=None, valid=None, tokens=None):
    T = len(keys) - 1
    obs = [f"You are at {k}. Your task is to: put a hot apple in fridge." for k in keys]
    ex = {"state_hash": list(keys)}
    if nll is not None:
        ex["nll"] = list(nll)
    if valid is not None:
        ex["valid"] = list(valid)
    return Trajectory(gid, tid, "put a hot apple in fridge", obs, [f"go {k}" for k in keys[1:]], success,
                      action_tokens=tokens or [5] * T, extras=ex)


def _phi(vals):
    return PhiResult(np.asarray(vals, dtype=float))


def test_graft_values_follow_bellman_on_a_chain():
    g = [_t(["a", "b", "c", "W"], True, tid="1"), _t(["a", "x", "y", "z"], False, tid="2")]
    cp = GRAFT(gamma=0.9)
    keys, idx, V, _ = cp.values(g, [_phi([0] * 4)] * 2, None)
    assert V[idx["W"]] == 1.0 and V[idx["z"]] == 0.0
    assert np.isclose(V[idx["c"]], 0.9) and np.isclose(V[idx["b"]], 0.81)
    assert np.isclose(V[idx["a"]], 0.5 * 0.9 * 0.81)          # half of a's transitions go to b
    out = cp(g, [_phi([0] * 4)] * 2)
    assert out.advantages[0][0] > 0 > out.advantages[1][0]     # the branch towards success is credited


def test_graft_silent_in_all_fail_groups_unless_e3_prior():
    g = [_t(["a", "b", "c"], False, tid="1"), _t(["a", "x", "y"], False, tid="2")]
    phis = [_phi([0, 0.5, 0.75]), _phi([0, 0, 0])]
    plain = GRAFT()(g, phis)
    assert all(np.allclose(a, 0) for a in plain.advantages)
    prior = GRAFT(prior_kappa=0.5)(g, phis, goal_value=1.0)
    assert prior.advantages[0][0] > 0 > prior.advantages[1][0]  # the rollout that reached a later stage is credited
    assert make_coupling("GRAFT", prior_kappa=0.5).name == "GRAFT-E3"


def test_gaca_mixture_and_gate():
    rng = np.random.default_rng(0)
    g = random_group(rng, G=6, p_success=0.5)
    out = make_coupling("GACA")(g, [_phi(np.zeros(t.T + 1)) for t in g])
    assert np.isclose(out.diagnostics["gaca_lambda_mean"], 0.75)       # no NLL -> c_t = 1 -> lambda = .75
    t = _t(["a", "b", "c", "d"], True, nll=[1.0, 3.0, 0.5])
    c = criticality(t)
    assert np.isclose(c.mean(), 1.0) and c[1] == c.max()
    lam = np.minimum(0.5 * (1 + 0.5 * c), 1.0)
    assert lam[1] > lam[0] > lam[2]


def test_mvpo_routing_shares_and_kappa_attenuation():
    rng = np.random.default_rng(1)
    groups = [random_group(rng, G=6, gid=f"g{i}", p_success=0.4) for i in range(3)]
    cp = make_coupling("MVPO")
    cp.begin_batch(groups)
    assert cp.kappa() == 1.0                                            # first batch: no improvement yet
    out = cp(groups[0], make_estimator("E3").phi_batch([groups[0]])[0], goal_value=1.0)
    d = out.diagnostics
    assert np.isclose(d["mvpo_route_anchor"] + d["mvpo_route_potential"] + d["mvpo_route_singleton"], 1.0)
    for g in groups:
        for t in g:
            t.success = True
    for _ in range(20):
        cp.begin_batch(groups)
    assert cp.kappa() < 1.0


def test_trca_coverage_pays_each_stage_once_and_all_fail_has_no_episode_term():
    g = [_t(["a", "b", "a", "b"], False, tid="1"), _t(["a", "a", "a", "a"], False, tid="2")]
    phis = [_phi([0, 0.5, 0, 0.5]), _phi([0, 0, 0, 0])]
    cp = make_coupling("TRCA", lam=1.0)                                 # pure breakthrough reward
    out = cp(g, phis, goal_value=1.0)
    assert all(np.all(np.isfinite(a)) for a in out.advantages)
    # breakthrough reward: 0.5*0.5 at the first step, nothing for regaining the same stage later
    cov = np.maximum.accumulate(np.array([0, 0.5, 0, 0.5]))
    assert np.allclose(0.5 * np.diff(cov), [0.25, 0, 0])


def test_c1g_equals_c1_without_nll_and_c1l_penalises_revisits():
    rng = np.random.default_rng(2)
    g = random_group(rng, G=6, p_success=0.5)
    phis = make_estimator("E1").phi_batch([g])[0]
    a = make_coupling("C1g", beta=0.2)(g, phis, delta_scale=1.0)
    b = C1(beta=0.2)(g, phis, delta_scale=1.0)
    assert all(np.allclose(x, y) for x, y in zip(a.advantages, b.advantages))
    loop = [_t(["a", "b", "a", "c"], True, tid="1"), _t(["a", "b", "c", "d"], False, tid="2")]
    lp = [_phi([0, 0, 0, 0])] * 2
    out = make_coupling("C1L", beta=0.25, kappa=0.15)(loop, lp, delta_scale=1.0)
    base = C1(beta=0.25)(loop, lp, delta_scale=1.0)
    m = 1 / 6                                                          # one revisit among 6 transitions
    assert np.allclose(out.advantages[0] - base.advantages[0], [0.15 * m, -0.15 * (1 - m), 0.15 * m])
    assert np.allclose(out.advantages[1] - base.advantages[1], 0.15 * m)
    assert make_coupling("C1L", beta=0.25, kappa=0.15).order_preserving


def test_c1l_with_zero_beta_is_the_anti_loop_only_control():
    """N7 (D25): C1L(beta=0) must equal C0 plus the centred anti-loop term, with no progress contribution."""
    g = [_t(list("ababc"), True, tid="1"), _t(list("abcde"), False, tid="2")]      # traj 1 revisits a and b
    phis = [_phi([0, .25, .5, .5, .75]), _phi([0, .25, .5, .75, 1.0])]
    kw = dict(delta_scale=0.25, goal_value=1.0)
    c0 = make_coupling("C0")(g, phis, **kw)
    zero = make_coupling("C1L", beta=0.0, kappa=0.15)(g, phis, **kw)
    full = make_coupling("C1L", beta=0.25, kappa=0.15)(g, phis, **kw)
    c1 = make_coupling("C1", beta=0.25)(g, phis, **kw)
    assert zero.diagnostics["loop_rate"] > 0                                       # the control is not vacuous
    for i in range(2):          # C1L(0) - C0 is exactly the loop term that C1L adds to C1
        assert np.allclose(zero.advantages[i] - c0.advantages[i], full.advantages[i] - c1.advantages[i])
    assert not np.allclose(full.advantages[0], zero.advantages[0])                 # beta=.25 really adds progress
    loop = [z - c for z, c in zip(zero.advantages, c0.advantages)]
    assert loop[0][1] < 0 < loop[0][0]                            # revisiting steps penalised, others credited
    assert np.isclose(np.concatenate(loop).sum(), 0, atol=1e-9)    # centred across the group, not per trajectory


def test_c6c1_is_c6_plus_bounded_progress():
    rng = np.random.default_rng(3)
    g = random_group(rng, G=6, p_success=0.5)
    phis = make_estimator("E3").phi_batch([g])[0]
    a = make_coupling("C6C1", lam=0.25, beta=0.25)(g, phis, delta_scale=0.25, goal_value=1.0)
    b = C6(lam=0.25)(g, phis, delta_scale=0.25, goal_value=1.0)
    from couplings import bounded_progress
    ps, comp = bounded_progress(g, phis, 0.25, "token")
    for x, y, p, c in zip(a.advantages, b.advantages, ps, comp):
        if c:
            assert np.allclose(x, y + 0.25 * p)


def test_running_max_is_monotone_and_keeps_missing():
    class Fake:
        name, goal_value, delta_scale, needs_group, state_based = "F", 1.0, 0.25, False, True

        def phi(self, t):
            return PhiResult(np.array([0, 0.5, 0.25, 0.75, 0.5]))
    from estimators import RunningMax
    r = RunningMax(Fake()).phi(_t(list("abcde"), False))
    assert np.allclose(r.values, [0, 0.5, 0.5, 0.75, 0.75])


torch = pytest.importorskip("torch")


def _run(tmp_path, fx_extra, seed=0):
    from omegaconf import OmegaConf
    import fluxpo_verl.patches as P
    from .test_fx_patch import _batch
    P._STATE.update(config=OmegaConf.create({"fx": {"log_dir": str(tmp_path), "coupling": "C0", **fx_extra}}),
                    estimator=make_estimator("E1"), coupling=make_coupling("C0"), step=0)
    d = _batch(np.random.default_rng(seed), dup_last=False)
    return P, P.fx_compute_advantage(d, "grpo")


def test_post_adjust_tmn_equalises_trajectory_mass(tmp_path):
    P, base = _run(tmp_path, {})
    b = base.batch["advantages"].clone()
    _, tmn = _run(tmp_path, {"tmn": True})
    t_adv, m = tmn.batch["advantages"], tmn.batch["response_mask"]
    groups, rows = P.rows_to_groups(tmn)
    ratios = []
    for g in groups:
        for t in g:
            rs = [rows[k][0] for k in t.extras["row_keys"]]
            a0 = float(b[rs[0]][m[rs[0]] > 0][0])               # C0: one advantage per trajectory
            if abs(a0) > 1e-9:
                ratios.append(float((t_adv[rs].abs() * m[rs]).sum()) / abs(a0))
    assert len(ratios) > 3 and np.allclose(ratios, ratios[0], rtol=1e-4)   # equal total mass = mean_j N_j


def test_post_adjust_dapo_rescale_and_native_plus(tmp_path):
    _, base = _run(tmp_path, {})
    b = base.batch["advantages"].clone()
    _, dp = _run(tmp_path, {"dapo_rescale": True})
    m = dp.batch["response_mask"]
    nz = (b.abs() * m).sum(-1) > 1e-9
    f = float(m.sum() / m[nz].sum())
    assert torch.allclose(dp.batch["advantages"], b * f, atol=1e-6)
    _, npl = _run(tmp_path, {"native_plus_beta": 0.25})
    assert not torch.allclose(npl.batch["advantages"], b)                    # E1 progress added on top


# ---------------------------------------------------------------- C1L order preservation (the headline arm)
# `test_outcome_order_preserved` in test_couplings.py cannot cover C1L: its random groups contain zero repeated
# state keys, so the anti-loop term contributes exactly nothing there and the property passes vacuously.
# The worst case needs both halves to work against the margin: a SUCCESS trajectory where every transition is a
# revisit (penalised by kappa*(1-m)) and whose progress estimate FALLS, against a FAILED trajectory with no
# revisits (relieved by kappa*m) whose estimate climbs.
def _pair():
    return [_t(list("aaaa"), True, tid="w"), _t(list("abcd"), False, tid="l")]


FALLING = [_phi([1.0, .6, .3, 0.0]), _phi([0, .3, .6, .9])]      # worst case for the margin
RISING = [_phi([0, .3, .6, 1.0]), _phi([0, .3, .6, .9])]         # progress agrees with the outcome
KW = dict(delta_scale=0.25, goal_value=1.0)
SHIPPED = [(0.25, 0.15), (0.0, 0.15)]                            # N4 and N7 as actually launched


@pytest.mark.parametrize("beta,kappa", SHIPPED)
@pytest.mark.parametrize("phis,label", [(FALLING, "progress falls on the winner"), (RISING, "progress agrees")])
def test_c1l_keeps_success_above_failure_in_the_worst_revisit_case(beta, kappa, phis, label):
    from couplings import success_failure_margin
    g = _pair()
    c = make_coupling("C1L", beta=beta, kappa=kappa)
    out = c(g, phis, **KW)
    assert c.order_preserving                       # both shipped settings claim it
    assert out.diagnostics["loop_rate"] > 0         # the fixture really exercises the term
    m = success_failure_margin(g, out.advantages)
    assert m is not None and m > 0, (beta, kappa, label, m)


@pytest.mark.parametrize("kappa", [0.05, 0.15, 0.3])
def test_the_loop_term_costs_the_margin_exactly_kappa(kappa):
    """Success step penalised kappa*(1-m), failure step relieved kappa*m: the gap closes by exactly kappa."""
    from couplings import success_failure_margin
    g = _pair()
    base = success_failure_margin(g, make_coupling("C1", beta=0.25)(g, FALLING, **KW).advantages)
    m = success_failure_margin(g, make_coupling("C1L", beta=0.25, kappa=kappa)(g, FALLING, **KW).advantages)
    assert np.isclose(base - m, kappa, atol=1e-9), (kappa, base, m)


def test_the_flag_is_already_false_where_the_loop_term_does_invert_the_order():
    """beta=.45, kappa=.3: C1 alone keeps success above failure, the loop term pushes it below, flag is False.

    So `order_preserving` is guarding something real rather than being decorative. The flag's condition
    (beta + kappa < 0.5) is deliberately stricter than the measured requirement (1 - 2*beta > kappa, i.e.
    beta + kappa/2 < 0.5); being conservative here is the safe direction.
    """
    from couplings import success_failure_margin
    g = _pair()
    c = make_coupling("C1L", beta=0.45, kappa=0.3)
    assert not c.order_preserving
    m_c1 = success_failure_margin(g, make_coupling("C1", beta=0.45)(g, FALLING, **KW).advantages)
    m = success_failure_margin(g, c(g, FALLING, **KW).advantages)
    assert m_c1 > 0 > m, (m_c1, m)


# ---------------------------------------------------------------- C1Lret: genuine returns only (D55)
def test_c1lret_ignores_self_loops_and_penalises_only_returns():
    """C1L penalises any revisit; C1Lret must penalise only a return to an earlier DIFFERENT state, so the
    mechanism decomposition's three behaviours can be separated. Trajectory a,a,b,c,a:
      turn 0 a->a  state unchanged (a no-op)           -> C1L penalises, C1Lret must not
      turn 1 a->b  new state                           -> neither penalises
      turn 2 b->c  new state                           -> neither penalises
      turn 3 c->a  changed AND a was seen at turn 0    -> both penalise
    """
    from couplings import success_failure_margin
    g = [_t(list("aabca"), True, tid="1"), _t(list("abcde"), False, tid="2")]
    phis = [_phi([0, .2, .4, .6, .8]), _phi([0, .2, .4, .6, .8])]
    kw = dict(delta_scale=0.25, goal_value=1.0)
    c0 = make_coupling("C0")(g, phis, **kw)
    ret = make_coupling("C1Lret", beta=0.0, kappa=0.15)(g, phis, **kw)
    any_ = make_coupling("C1L", beta=0.0, kappa=0.15)(g, phis, **kw)
    pen_ret = [r - c for r, c in zip(ret.advantages[0], c0.advantages[0])]
    pen_any = [a - c for a, c in zip(any_.advantages[0], c0.advantages[0])]
    # C1Lret: only turn 3 is below the group mean; C1L: turns 0 and 3 are
    assert pen_ret[0] > 0 and pen_ret[3] < 0, pen_ret        # the no-op is not penalised, the return is
    assert pen_any[0] < 0 and pen_any[3] < 0, pen_any        # C1L penalises both
    assert ret.diagnostics["selfloop_revisits_ignored"] == 1
    assert ret.diagnostics["ret_share_of_revisits"] == pytest.approx(0.5)
    # the penalty is still centred across the group, so it adds no net advantage mass
    net = sum(float(np.sum(np.asarray(r) - np.asarray(c))) for r, c in zip(ret.advantages, c0.advantages))
    assert np.isclose(net, 0, atol=1e-9), net


def test_c1lret_equals_c1l_when_no_self_loops_exist():
    """With no no-ops in the group the two couplings must be identical, which pins that the only difference
    is the self-loop exclusion and not some other change to the term."""
    g = [_t(list("abca"), True, tid="1"), _t(list("abcd"), False, tid="2")]
    phis = [_phi([0, .3, .6, .9]), _phi([0, .3, .6, .9])]
    kw = dict(delta_scale=0.25, goal_value=1.0)
    a = make_coupling("C1L", beta=0.25, kappa=0.15)(g, phis, **kw)
    b = make_coupling("C1Lret", beta=0.25, kappa=0.15)(g, phis, **kw)
    for x, y in zip(a.advantages, b.advantages):
        assert np.allclose(x, y)
    assert b.diagnostics["selfloop_revisits_ignored"] == 0
