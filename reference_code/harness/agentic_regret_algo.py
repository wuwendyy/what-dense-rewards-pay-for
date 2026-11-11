"""Online exact-regret advantages for planner-verifiable language agents.

This module patches only the local process.  The shared sdar/verl checkout is
never edited.  The trainer still advertises ``adv_estimator=grpo`` so its
critic-free plumbing remains unchanged; ``install()`` replaces the dispatch
function inside the Ray TaskRunner before RayPPOTrainer is constructed.

Main established estimator (``rank_safe``), for trajectory i and turn t:

    o_i   = 1[terminal success]
    A^o_i = o_i - mean(o_j | same prompt), with one vote per trajectory
    c_it  = 1 + h*(s_{t+1}) - h*(s_t)
    q_it  = 1 - clip(c_it, 0, C) / C
    p_it  = q_it - token_weighted_mean(q_jt |
                                       same prompt, outcome, turn)
    A_it  = A^o_i + beta * p_it

q is in [0, 1], hence p is in [-1, 1].  Any sampled success step
therefore remains above any sampled failed step when beta < 1/2; the
worst-case scalar margin is 1 - 2 beta.  This is an ordering invariant,
not a monotonic-policy-improvement theorem.

The experimental estimator ``progress_loo`` changes only the process peer
coordinate and baseline:

    h_it  = h*(s_t) = 1 + h*(s_{t+1}) - c_it
    p_it  = q_it - mean_k[ token_weighted_mean(q_ku |
                                                outcome_k=o_i,
                                                h_ku=h_it) ],
                         k != i

Thus peers are aligned by exact remaining work instead of chronological turn.
Every other trajectory receives one vote even if it revisits the same progress
stratum many times, and the focal trajectory cannot lower its own baseline by
adding a detour.  If no other trajectory reaches the stratum, p_it is zero.
Leave-one-out estimation and cost-to-go shaping are established ingredients;
the research question is specifically whether remaining-work alignment fixes
chronological peer mismatch in long-horizon language-agent GRPO.

``progress_mass_loo`` is a globally token-mass-balanced online candidate.  Let
W_ig be the number of action tokens contributed by trajectory i to progress
stratum g and W_min,g be the smallest such mass.  It uses

    p_it = (W_min,g / W_ig) * (q_it - mean_{k != i}(q_bar_kg)).

The extra factor is in (0, 1], so the outcome-order bound is unchanged.  It
makes the process channel sum to numerical zero under a single global
token-mean aggregation:

    sum_i sum_{t in (i,g)} W_it p_it = 0.

This is the unequal-global-token-mass implementation of an equal-trajectory
LOO comparison, not an additional reward heuristic.  In this veRL version the
actor normalizes each microbatch separately, so this identity is descriptive
and is not an identity under the actor's actual scalar loss.

``progress_flux_complete`` tests a different, narrower hypothesis motivated by
the cycle audit.  It uses the exact potential difference directly and matches
it to the trainer's *per-microbatch* token-mean loss measure.  For every exact
action a, define

    w_a = sum_{r in copies(a)} n_r / N_micro(r),

where n_r is the action-token count of loss row r and N_micro(r) is the
response-token denominator of the actor microbatch containing r.  Then

    d_a = h*(s_a) - h*(s'_a)
    p_a = L_g d_a / (H_g w_a).

Here H_g=max(1,max|d|) and L_g=min_a w_a are prompt-local linear scales.
Consequently |p_a|<=1 and the fixed-surrogate scalar coefficient of every
fully observed state cycle is exactly zero under the configured actor layout.
Incomplete trajectories receive pure outcome-GRPO.  This identity is only at
the old-policy/fixed-surrogate coefficient level: sequential optimizer steps
and different token gradient vectors do not cancel, and the direct advantage
mixture does not inherit the policy-invariance theorem for classical reward
shaping.

``progress_gmloo_complete`` keeps the peer-comparison structure of
``progress_mass_loo`` but aligns its mass with the corrected actor objective.
For optimizer mini-step j, let

    m_r = n_r / N_j,

where N_j is the response-token count across all data-parallel ranks in that
synchronized optimizer mini-step.  Replacing token counts W with sums of m in
the trajectory-LOO construction gives

    p_it = (M_min,g / M_ig) * (q_it - mean_{k != i}(q_bar_kg)).

Thus every (prompt, outcome, h*) stratum has zero fixed-surrogate process
coefficient under a global optimizer-mini-batch token mean.  The estimator is
invariant to how each local mini-batch is split into microbatches, remains in
[-1, 1], and retains the beta < 1/2 sampled outcome-order bound.  Complete
trajectory masking prevents planner availability from changing the shaped
endpoint.  As with the flux diagnostic, this scalar identity does not imply
parameter-gradient cancellation across different actions or sequential
optimizer steps.

``progress_flux_global_complete`` is the conservative-field version for the
corrected actor objective.  It uses the same bounded exact potential
difference as ``progress_flux_complete``, but defines each copied row's loss
measure with the synchronized global optimizer-mini-batch denominator rather
than the legacy per-microbatch denominator.  This makes its scalar
cycle-circulation identity invariant to local microbatch partitioning.  It is
best viewed as a critic-free, lexicographic GRPO adaptation of potential-based
reward shaping, not as a replacement for the policy-invariance result enjoyed
by properly returned-based actor-critic PBRS.
"""

from __future__ import annotations

import json
import math
import os
from collections import Counter, defaultdict

import numpy as np
import torch


VALID_VARIANTS = {
    "rank_safe",
    "shuffled",
    "naive_std",
    "turn_loo",
    "progress_loo",
    "progress_loo_shuffled",
    "turn_mass_loo",
    "progress_mass_loo",
    "progress_mass_loo_shuffled",
    "progress_mass_loo_complete",
    "progress_mass_loo_complete_shuffled",
    "progress_flux_complete",
    "progress_flux_complete_shuffled",
    "progress_flux_global_complete",
    "progress_flux_global_complete_shuffled",
    "progress_gmloo_complete",
    "progress_gmloo_complete_shuffled",
}
SAFE_VARIANTS = VALID_VARIANTS - {"naive_std"}


def _field(data, name):
    if name not in data.non_tensor_batch:
        raise KeyError(
            f"exact-regret estimator requires non_tensor_batch[{name!r}]; "
            f"available={sorted(data.non_tensor_batch)}"
        )
    return data.non_tensor_batch[name]


def _object_array(values):
    return np.asarray(values, dtype=object).reshape(-1)


def _float_array(values):
    output = []
    for value in _object_array(values):
        array = np.asarray(value)
        if array.size != 1:
            raise ValueError(
                f"expected scalar metadata, got shape={array.shape}"
            )
        output.append(float(array.reshape(-1)[0]))
    return np.asarray(output, dtype=np.float64)


def _int_array(values):
    return np.rint(_float_array(values)).astype(np.int64)


def _stable_key(value):
    return type(value).__name__, repr(value)


