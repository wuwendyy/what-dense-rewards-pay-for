import numpy as np
import pytest

from estimators import (
    EventFlip, ExactPlanner, FrozenLLMScore, GroupMonteCarlo, HindsightDistance, Placebo,
    RidgeEnsembleValue, StageRules, StateNoise, SubgoalCertificate, make_estimator,
)
from fluxpo.alfworld_text import parse_goal, state_trace
from tests.fixtures import CYCLE, HEAT_SUCCESS, WANDER, random_group, traj


# ---------------------------------------------------------------- parsing
@pytest.mark.parametrize("task,kind,obj,recep", [
    ("put a hot apple in fridge", "heat", "apple", "fridge"),
    ("heat some egg and put it in countertop", "heat", "egg", "countertop"),
    ("put a clean lettuce in diningtable", "clean", "lettuce", "diningtable"),
    ("cool some mug and put it in cabinet", "cool", "mug", "cabinet"),
    ("put two cellphone in bed", "pick_two", "cellphone", "bed"),
    ("find two pillow and put them in sofa", "pick_two", "pillow", "sofa"),
    ("put some spraybottle on toilet", "pick_and_place", "spraybottle", "toilet"),
    ("look at alarmclock under the desklamp", "look_in_light", "alarmclock", None),
    ("examine the book with the desklamp", "look_in_light", "book", None),
])
def test_parse_goal_templates(task, kind, obj, recep):
    g = parse_goal(f"blah\n\nYour task is to: {task}.")
    assert g is not None and g.task_type == kind and g.obj == obj and g.recep == recep


def test_state_trace_tracks_holding_attrs_and_placement():
    t = traj("put a hot apple in fridge", HEAT_SUCCESS, True)
    st = state_trace(t.observations)
    assert st[2].holding == "apple 1"
    assert "hot" in st[4].attrs["apple 1"]
    assert st[-1].holding is None and st[-1].placed["apple 1"] == "fridge 1"


# ---------------------------------------------------------------- E1
def test_e1_is_negative_hstar_and_propagates_missing():
    t = traj("put a hot apple in fridge", HEAT_SUCCESS, True, hstar=[6, 5, 4, 3, 2, 1, 0])
    r = ExactPlanner().phi(t)
    np.testing.assert_array_equal(r.values, -np.arange(6, -1, -1))
    t2 = traj("put a hot apple in fridge", HEAT_SUCCESS, True, hstar=[6, 5, np.nan, 3, 2, 1, 0])
    assert not ExactPlanner().phi(t2).complete
    t3 = traj("put a hot apple in fridge", HEAT_SUCCESS, True)
    assert ExactPlanner().phi(t3).coverage == 0.0


# ---------------------------------------------------------------- E2
def test_e2_certifies_ordered_subgoals():
    r = SubgoalCertificate().phi(traj("put a hot apple in fridge", HEAT_SUCCESS, True))
    np.testing.assert_allclose(r.values * 3, [0, 0, 1, 1, 2, 2, 3])


def test_e2_is_not_cycle_safe_but_bounded():
    r = SubgoalCertificate().phi(traj("put a hot apple in fridge", CYCLE + CYCLE, False))
    # take is certified once and never revoked although the world state returned
    assert r.values[-1] == pytest.approx(1 / 3)
    assert np.all(np.diff(r.values) >= 0)


def test_e2_unparsed_goal_is_missing():
    t = traj("do a barrel roll", HEAT_SUCCESS, True)
    assert SubgoalCertificate().phi(t).coverage == 0.0


# ---------------------------------------------------------------- E3
def test_e3_stage_progression():
    r = StageRules().phi(traj("put a hot apple in fridge", HEAT_SUCCESS, True))
    np.testing.assert_allclose(r.values * 4, [0, 1, 2, 2, 3, 3, 4])


def test_e3_is_state_based_on_cycles():
    t = traj("put a hot apple in fridge", CYCLE, False)
    r = StageRules().phi(t)
    # after putting the apple back and re-observing nothing, value is back to the pre-take level
    assert r.values[3] <= r.values[1]
    assert r.values[-1] == r.values[0]