def _trajectory_outcomes(uids, traj_uids, episode_rewards):
    """Return binary row outcomes and one-trajectory prompt means."""
    outcomes = (episode_rewards > 0).astype(np.float64)
    by_trajectory = defaultdict(list)
    trajectory_prompt = {}
    for row, (uid, traj_uid) in enumerate(zip(uids, traj_uids)):
        key = (_stable_key(uid), _stable_key(traj_uid))
        by_trajectory[key].append(row)
        trajectory_prompt[key] = _stable_key(uid)

    trajectory_outcome = {}
    prompt_trajectories = defaultdict(list)
    for trajectory, rows in by_trajectory.items():
        values = outcomes[rows]
        if not np.all(values == values[0]):
            raise AssertionError(
                f"terminal outcome changes within trajectory {trajectory}"
            )
        trajectory_outcome[trajectory] = float(values[0])
        prompt_trajectories[trajectory_prompt[trajectory]].append(trajectory)

    prompt_mean = {
        prompt: float(
            np.mean([trajectory_outcome[traj] for traj in trajectories])
        )
        for prompt, trajectories in prompt_trajectories.items()
    }
    outcome_advantage = np.asarray(
        [
            outcomes[row] - prompt_mean[_stable_key(uid)]
            for row, uid in enumerate(uids)
        ],
        dtype=np.float64,
    )
    return outcomes, outcome_advantage, by_trajectory, prompt_trajectories


def _rotate_within_strata(values, strata, traj_uids):
    """Deterministic cross-trajectory placebo within every fixed stratum."""

    shuffled = values.copy()
    eligible_rows = 0
    peer_capable_rows = 0
    cross_trajectory_rows = 0
    changed_value_rows = 0
    for rows in strata.values():
        if len(rows) > 1:
            ordered = sorted(rows)
            eligible_rows += len(ordered)
            receiver_trajectories = [
                _stable_key(traj_uids[row]) for row in ordered
            ]
            if len(set(receiver_trajectories)) > 1:
                peer_capable_rows += len(ordered)

            best_source = None
            best_cross_trajectory = -1
            for offset in range(1, len(ordered)):
                source = ordered[-offset:] + ordered[:-offset]
                cross_trajectory = sum(
                    receiver_trajectories[index]
                    != _stable_key(traj_uids[donor])
                    for index, donor in enumerate(source)
                )
                if cross_trajectory > best_cross_trajectory:
                    best_source = source
                    best_cross_trajectory = cross_trajectory

            shuffled[ordered] = values[best_source]
            cross_trajectory_rows += best_cross_trajectory
            changed_value_rows += sum(
                values[receiver] != values[donor]
                for receiver, donor in zip(ordered, best_source)
            )

    diagnostics = {
        "placebo_eligible_rows": eligible_rows,
        "placebo_peer_capable_rows": peer_capable_rows,
        "placebo_cross_trajectory_donor_rate": (
            float(cross_trajectory_rows / eligible_rows)
            if eligible_rows
            else 0.0
        ),
        "placebo_peer_capable_cross_trajectory_donor_rate": (
            float(cross_trajectory_rows / peer_capable_rows)
            if peer_capable_rows
            else 0.0
        ),
        "placebo_value_change_rate": (
            float(changed_value_rows / eligible_rows)
            if eligible_rows
            else 0.0
        ),
    }
    return shuffled, diagnostics


def _rotate_action_copies_within_strata(
    values,
    strata,
    traj_uids,
    action_keys,
):
    """Rotate unique actions, then broadcast to exact distributed copies.

    VERL may pad a distributed batch by repeating complete loss rows.  A
    placebo must not assign different shuffled targets to two copies of the
    same sampled action: that changes the control when only world size or
    padding changes.  Collapse by the stable action key before rotating and
    copy the representative value back afterwards.
    """

    action_groups = defaultdict(list)
    for row, key in enumerate(action_keys):
        action_groups[key].append(row)

    representative_for = {}
    exact_copy_rows = 0
    for key, rows in action_groups.items():
        representative = rows[0]
        for row in rows:
            representative_for[row] = representative
        exact_copy_rows += len(rows) - 1
        for row in rows[1:]:
            if abs(float(values[row]) - float(values[representative])) > 1e-8:
                raise AssertionError(
                    "conflicting exact-copy placebo source values for "
                    f"action key {key}"
                )

    representative_strata = defaultdict(list)
    stratum_for_representative = {}
    for stratum, rows in strata.items():
        for row in rows:
            representative = representative_for[row]
            previous = stratum_for_representative.get(representative)
            if previous is not None and previous != stratum:
                raise AssertionError(
                    "exact-copy action appears in conflicting placebo "
                    f"strata: {action_keys[representative]}"
                )
            stratum_for_representative[representative] = stratum
            if representative not in representative_strata[stratum]:
                representative_strata[stratum].append(representative)

    shuffled, diagnostics = _rotate_within_strata(
        values,
        representative_strata,
        traj_uids,
    )
    for rows in action_groups.values():
        representative = rows[0]
        shuffled[rows] = shuffled[representative]

    diagnostics.update(
        {
            "placebo_exact_copy_rows": exact_copy_rows,
            "placebo_exact_copy_rate": (
                float(exact_copy_rows / len(values))
                if len(values)
                else 0.0
            ),
        }
    )
    return shuffled, diagnostics


def _normalized_loss_layout(loss_layout):
    """Validate the actor layout needed to reconstruct token-mean weights."""

    if loss_layout is None:
        raise ValueError(
            "progress_flux_complete requires an explicit actor loss layout"
        )
    required = {
        "world_size",
        "ppo_mini_batch_size",
        "ppo_micro_batch_size_per_gpu",
        "use_dynamic_bsz",
        "loss_agg_mode",
        "multi_turn",
        "policy_loss_mode",
    }
    missing = sorted(required.difference(loss_layout))
    if missing:
        raise ValueError(f"actor loss layout is missing {missing}")
    layout = {
        "world_size": int(loss_layout["world_size"]),
        "ppo_mini_batch_size": int(
            loss_layout["ppo_mini_batch_size"]
        ),
        "ppo_micro_batch_size_per_gpu": int(
            loss_layout["ppo_micro_batch_size_per_gpu"]
        ),
        "use_dynamic_bsz": bool(loss_layout["use_dynamic_bsz"]),
        "loss_agg_mode": str(loss_layout["loss_agg_mode"]),
        "multi_turn": bool(loss_layout["multi_turn"]),
        "policy_loss_mode": str(loss_layout["policy_loss_mode"]),
        "actor_rollout_n": int(loss_layout.get("actor_rollout_n", 1)),
    }
    if layout["world_size"] <= 0:
        raise ValueError("actor loss-layout world_size must be positive")
    mini = layout["ppo_mini_batch_size"]
    micro = layout["ppo_micro_batch_size_per_gpu"]
    rollout_n = layout["actor_rollout_n"]
    if mini <= 0 or micro <= 0 or rollout_n <= 0:
        raise ValueError(
            "loss-measure reconstruction requires positive actor sizes; "
            f"mini={mini} micro={micro} actor_rollout_n={rollout_n}"
        )
    global_optimizer_mini = mini * rollout_n
    if global_optimizer_mini % layout["world_size"]:
        raise ValueError(
            "global optimizer mini-batch must divide evenly across data-"
            f"parallel ranks; global_mini={global_optimizer_mini} "
            f"world={layout['world_size']}"
        )
    local_optimizer_mini = (
        global_optimizer_mini // layout["world_size"]
    )
    if (
        local_optimizer_mini < micro
        or local_optimizer_mini % micro
    ):
        raise ValueError(
            "runtime rank-local actor mini-batch must be divisible by the "
            f"microbatch; local_mini={local_optimizer_mini} micro={micro}"
        )
    layout["global_optimizer_mini_batch_size"] = global_optimizer_mini
    layout["runtime_local_ppo_mini_batch_size"] = local_optimizer_mini
    if layout["use_dynamic_bsz"]:
        raise ValueError(
            "progress flux cannot reconstruct dynamic microbatch layout"
        )
    if layout["loss_agg_mode"] != "token-mean":
        raise ValueError(
            "progress flux is defined for loss_agg_mode=token-mean; got "
            f"{layout['loss_agg_mode']!r}"
        )
    if layout["multi_turn"]:
        raise ValueError(
            "progress flux currently requires actor multi_turn=false so "
            "the training loss mask equals response_mask"
        )
    if layout["policy_loss_mode"] != "vanilla":
        raise ValueError(
            "progress flux fixed-surrogate audit currently supports only "
            f"vanilla PPO/GRPO policy loss; got "
            f"{layout['policy_loss_mode']!r}"
        )
    return layout


def _microbatch_token_mean_measure(token_weights, loss_layout):
    """Return each row's microbatch denominator and token-mean measure.

    The DataProto is already in the order produced by ``_balance_batch``.
    DP dispatch takes contiguous rank chunks; each rank then splits contiguous
    mini- and microbatches.  Shared all-reduce and gradient-accumulation
    constants are deliberately omitted because they multiply every row.
    """

    layout = _normalized_loss_layout(loss_layout)
    rows = len(token_weights)
    world_size = layout["world_size"]
    if rows == 0 or rows % world_size:
        raise ValueError(
            "loss-layout reconstruction requires a nonempty global batch "
            f"divisible by world_size; rows={rows} world_size={world_size}"
        )
    rank_rows = rows // world_size
    mini_size = layout["runtime_local_ppo_mini_batch_size"]
    micro_size = layout["ppo_micro_batch_size_per_gpu"]
    if rank_rows % micro_size:
        raise ValueError(
            "rank-local batch is not divisible by actor microbatch size; "
            f"rank_rows={rank_rows} micro={micro_size}"
        )

    denominators = np.zeros(rows, dtype=np.float64)
    microbatch_ids = np.full(rows, -1, dtype=np.int64)
    microbatch_id = 0
    for rank in range(world_size):
        rank_start = rank * rank_rows
        rank_end = rank_start + rank_rows
        for mini_start in range(rank_start, rank_end, mini_size):
            mini_end = min(mini_start + mini_size, rank_end)
            for micro_start in range(
                mini_start,
                mini_end,
                micro_size,
            ):
                micro_end = min(micro_start + micro_size, mini_end)
                denominator = float(
                    np.sum(token_weights[micro_start:micro_end])
                )
                if denominator <= 0:
                    raise AssertionError(
                        "token-mean actor microbatch has no response tokens: "
                        f"rank={rank} rows={micro_start}:{micro_end}"
                    )
                denominators[micro_start:micro_end] = denominator
                microbatch_ids[micro_start:micro_end] = microbatch_id
                microbatch_id += 1
    if np.any(denominators <= 0) or np.any(microbatch_ids < 0):
        raise AssertionError("incomplete actor microbatch reconstruction")
    return (
        denominators,
        token_weights / denominators,
        microbatch_ids,
        layout,
    )


def _global_optimizer_minibatch_token_mean_measure(
    token_weights,
    loss_layout,
):
    """Return the corrected actor's row measure for every optimizer mini-step.

    The global DataProto is dispatched as contiguous, equal rank chunks.
    Every rank consumes the same local mini index before its FSDP optimizer
    step.  The corrected actor all-reduces the response-token count for those
    synchronized local chunks, so rows at local mini index ``j`` on every
    rank share one denominator.  Microbatch boundaries do not enter this
    measure.
    """

    layout = _normalized_loss_layout(loss_layout)
    rows = len(token_weights)
    world_size = layout["world_size"]
    if rows == 0 or rows % world_size:
        raise ValueError(
            "loss-layout reconstruction requires a nonempty global batch "
            f"divisible by world_size; rows={rows} world_size={world_size}"
        )
    rank_rows = rows // world_size
    local_mini = layout["runtime_local_ppo_mini_batch_size"]
    local_minibatches = math.ceil(rank_rows / local_mini)

    denominators = np.zeros(rows, dtype=np.float64)
    optimizer_minibatch_ids = np.full(rows, -1, dtype=np.int64)
    for mini_index in range(local_minibatches):
        slices = []
        denominator = 0.0
        for rank in range(world_size):
            rank_start = rank * rank_rows
            start = rank_start + mini_index * local_mini
            stop = min(start + local_mini, rank_start + rank_rows)
            if start >= stop:
                raise AssertionError(
                    "data-parallel ranks have inconsistent optimizer-mini "
                    f"counts at mini_index={mini_index}"
                )
            slices.append((start, stop))
            denominator += float(np.sum(token_weights[start:stop]))
        if denominator <= 0:
            raise AssertionError(
                "global optimizer mini-batch has no response tokens: "
                f"mini_index={mini_index}"
            )
        for start, stop in slices:
            denominators[start:stop] = denominator
            optimizer_minibatch_ids[start:stop] = mini_index

    if (
        np.any(denominators <= 0)
        or np.any(optimizer_minibatch_ids < 0)
    ):
        raise AssertionError(
            "incomplete global optimizer-mini-batch reconstruction"
        )
    return (
        denominators,
        token_weights / denominators,
        optimizer_minibatch_ids,
        layout,
    )