# ---------------------------------------------------------------- E4
def test_e4_hindsight_uses_successful_siblings_only():
    s = traj("put a hot apple in fridge", HEAT_SUCCESS, True, tid="s")
    f = traj("put a hot apple in fridge", WANDER, False, tid="f")
    e = HindsightDistance(horizon=10, use_buffer=False)
    rs, rf = e.phi_group([s, f])
    np.testing.assert_allclose(rs.values, -np.arange(6, -1, -1) / 10)
    # f visits countertop with the apple visible: matched; the cabinet state is not
    assert np.isnan(rf.values[1]) and rf.values[3] == pytest.approx(-0.5)
    rf2 = HindsightDistance(horizon=10, use_buffer=False, fill="floor").phi_group([s, f])[1]
    assert rf2.complete and rf2.values[1] == -1.0


def test_e4_all_fail_group_is_unscored_without_buffer():
    f = traj("put a hot apple in fridge", WANDER, False)
    assert HindsightDistance(use_buffer=False).phi_group([f, f])[0].coverage == 0.0


def test_e4_replay_buffer_rescues_all_fail_groups():
    e = HindsightDistance(horizon=10)
    e.remember([traj("put a hot apple in fridge", HEAT_SUCCESS, True, gid="g")])
    r = e.phi_group([traj("put a hot apple in fridge", WANDER, False, gid="g")])[0]
    assert np.isfinite(r.values[3])


# ---------------------------------------------------------------- E5
def test_e5_zero_in_all_fail_and_rate_in_mixed():
    f1 = traj("put a hot apple in fridge", WANDER, False, tid="a")
    f2 = traj("put a hot apple in fridge", WANDER, False, tid="b")
    assert all(np.all(r.values == 0) for r in GroupMonteCarlo().phi_group([f1, f2]))
    s = traj("put a hot apple in fridge", HEAT_SUCCESS, True, tid="s")
    rs, rf = GroupMonteCarlo().phi_group([s, f1])
    assert rs.values[0] == 0.5          # shared initial observation
    assert rs.values[-1] == 1.0 and rf.values[1] == 0.0
    assert rf.values[3] == 0.5          # countertop observation visited by both


# ---------------------------------------------------------------- E6
def test_e6_learns_closer_is_higher_and_reports_uncertainty():
    data = []
    for i in range(30):
        data.append(traj("put a hot apple in fridge", HEAT_SUCCESS, True, gid=f"g{i}", tid=f"s{i}"))
        data.append(traj("put a hot apple in fridge", WANDER, False, gid=f"g{i}", tid=f"f{i}"))
    e = RidgeEnsembleValue(dim=512, n_models=3).fit(data)
    r = e.phi(traj("put a hot apple in fridge", HEAT_SUCCESS, True))
    assert r.values[-1] > r.values[2] > r.values[0] - 0.05
    assert r.uncertainty is not None and np.all(r.uncertainty >= 0)
    assert RidgeEnsembleValue().phi(data[0]).coverage == 0.0   # unfitted -> missing


def test_e7_reads_precomputed_scores():
    t = traj("put a hot apple in fridge", WANDER, False, llm_phi=[0.1, 0.2, 0.2, 0.4])
    np.testing.assert_allclose(FrozenLLMScore().phi(t).values, [0.1, 0.2, 0.2, 0.4])
    assert FrozenLLMScore().phi(traj("put a hot apple in fridge", WANDER, False)).coverage == 0.0


# ---------------------------------------------------------------- noise
def test_state_noise_is_a_potential_and_zero_sigma_is_identity():
    t = traj("put a hot apple in fridge", CYCLE + CYCLE, False, hstar=[5, 4, 5, 4, 5, 4, 5, 4, 5])
    base = ExactPlanner().phi(t).values
    np.testing.assert_allclose(StateNoise(ExactPlanner(), 0.0).phi(t).values, base)
    noisy = StateNoise(ExactPlanner(), 1.0).phi(t).values
    # identical observation text -> identical noise: obs 1 and obs 5 are the same state
    assert noisy[1] - base[1] == pytest.approx(noisy[5] - base[5])