def _loss_conservative_flux(
    uids,
    traj_uids,
    turns,
    outcomes,
    h_before,
    h_after,
    token_weights,
    valid,
    *,
    shuffled,
    loss_layout,
    actor_measure="legacy-micro",
):
    """Potential flux matched to the selected actor token-mean measure."""

    rows = len(valid)
    if np.any(valid & (token_weights <= 0)):
        raise AssertionError(
            "loss-conservative flux requires positive action-token mass"
        )
    if actor_measure == "legacy-micro":
        measure_fn = _microbatch_token_mean_measure
    elif actor_measure == "corrected-global-mini":
        measure_fn = _global_optimizer_minibatch_token_mean_measure
    else:
        raise ValueError(f"unknown actor measure {actor_measure!r}")
    (
        microbatch_denominators,
        row_loss_measure,
        microbatch_ids,
        normalized_layout,
    ) = measure_fn(token_weights, loss_layout)

    action_groups = defaultdict(list)
    for row, (uid, traj_uid, turn) in enumerate(
        zip(uids, traj_uids, turns)
    ):
        action_groups[
            (
                _stable_key(uid),
                _stable_key(traj_uid),
                int(turn),
            )
        ].append(row)

    representatives = []
    multiplicity = np.ones(rows, dtype=np.float64)
    action_loss_measure = np.zeros(rows, dtype=np.float64)
    for key, action_rows in action_groups.items():
        representative = action_rows[0]
        representatives.append(representative)
        multiplicity[action_rows] = float(len(action_rows))
        measure = float(np.sum(row_loss_measure[action_rows]))
        if measure <= 0:
            raise AssertionError(
                f"exact action has nonpositive actor loss measure: {key}"
            )
        action_loss_measure[action_rows] = measure
        for row in action_rows[1:]:
            checks = (
                bool(valid[row]) == bool(valid[representative]),
                float(outcomes[row]) == float(outcomes[representative]),
                float(token_weights[row])
                == float(token_weights[representative]),
            )
            for values in (h_before, h_after):
                left = float(values[representative])
                right = float(values[row])
                checks += (
                    (np.isnan(left) and np.isnan(right))
                    or abs(left - right) <= 1e-8,
                )
            if not all(checks):
                raise AssertionError(
                    "conflicting exact-copy rows for action key "
                    f"{key}"
                )
    representatives.sort()

    delta = np.zeros(rows, dtype=np.float64)
    delta[valid] = h_before[valid] - h_after[valid]
    by_prompt = defaultdict(list)
    for row in representatives:
        if valid[row]:
            by_prompt[_stable_key(uids[row])].append(row)
    potential_scale = {
        prompt: max(
            1.0,
            max(abs(float(delta[row])) for row in prompt_rows),
        )
        for prompt, prompt_rows in by_prompt.items()
    }
    loss_measure_reference = {
        prompt: min(
            float(action_loss_measure[row]) for row in prompt_rows
        )
        for prompt, prompt_rows in by_prompt.items()
    }

    used_delta = delta.copy()
    placebo_diagnostics = {}
    if shuffled:
        rep_index = {
            row: index for index, row in enumerate(representatives)
        }
        rep_delta = np.asarray(
            [delta[row] for row in representatives],
            dtype=np.float64,
        )
        rep_trajectories = np.asarray(
            [traj_uids[row] for row in representatives],
            dtype=object,
        )
        rep_strata = defaultdict(list)
        for row in representatives:
            if valid[row]:
                rep_strata[
                    (
                        _stable_key(uids[row]),
                        int(outcomes[row]),
                        int(round(h_before[row])),
                    )
                ].append(rep_index[row])
        shuffled_rep, placebo_diagnostics = _rotate_within_strata(
            rep_delta,
            rep_strata,
            rep_trajectories,
        )
        for action_rows in action_groups.values():
            representative = action_rows[0]
            used_delta[action_rows] = shuffled_rep[
                rep_index[representative]
            ]

    estimator_quality = np.zeros(rows, dtype=np.float64)
    process = np.zeros(rows, dtype=np.float64)
    scale_rows = np.zeros(rows, dtype=np.float64)
    reference_rows = np.zeros(rows, dtype=np.float64)
    for row in range(rows):
        if not valid[row]:
            continue
        prompt = _stable_key(uids[row])
        scale = potential_scale[prompt]
        reference = loss_measure_reference[prompt]
        scale_rows[row] = scale
        reference_rows[row] = reference
        estimator_quality[row] = used_delta[row] / scale
        process[row] = (
            reference
            * estimator_quality[row]
            / action_loss_measure[row]
        )
    if np.max(np.abs(process)) > 1.0 + 2e-6:
        raise AssertionError(
            "loss-conservative flux exceeded its unit bound: "
            f"{np.max(np.abs(process))}"
        )

    by_trajectory = defaultdict(list)
    for row in representatives:
        by_trajectory[
            (_stable_key(uids[row]), _stable_key(traj_uids[row]))
        ].append(row)
    endpoint_residuals = []
    for trajectory_rows in by_trajectory.values():
        ordered = sorted(
            trajectory_rows,
            key=lambda row: int(turns[row]),
        )
        if not ordered or not all(valid[row] for row in ordered):
            continue
        prompt = _stable_key(uids[ordered[0]])
        observed = sum(
            float(process[row])
            * float(action_loss_measure[row])
            for row in ordered
        )
        expected = (
            loss_measure_reference[prompt]
            / potential_scale[prompt]
            * (
                float(h_before[ordered[0]])
                - float(h_after[ordered[-1]])
            )
        )
        endpoint_residuals.append(observed - expected)
    maximum_endpoint_residual = (
        max(abs(value) for value in endpoint_residuals)
        if endpoint_residuals
        else 0.0
    )
    if not shuffled and maximum_endpoint_residual > 2e-5:
        raise AssertionError(
            "loss-conservative flux endpoint identity failed: "
            f"{maximum_endpoint_residual}"
        )

    diagnostics = {
        "loss_exact_copy_rows": rows - len(representatives),
        "loss_exact_copy_rate": (
            float((rows - len(representatives)) / rows) if rows else 0.0
        ),
        "potential_scale_min": (
            min(potential_scale.values()) if potential_scale else None
        ),
        "potential_scale_max": (
            max(potential_scale.values()) if potential_scale else None
        ),
        "loss_measure_reference_min": (
            min(loss_measure_reference.values())
            if loss_measure_reference
            else None
        ),
        "loss_measure_reference_max": (
            max(loss_measure_reference.values())
            if loss_measure_reference
            else None
        ),
        "loss_measure_weight_min": (
            float(np.min(action_loss_measure))
            if len(action_loss_measure)
            else None
        ),
        "loss_measure_weight_max": (
            float(np.max(action_loss_measure))
            if len(action_loss_measure)
            else None
        ),
        "loss_microbatch_token_denominator_min": (
            float(np.min(microbatch_denominators))
            if len(microbatch_denominators)
            else None
        ),
        "loss_microbatch_token_denominator_max": (
            float(np.max(microbatch_denominators))
            if len(microbatch_denominators)
            else None
        ),
        "loss_microbatches": int(np.max(microbatch_ids) + 1),
        "loss_layout": normalized_layout,
        "actor_loss_measure": actor_measure,
        "endpoint_identity_trajectories": len(endpoint_residuals),
        "endpoint_identity_residual_max": maximum_endpoint_residual,
    }
    diagnostics.update(placebo_diagnostics)
    return (
        process,
        estimator_quality,
        multiplicity,
        microbatch_denominators,
        action_loss_measure,
        scale_rows,
        reference_rows,
        diagnostics,
    )


def _weighted_center(values, weights, strata, valid):
    centered = np.zeros_like(values, dtype=np.float64)
    for rows in strata.values():
        rows = [row for row in rows if valid[row]]
        if not rows:
            continue
        row_array = np.asarray(rows, dtype=np.int64)
        denom = float(np.sum(weights[row_array]))
        if denom <= 0:
            continue
        mean = float(
            np.sum(values[row_array] * weights[row_array]) / denom
        )
        centered[row_array] = values[row_array] - mean
    return centered


def _trajectory_loo_center(
    values,
    weights,
    strata,
    valid,
    traj_uids,
):
    """Equal-trajectory leave-one-out baseline within each stratum."""

    centered = np.zeros_like(values, dtype=np.float64)
    peer_valid = np.zeros_like(valid, dtype=bool)
    for rows in strata.values():
        by_trajectory = defaultdict(list)
        for row in rows:
            if valid[row]:
                by_trajectory[_stable_key(traj_uids[row])].append(row)
        if len(by_trajectory) < 2:
            continue
        trajectory_means = {}
        for trajectory, trajectory_rows in by_trajectory.items():
            row_array = np.asarray(trajectory_rows, dtype=np.int64)
            denom = float(np.sum(weights[row_array]))
            if denom <= 0:
                continue
            trajectory_means[trajectory] = float(
                np.sum(values[row_array] * weights[row_array]) / denom
            )
        if len(trajectory_means) < 2:
            continue
        total = float(sum(trajectory_means.values()))
        count = len(trajectory_means)
        for trajectory, trajectory_rows in by_trajectory.items():
            if trajectory not in trajectory_means:
                continue
            peer_mean = (
                total - trajectory_means[trajectory]
            ) / float(count - 1)
            row_array = np.asarray(trajectory_rows, dtype=np.int64)
            centered[row_array] = values[row_array] - peer_mean
            peer_valid[row_array] = True
    return centered, peer_valid