def test_event_flip_hits_requested_precision_recall():
    rng = np.random.default_rng(0)
    groups = [random_group(rng, gid=f"g{i}") for i in range(200)]
    est = EventFlip(ExactPlanner(), precision=0.8, recall=0.5, seed=1)
    tp = fp = P = 0
    for g, rs in zip(groups, est.phi_batch(groups)):
        for t, r in zip(g, rs):
            d_true = -np.diff(np.asarray(t.hstar))
            d_new = r.deltas()
            flag = d_new > 0
            tp += np.sum(flag & (d_true > 0)); fp += np.sum(flag & (d_true <= 0)); P += np.sum(d_true > 0)
    assert abs(tp / P - 0.5) < 0.05
    assert abs(tp / (tp + fp) - 0.8) < 0.05


# ---------------------------------------------------------------- placebos
def _deltas(rs):
    return [r.deltas() for r in rs]


def test_shuffle_preserves_stratum_multiset_and_availability():
    rng = np.random.default_rng(3)
    g = random_group(rng, missing=0.3)
    base = ExactPlanner().phi_group(g)
    sh = Placebo(ExactPlanner(), "shuffle", seed=0).phi_group(g)
    assert [r.complete for r in base] == [r.complete for r in sh]
    for outcome in (True, False):
        b = np.concatenate([r.deltas() for t, r in zip(g, base) if t.success == outcome and r.complete] or [[]])
        s = np.concatenate([r.deltas() for t, r in zip(g, sh) if t.success == outcome and r.complete] or [[]])
        np.testing.assert_allclose(np.sort(b), np.sort(s))
    for r, q in zip(base, sh):
        if r.complete:
            assert q.values[0] == r.values[0]


def test_chrono_and_length_placebos_are_position_only():
    rng = np.random.default_rng(4)
    g = random_group(rng)
    ch = Placebo(ExactPlanner(), "chrono").phi_group(g)
    d = _deltas(ch)
    L = min(len(x) for x in d)
    for x in d[1:]:
        np.testing.assert_allclose(x[:L], d[0][:L])
    ln = Placebo(ExactPlanner(), "length").phi_group(g)
    allv = np.concatenate(_deltas(ln))
    assert np.allclose(allv, allv[0])


def test_marginal_matched_preserves_batch_multiset():
    rng = np.random.default_rng(5)
    groups = [random_group(rng, gid=f"g{i}") for i in range(5)]
    base = np.concatenate([d for g in groups for d in _deltas(ExactPlanner().phi_group(g))])
    mm = Placebo(ExactPlanner(), "marginal", seed=2).phi_batch(groups)
    new = np.concatenate([d for rs in mm for d in _deltas(rs)])
    np.testing.assert_allclose(np.sort(base), np.sort(new))


def test_make_estimator_specs():
    for spec in ["E1", "E2", "E3", "E4", "E4f", "E5", "E5a", "E6", "E7", "E1~shuffle",
                 "E3~chrono", "E1+state0.5", "E1+flip0.9/0.3"]:
        assert make_estimator(spec) is not None


def test_error_type_noise_controls_each_type():
    from estimators import ErrorTypeNoise
    rng = np.random.default_rng(9)
    g = [t for i in range(40) for t in random_group(rng, gid=f"g{i}")]
    e = ErrorTypeNoise(ExactPlanner(), fn=1.0, fpi=0.0, fpb=0.0)
    for t, r in zip(g, e.phi_group(g)):
        d = -np.diff(np.asarray(t.hstar)); dn = r.deltas()
        assert np.all(dn[d > 0] == 0) and np.allclose(dn[d <= 0], d[d <= 0])
    e = ErrorTypeNoise(ExactPlanner(), fn=0.0, fpi=0.0, fpb=1.0)
    for t, r in zip(g, e.phi_group(g)):
        d = -np.diff(np.asarray(t.hstar)); dn = r.deltas()
        assert np.all(dn[d < 0] == 1.0)