def _trajectory_mass_balanced_loo(
    values,
    weights,
    strata,
    valid,
    traj_uids,
):
    """LOO process credit with exact token-weighted mass conservation."""

    centered = np.zeros_like(values, dtype=np.float64)
    peer_valid = np.zeros_like(valid, dtype=bool)
    for rows in strata.values():
        by_trajectory = defaultdict(list)
        for row in rows:
            if valid[row]:
                by_trajectory[_stable_key(traj_uids[row])].append(row)
        if len(by_trajectory) < 2:
            continue
        trajectory_weight = {}
        trajectory_mean = {}
        for trajectory, trajectory_rows in by_trajectory.items():
            row_array = np.asarray(trajectory_rows, dtype=np.int64)
            weight = float(np.sum(weights[row_array]))
            if weight <= 0:
                continue
            trajectory_weight[trajectory] = weight
            trajectory_mean[trajectory] = float(
                np.sum(values[row_array] * weights[row_array]) / weight
            )
        if len(trajectory_mean) < 2:
            continue
        minimum_weight = min(trajectory_weight.values())
        total_mean = float(sum(trajectory_mean.values()))
        count = len(trajectory_mean)
        for trajectory, trajectory_rows in by_trajectory.items():
            if trajectory not in trajectory_mean:
                continue
            peer_mean = (
                total_mean - trajectory_mean[trajectory]
            ) / float(count - 1)
            scale = minimum_weight / trajectory_weight[trajectory]
            row_array = np.asarray(trajectory_rows, dtype=np.int64)
            centered[row_array] = scale * (
                values[row_array] - peer_mean
            )
            peer_valid[row_array] = True
    return centered, peer_valid


def _equal_trajectory_residuals(
    process,
    weights,
    strata,
    valid,
    traj_uids,
):
    """Residual under an equal-trajectory outer aggregation."""

    residuals = []
    for rows in strata.values():
        by_trajectory = defaultdict(list)
        for row in rows:
            if valid[row]:
                by_trajectory[_stable_key(traj_uids[row])].append(row)
        trajectory_process_means = []
        for trajectory_rows in by_trajectory.values():
            row_array = np.asarray(trajectory_rows, dtype=np.int64)
            denom = float(np.sum(weights[row_array]))
            if denom <= 0:
                continue
            trajectory_process_means.append(
                float(
                    np.sum(process[row_array] * weights[row_array]) / denom
                )
            )
        if trajectory_process_means:
            residuals.append(abs(float(sum(trajectory_process_means))))
    return max(residuals) if residuals else 0.0


def _std_normalize(values, strata, valid):
    normalized = np.zeros_like(values, dtype=np.float64)
    for rows in strata.values():
        rows = [row for row in rows if valid[row]]
        if not rows:
            continue
        row_array = np.asarray(rows, dtype=np.int64)
        group = values[row_array]
        std = float(np.std(group, ddof=0))
        if std > 1e-12:
            normalized[row_array] = (group - float(np.mean(group))) / std
    return normalized


def compute_exact_regret_advantage(
    data,
    *,
    beta=0.25,
    cost_cap=2.0,
    variant="rank_safe",
    loss_layout=None,
):
    if variant not in VALID_VARIANTS:
        raise ValueError(
            f"unknown regret variant {variant!r}; expected {VALID_VARIANTS}"
        )
    if not (0 <= beta < 0.5):
        raise ValueError("beta must satisfy 0 <= beta < 0.5")
    if cost_cap <= 0:
        raise ValueError("cost_cap must be positive")

    if "response_mask" not in data.batch:
        from verl.trainer.ppo.ray_trainer import compute_response_mask

        data.batch["response_mask"] = compute_response_mask(data)
    response_mask = data.batch["response_mask"]
    if response_mask.ndim != 2:
        raise ValueError(
            f"response_mask must be 2-D, got {response_mask.shape}"
        )
    rows = int(response_mask.shape[0])

    uids = _object_array(_field(data, "uid"))
    traj_uids = _object_array(_field(data, "traj_uid"))
    turns = _int_array(_field(data, "turn_step"))
    episode_rewards = _float_array(_field(data, "episode_rewards"))
    regret = _float_array(_field(data, "exact_regret"))
    for name, value in (
        ("uid", uids),
        ("traj_uid", traj_uids),
        ("turn_step", turns),
        ("episode_rewards", episode_rewards),
        ("exact_regret", regret),
    ):
        if len(value) != rows:
            raise ValueError(
                f"{name} has {len(value)} rows but response_mask has {rows}"
            )

    outcomes, outcome_advantage, trajectories, prompt_trajectories = (
        _trajectory_outcomes(uids, traj_uids, episode_rewards)
    )
    oracle_valid = np.isfinite(regret)
    valid = oracle_valid.copy()
    quality = np.zeros(rows, dtype=np.float64)
    quality[oracle_valid] = (
        1.0
        - np.clip(regret[oracle_valid], 0.0, cost_cap)
        / float(cost_cap)
    )
    # Preserve the oracle-derived value before any placebo rotation.  This is
    # evidence only; the estimator continues from ``quality`` below.
    raw_quality = quality.copy()
    token_weights = (
        response_mask.detach().float().sum(dim=-1).cpu().numpy()
    ).astype(np.float64)

    outcome_turn_strata = defaultdict(list)
    prompt_turn_strata = defaultdict(list)
    action_keys = []
    for row, (uid, outcome, turn) in enumerate(
        zip(uids, outcomes, turns)
    ):
        prompt = _stable_key(uid)
        outcome_turn_strata[(prompt, int(outcome), int(turn))].append(row)
        prompt_turn_strata[(prompt, int(turn))].append(row)
        action_keys.append(
            (
                prompt,
                _stable_key(traj_uids[row]),
                int(turn),
            )
        )

    active_strata = outcome_turn_strata
    peer_valid = valid.copy()
    placebo_diagnostics = {}
    h_before = None
    h_after = None
    flux_copy_multiplicity = np.ones(rows, dtype=np.float64)
    flux_microbatch_denominator = np.zeros(rows, dtype=np.float64)
    flux_loss_measure_weight = np.zeros(rows, dtype=np.float64)
    flux_potential_scale = np.zeros(rows, dtype=np.float64)
    flux_loss_measure_reference = np.zeros(rows, dtype=np.float64)
    flux_diagnostics = {}
    gmloo_optimizer_minibatch_denominator = np.zeros(
        rows,
        dtype=np.float64,
    )
    gmloo_row_loss_measure = np.zeros(rows, dtype=np.float64)
    gmloo_diagnostics = {}
    flux_variants = {
        "progress_flux_complete",
        "progress_flux_complete_shuffled",
        "progress_flux_global_complete",
        "progress_flux_global_complete_shuffled",
    }
    gmloo_variants = {
        "progress_gmloo_complete",
        "progress_gmloo_complete_shuffled",
    }
    progress_variants = {
        "progress_loo",
        "progress_loo_shuffled",
        "progress_mass_loo",
        "progress_mass_loo_shuffled",
        "progress_mass_loo_complete",
        "progress_mass_loo_complete_shuffled",
        *flux_variants,
        *gmloo_variants,
    }
    complete_trajectory_variants = {
        "progress_mass_loo_complete",
        "progress_mass_loo_complete_shuffled",
        *flux_variants,
        *gmloo_variants,
    }
    complete_trajectory_rate = None
    complete_success_trajectory_rate = None
    complete_failure_trajectory_rate = None
    evidence_enabled = (
        os.environ.get("REGRET_EVIDENCE_ENABLED", "0") == "1"
    )
    if variant in progress_variants or evidence_enabled:
        h_after = _float_array(_field(data, "exact_hstar"))
        if len(h_after) != rows:
            raise ValueError(
                f"exact_hstar has {len(h_after)} rows but response_mask "
                f"has {rows}"
            )
        h_before = 1.0 + h_after - regret
    if variant in progress_variants:
        progress_valid = (
            oracle_valid
            & np.isfinite(h_after)
            & np.isfinite(h_before)
        )
        if np.any(
            progress_valid
            & (
                (h_before < -1e-6)
                | (np.abs(h_before - np.rint(h_before)) > 1e-5)
            )
        ):
            bad = h_before[
                progress_valid
                & (
                    (h_before < -1e-6)
                    | (np.abs(h_before - np.rint(h_before)) > 1e-5)
                )
            ]
            raise AssertionError(
                "reconstructed h*(s_t) must be a nonnegative integer; "
                f"examples={bad[:8].tolist()}"
            )
        complete_by_trajectory = {
            trajectory: bool(np.all(progress_valid[trajectory_rows]))
            for trajectory, trajectory_rows in trajectories.items()
        }
        complete_trajectory_rate = float(
            np.mean(list(complete_by_trajectory.values()))
        )
        complete_success = []
        complete_failure = []
        for trajectory, trajectory_rows in trajectories.items():
            outcome = float(outcomes[trajectory_rows[0]])
            target = (
                complete_success if outcome == 1.0 else complete_failure
            )
            target.append(float(complete_by_trajectory[trajectory]))
        complete_success_trajectory_rate = (
            float(np.mean(complete_success))
            if complete_success
            else None
        )
        complete_failure_trajectory_rate = (
            float(np.mean(complete_failure))
            if complete_failure
            else None
        )
        if variant in complete_trajectory_variants:
            row_complete = np.asarray(
                [
                    complete_by_trajectory[
                        (_stable_key(uid), _stable_key(traj_uid))
                    ]
                    for uid, traj_uid in zip(uids, traj_uids)
                ],
                dtype=bool,
            )
            valid = progress_valid & row_complete
        else:
            valid = progress_valid

        active_strata = defaultdict(list)
        for row, (uid, outcome) in enumerate(zip(uids, outcomes)):
            if valid[row]:
                active_strata[
                    (
                        _stable_key(uid),
                        int(outcome),
                        int(round(h_before[row])),
                    )
                ].append(row)

    if variant in flux_variants:
        (
            process,
            quality,
            flux_copy_multiplicity,
            flux_microbatch_denominator,
            flux_loss_measure_weight,
            flux_potential_scale,
            flux_loss_measure_reference,
            flux_diagnostics,
        ) = _loss_conservative_flux(
            uids,
            traj_uids,
            turns,
            outcomes,
            h_before,
            h_after,
            token_weights,
            valid,
            shuffled=variant.endswith("_shuffled"),
            loss_layout=loss_layout,
            actor_measure=(
                "corrected-global-mini"
                if "_global_" in variant
                else "legacy-micro"
            ),
        )
        peer_valid = np.zeros_like(valid, dtype=bool)
        placebo_diagnostics = dict(flux_diagnostics)
    elif variant in gmloo_variants:
        (
            gmloo_optimizer_minibatch_denominator,
            gmloo_row_loss_measure,
            gmloo_minibatch_ids,
            gmloo_layout,
        ) = _global_optimizer_minibatch_token_mean_measure(
            token_weights,
            loss_layout,
        )
        if variant.endswith("_shuffled"):
            quality, placebo_diagnostics = (
                _rotate_action_copies_within_strata(
                    quality,
                    active_strata,
                    traj_uids,
                    action_keys,
                )
            )
        process, peer_valid = _trajectory_mass_balanced_loo(
            quality,
            gmloo_row_loss_measure,
            active_strata,
            valid,
            traj_uids,
        )
        gmloo_diagnostics = {
            "loss_layout": gmloo_layout,
            "optimizer_minibatches": int(
                np.max(gmloo_minibatch_ids) + 1
            ),
            "optimizer_minibatch_token_denominator_min": float(
                np.min(gmloo_optimizer_minibatch_denominator)
            ),
            "optimizer_minibatch_token_denominator_max": float(
                np.max(gmloo_optimizer_minibatch_denominator)
            ),
        }
    elif variant == "shuffled":
        quality, placebo_diagnostics = (
            _rotate_action_copies_within_strata(
            quality,
            outcome_turn_strata,
            traj_uids,
            action_keys,
        )
        )
        process = _weighted_center(
            quality,
            token_weights,
            outcome_turn_strata,
            valid,
        )
    elif variant == "naive_std":
        # Deliberately reproduces the unsafe control: the dense channel is
        # independently standardized across outcomes at each prompt/turn.
        process = _std_normalize(
            quality,
            prompt_turn_strata,
            valid,
        )
    elif variant in {
        "turn_loo",
        "progress_loo",
        "progress_loo_shuffled",
    }:
        if variant == "progress_loo_shuffled":
            quality, placebo_diagnostics = (
                _rotate_action_copies_within_strata(
                quality,
                active_strata,
                traj_uids,
                action_keys,
            )
            )
        process, peer_valid = _trajectory_loo_center(
            quality,
            token_weights,
            active_strata,
            valid,
            traj_uids,
        )
    elif variant in {
        "turn_mass_loo",
        "progress_mass_loo",
        "progress_mass_loo_shuffled",
        "progress_mass_loo_complete",
        "progress_mass_loo_complete_shuffled",
    }:
        if variant in {
            "progress_mass_loo_shuffled",
            "progress_mass_loo_complete_shuffled",
        }:
            quality, placebo_diagnostics = (
                _rotate_action_copies_within_strata(
                quality,
                active_strata,
                traj_uids,
                action_keys,
            )
            )
        process, peer_valid = _trajectory_mass_balanced_loo(
            quality,
            token_weights,
            active_strata,
            valid,
            traj_uids,
        )
    else:
        process = _weighted_center(
            quality,
            token_weights,
            outcome_turn_strata,
            valid,
        )

    sequence_advantage = outcome_advantage + beta * process

    mixed_margins = []
    outcome_group_counts = Counter()
    outcome_group_trajectory_counts = Counter()
    outcome_group_row_counts = Counter()
    outcome_group_token_mass = Counter()
    outcome_group_abs_process_mass = Counter()
    outcome_group_process_max = Counter()
    outcome_group_process_stds = defaultdict(list)
    outcome_group_nonzero_process = Counter()
    for prompt, prompt_trajs in prompt_trajectories.items():
        prompt_rows = [
            row for row, uid in enumerate(uids)
            if _stable_key(uid) == prompt
        ]
        success_rows = [
            row for row in prompt_rows if outcomes[row] == 1
        ]
        failure_rows = [
            row for row in prompt_rows if outcomes[row] == 0
        ]
        if success_rows and failure_rows:
            group_kind = "mixed"
        elif success_rows:
            group_kind = "all_pass"
        else:
            group_kind = "all_fail"
        weights = token_weights[prompt_rows]
        effective_process = beta * process[prompt_rows]
        weight_sum = float(np.sum(weights))
        outcome_group_counts[group_kind] += 1
        outcome_group_trajectory_counts[group_kind] += len(prompt_trajs)
        outcome_group_row_counts[group_kind] += len(prompt_rows)
        outcome_group_token_mass[group_kind] += weight_sum
        outcome_group_abs_process_mass[group_kind] += float(
            np.sum(np.abs(effective_process) * weights)
        )
        if len(effective_process):
            outcome_group_process_max[group_kind] = max(
                float(outcome_group_process_max[group_kind]),
                float(np.max(np.abs(effective_process))),
            )
        if weight_sum > 0:
            center = float(
                np.sum(effective_process * weights) / weight_sum
            )
            std = float(
                np.sqrt(
                    np.sum(weights * (effective_process - center) ** 2)
                    / weight_sum
                )
            )
            outcome_group_process_stds[group_kind].append(std)
        if np.any(np.abs(effective_process) > 1e-12):
            outcome_group_nonzero_process[group_kind] += 1
        if success_rows and failure_rows:
            mixed_margins.append(
                float(
                    np.min(sequence_advantage[success_rows])
                    - np.max(sequence_advantage[failure_rows])
                )
            )
    if variant in SAFE_VARIANTS and mixed_margins:
        lower_bound = 1.0 - 2.0 * beta
        if min(mixed_margins) < lower_bound - 2e-6:
            raise AssertionError(
                "outcome-order invariant failed: "
                f"observed={min(mixed_margins):.8f} "
                f"bound={lower_bound:.8f}"
            )

    device = response_mask.device
    dtype = data.batch["token_level_rewards"].dtype
    seq_tensor = torch.as_tensor(
        sequence_advantage, device=device, dtype=dtype
    )
    advantages = seq_tensor.unsqueeze(-1) * response_mask
    data.batch["advantages"] = advantages
    data.batch["returns"] = advantages.clone()

    if evidence_enabled:
        from agentic_evidence import capture_training_evidence

        evidence_fields = {
            "prompt_uid": uids,
            "trajectory_uid": traj_uids,
            "turn": turns,
            "episode_reward": episode_rewards,
            "episode_length": _field(data, "episode_lengths"),
            "action_valid": _field(data, "is_action_valid"),
            "exact_regret": regret,
            "exact_hstar_before": h_before,
            "exact_hstar_after": h_after,
            "state_hash_before": _field(data, "state_hash_before"),
            "state_hash_after": _field(data, "state_hash_after"),
            "core_state_hash_before": _field(
                data, "core_state_hash_before"
            ),
            "core_state_hash_after": _field(
                data, "core_state_hash_after"
            ),
            "outcome": outcomes,
            "outcome_advantage": outcome_advantage,
            "raw_quality": raw_quality,
            "estimator_quality": quality,
            "process_advantage": process,
            "sequence_advantage": sequence_advantage,
            "peer_valid": peer_valid,
            "process_eligible": valid,
            "response_tokens": token_weights,
            "variant": np.asarray([variant] * rows, dtype=object),
            "beta": np.full(rows, beta, dtype=np.float64),
            "cost_cap": np.full(rows, cost_cap, dtype=np.float64),
        }
        if variant in flux_variants:
            raw_potential_delta = np.zeros(rows, dtype=np.float64)
            raw_potential_delta[progress_valid] = (
                h_before[progress_valid] - h_after[progress_valid]
            )
            evidence_fields.update(
                {
                    "raw_potential_delta": raw_potential_delta,
                    "loss_copy_multiplicity": (
                        flux_copy_multiplicity
                    ),
                    "loss_microbatch_token_denominator": (
                        flux_microbatch_denominator
                    ),
                    "loss_measure_weight": (
                        flux_loss_measure_weight
                    ),
                    "potential_scale": flux_potential_scale,
                    "loss_measure_reference": (
                        flux_loss_measure_reference
                    ),
                }
            )
            normalized_layout = _normalized_loss_layout(loss_layout)
            for name, value in normalized_layout.items():
                evidence_fields[f"loss_layout_{name}"] = np.asarray(
                    [value] * rows,
                    dtype=object,
                )
        elif variant in gmloo_variants:
            evidence_fields.update(
                {
                    "loss_optimizer_minibatch_token_denominator": (
                        gmloo_optimizer_minibatch_denominator
                    ),
                    "loss_measure_row_weight": gmloo_row_loss_measure,
                }
            )
            normalized_layout = _normalized_loss_layout(loss_layout)
            for name, value in normalized_layout.items():
                evidence_fields[f"loss_layout_{name}"] = np.asarray(
                    [value] * rows,
                    dtype=object,
                )
        for planner_name in (
            "exact_planner_status_before",
            "exact_planner_status_after",
            "exact_planner_seconds",
            "exact_planner_cache_hit",
            "exact_oracle_transition_valid",
        ):
            if planner_name in data.non_tensor_batch:
                evidence_fields[planner_name] = (
                    data.non_tensor_batch[planner_name]
                )
        for optional_name in (
            "rewards",
            "tool_callings",
            "data_source",
        ):
            if optional_name in data.non_tensor_batch:
                evidence_fields[optional_name] = (
                    data.non_tensor_batch[optional_name]
                )
        for name, values in data.non_tensor_batch.items():
            if "success_rate" in name:
                evidence_fields[name] = values
        capture_training_evidence(evidence_fields, rows=rows)

    regret_counts = Counter(
        str(int(value)) if float(value).is_integer() else f"{value:.3g}"
        for value in regret[oracle_valid]
    )
    process_nonzero = np.abs(process) > 1e-12
    weighted_residual = float(np.sum(process * token_weights))
    loss_measure_process_mass = (
        float(
            np.sum(
                process
                * token_weights
                / flux_microbatch_denominator
            )
        )
        if variant in flux_variants
        else None
    )
    gmloo_loss_measure_process_mass = (
        float(np.sum(process * gmloo_row_loss_measure))
        if variant in gmloo_variants
        else None
    )
    out_of_range = int(
        np.sum(
            oracle_valid
            & ((regret < -1e-6) | (regret > cost_cap + 1e-6))
        )
    )
    diagnostics = {
        "variant": variant,
        "beta": beta,
        "cost_cap": cost_cap,
        "rows": rows,
        "trajectories": len(trajectories),
        "prompt_groups": len(prompt_trajectories),
        "oracle_coverage": float(np.mean(oracle_valid)),
        "process_eligible_coverage": float(np.mean(valid)),
        "complete_trajectory_rate": complete_trajectory_rate,
        "complete_success_trajectory_rate": (
            complete_success_trajectory_rate
        ),
        "complete_failure_trajectory_rate": (
            complete_failure_trajectory_rate
        ),
        "regret_counts": dict(sorted(regret_counts.items())),
        "out_of_range_regret": out_of_range,
        "process_nonzero_rate": float(np.mean(process_nonzero)),
        "process_abs_mean": float(np.mean(np.abs(process))),
        "process_abs_max": float(np.max(np.abs(process))),
        "global_token_weighted_process_sum": weighted_residual,
        "global_microbatch_loss_measure_process_sum": (
            loss_measure_process_mass
        ),
        "global_optimizer_minibatch_loss_measure_process_sum": (
            gmloo_loss_measure_process_mass
        ),
        "equal_trajectory_stratum_residual_max": (
            _equal_trajectory_residuals(
                process,
                token_weights,
                active_strata,
                valid,
                traj_uids,
            )
        ),
        "external_peer_coverage": float(np.mean(peer_valid)),
        "peer_coordinate": (
            (
                "global_optimizer_minibatch_hstar_flux"
                if "_global_" in variant
                else "microbatch_token_mean_hstar_flux"
            )
            if variant in flux_variants
            else (
                "global_optimizer_minibatch_hstar_loo"
                if variant in gmloo_variants
                else (
                    "hstar_before"
                    if variant in progress_variants
                    else "turn"
                )
            )
        ),
        "peer_strata": len(active_strata),
        "mixed_prompt_groups": len(mixed_margins),
        "minimum_success_failure_margin": (
            min(mixed_margins) if mixed_margins else None
        ),
        "theoretical_minimum_margin": (
            1.0 - 2.0 * beta
            if variant in SAFE_VARIANTS
            else None
        ),
        "homogeneous_outcome_pressure": {
            kind: {
                "groups": int(outcome_group_counts[kind]),
                "trajectories": int(
                    outcome_group_trajectory_counts[kind]
                ),
                "rows": int(outcome_group_row_counts[kind]),
                "token_mass": float(outcome_group_token_mass[kind]),
                "groups_with_nonzero_process": int(
                    outcome_group_nonzero_process[kind]
                ),
                "effective_process_abs_mean": (
                    float(
                        outcome_group_abs_process_mass[kind]
                        / outcome_group_token_mass[kind]
                    )
                    if outcome_group_token_mass[kind] > 0
                    else None
                ),
                "effective_process_abs_max": float(
                    outcome_group_process_max[kind]
                ),
                "mean_within_group_effective_process_std": (
                    float(np.mean(outcome_group_process_stds[kind]))
                    if outcome_group_process_stds[kind]
                    else None
                ),
            }
            for kind in ("all_fail", "mixed", "all_pass")
        },
    }
    if "exact_planner_status_after" in data.non_tensor_batch:
        diagnostics["planner_status_after_counts"] = dict(
            sorted(
                Counter(
                    str(value)
                    for value in _object_array(
                        data.non_tensor_batch[
                            "exact_planner_status_after"
                        ]
                    )
                ).items()
            )
        )
    if "exact_planner_seconds" in data.non_tensor_batch:
        planner_seconds = _float_array(
            data.non_tensor_batch["exact_planner_seconds"]
        )
        finite_seconds = planner_seconds[np.isfinite(planner_seconds)]
        diagnostics["planner_seconds_mean"] = (
            float(np.mean(finite_seconds))
            if len(finite_seconds)
            else None
        )
        diagnostics["planner_seconds_max"] = (
            float(np.max(finite_seconds))
            if len(finite_seconds)
            else None
        )
    if "exact_planner_cache_hit" in data.non_tensor_batch:
        cache_hits = np.asarray(
            data.non_tensor_batch["exact_planner_cache_hit"],
            dtype=bool,
        ).reshape(-1)
        diagnostics["planner_cache_hit_rate"] = float(
            np.mean(cache_hits)
        )
    diagnostics.update(placebo_diagnostics)
    diagnostics.update(gmloo_diagnostics)
    print(
        "[exact_regret_advantage] "
        + json.dumps(diagnostics, sort_keys=True),
        flush=True,
    )
    data.meta_info["exact_regret_diagnostics"] = diagnostics
    return data


def _config_path(config, *keys):
    value = config
    for key in keys:
        if hasattr(value, "get"):
            value = value.get(key)
        else:
            value = getattr(value, key)
        if value is None:
            raise ValueError(
                "missing trainer config path " + ".".join(keys)
            )
    return value


def _loss_layout_from_config(config):
    actor = _config_path(config, "actor_rollout_ref", "actor")
    rollout = _config_path(config, "actor_rollout_ref", "rollout")
    trainer = _config_path(config, "trainer")
    policy_loss = actor.get("policy_loss", {})
    layout = {
        "world_size": (
            int(_config_path(trainer, "n_gpus_per_node"))
            * int(_config_path(trainer, "nnodes"))
        ),
        "ppo_mini_batch_size": int(
            _config_path(actor, "ppo_mini_batch_size")
        ),
        "ppo_micro_batch_size_per_gpu": int(
            _config_path(actor, "ppo_micro_batch_size_per_gpu")
        ),
        "use_dynamic_bsz": bool(
            _config_path(actor, "use_dynamic_bsz")
        ),
        "loss_agg_mode": str(
            _config_path(actor, "loss_agg_mode")
        ),
        "multi_turn": bool(
            _config_path(rollout, "multi_turn", "enable")
        ),
        "policy_loss_mode": str(
            policy_loss.get("loss_mode", "vanilla")
        ),
        "actor_rollout_n": int(rollout.get("n", 1)),
    }
    return _normalized_loss_layout(layout)


def install(config=None):
    """Patch sdar's GRPO dispatch inside the current Ray TaskRunner."""
    from verl.trainer.ppo import ray_trainer

    if getattr(ray_trainer.compute_advantage, "_exact_regret_patched", False):
        return
    variant = os.environ.get("REGRET_VARIANT", "rank_safe")
    beta = float(os.environ.get("REGRET_BETA", "0.25"))
    cost_cap = float(os.environ.get("REGRET_COST_CAP", "2.0"))
    flux_variants = {
        "progress_flux_complete",
        "progress_flux_complete_shuffled",
        "progress_flux_global_complete",
        "progress_flux_global_complete_shuffled",
    }
    loss_measure_variants = flux_variants | {
        "progress_gmloo_complete",
        "progress_gmloo_complete_shuffled",
    }
    loss_layout = (
        _loss_layout_from_config(config)
        if variant in loss_measure_variants
        else None
    )
    original = ray_trainer.compute_advantage

    def patched(data, adv_estimator, *args, **kwargs):
        # The surrounding trainer is deliberately configured as GRPO so all
        # critic-free setup and validation paths stay identical.
        if adv_estimator == ray_trainer.AdvantageEstimator.GRPO:
            return compute_exact_regret_advantage(
                data,
                beta=beta,
                cost_cap=cost_cap,
                variant=variant,
                loss_layout=loss_layout,
            )
        return original(data, adv_estimator, *args, **kwargs)

    patched._exact_regret_patched = True
    ray_trainer.compute_advantage = patched
    print(
        "[exact_regret_advantage] installed "
        f"variant={variant} beta={beta} cost_cap={cost_cap} "
        f"loss_layout={json.dumps(loss_layout, sort_keys=True)}",
        flush=True,
    )
