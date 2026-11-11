"""RegretShield-GRPO advantage overlay.

Complete exact-label trajectories use the existing global actor-measure
LexiFlux coefficient.  In incomplete trajectories, exact regressive
transitions receive negative-only fallback credit while exact progress,
neutral, and missing transitions receive zero fallback credit.
"""

from __future__ import annotations

import json
import os
from collections import Counter, defaultdict

import numpy as np
import torch

import agentic_regret_algo as base


VARIANT = "progress_flux_global_regretshield"


def _capture_evidence(
    data,
    *,
    rows,
    uids,
    traj_uids,
    turns,
    episode_rewards,
    outcomes,
    outcome_advantage,
    raw_quality,
    estimator_quality,
    process,
    sequence_advantage,
    progress_valid,
    h_before,
    h_after,
    token_weights,
    multiplicity,
    denominators,
    action_measure,
    scale,
    reference,
    row_complete,
    fallback,
    beta,
    cost_cap,
    loss_layout,
):
    if os.environ.get("REGRET_EVIDENCE_ENABLED", "0") != "1":
        return
    from agentic_evidence import capture_training_evidence

    fields = {
        "prompt_uid": uids,
        "trajectory_uid": traj_uids,
        "turn": turns,
        "episode_reward": episode_rewards,
        "episode_length": base._field(data, "episode_lengths"),
        "action_valid": base._field(data, "is_action_valid"),
        "exact_regret": base._float_array(
            base._field(data, "exact_regret")
        ),
        "exact_hstar_before": h_before,
        "exact_hstar_after": h_after,
        "state_hash_before": base._field(data, "state_hash_before"),
        "state_hash_after": base._field(data, "state_hash_after"),
        "core_state_hash_before": base._field(
            data, "core_state_hash_before"
        ),
        "core_state_hash_after": base._field(
            data, "core_state_hash_after"
        ),
        "outcome": outcomes,
        "outcome_advantage": outcome_advantage,
        "raw_quality": raw_quality,
        "estimator_quality": estimator_quality,
        "process_advantage": process,
        "sequence_advantage": sequence_advantage,
        "peer_valid": np.zeros(rows, dtype=bool),
        "process_eligible": progress_valid,
        "response_tokens": token_weights,
        "variant": np.asarray([VARIANT] * rows, dtype=object),
        "beta": np.full(rows, beta, dtype=np.float64),
        "cost_cap": np.full(rows, cost_cap, dtype=np.float64),
        "raw_potential_delta": np.where(
            progress_valid, h_before - h_after, 0.0
        ),
        "loss_copy_multiplicity": multiplicity,
        "loss_microbatch_token_denominator": denominators,
        "loss_measure_weight": action_measure,
        "potential_scale": scale,
        "loss_measure_reference": reference,
        "regretshield_trajectory_complete": row_complete,
        "regretshield_fallback": fallback,
    }
    normalized_layout = base._normalized_loss_layout(loss_layout)
    for name, value in normalized_layout.items():
        fields[f"loss_layout_{name}"] = np.asarray(
            [value] * rows, dtype=object
        )
    for planner_name in (
        "exact_planner_status_before",
        "exact_planner_status_after",
        "exact_planner_seconds",
        "exact_planner_cache_hit",
        "exact_oracle_transition_valid",
    ):
        if planner_name in data.non_tensor_batch:
            fields[planner_name] = data.non_tensor_batch[planner_name]
    for optional_name in ("rewards", "tool_callings", "data_source"):
        if optional_name in data.non_tensor_batch:
            fields[optional_name] = data.non_tensor_batch[optional_name]
    for name, values in data.non_tensor_batch.items():
        if "success_rate" in name:
            fields[name] = values
    capture_training_evidence(fields, rows=rows)


def compute_regretshield_advantage(
    data,
    *,
    beta=0.25,
    cost_cap=2.0,
    loss_layout,
):
    if not 0 <= beta < 0.5:
        raise ValueError("beta must satisfy 0 <= beta < 0.5")
    if cost_cap <= 0:
        raise ValueError("cost_cap must be positive")
    if loss_layout is None:
        raise ValueError("RegretShield requires an explicit actor loss layout")

    if "response_mask" not in data.batch:
        from verl.trainer.ppo.ray_trainer import compute_response_mask

        data.batch["response_mask"] = compute_response_mask(data)
    response_mask = data.batch["response_mask"]
    if response_mask.ndim != 2:
        raise ValueError("response_mask must be two-dimensional")
    rows = int(response_mask.shape[0])

    uids = base._object_array(base._field(data, "uid"))
    traj_uids = base._object_array(base._field(data, "traj_uid"))
    turns = base._int_array(base._field(data, "turn_step"))
    episode_rewards = base._float_array(
        base._field(data, "episode_rewards")
    )
    regret = base._float_array(base._field(data, "exact_regret"))
    h_after = base._float_array(base._field(data, "exact_hstar"))
    for name, values in (
        ("uid", uids),
        ("traj_uid", traj_uids),
        ("turn_step", turns),
        ("episode_rewards", episode_rewards),
        ("exact_regret", regret),
        ("exact_hstar", h_after),
    ):
        if len(values) != rows:
            raise ValueError(f"{name} rows do not match response_mask")

    outcomes, outcome_advantage, trajectories, prompt_trajectories = (
        base._trajectory_outcomes(
            uids, traj_uids, episode_rewards
        )
    )
    h_before = 1.0 + h_after - regret
    progress_valid = (
        np.isfinite(regret)
        & np.isfinite(h_before)
        & np.isfinite(h_after)
    )
    if np.any(
        progress_valid
        & (
            (h_before < -1e-6)
            | (np.abs(h_before - np.rint(h_before)) > 1e-5)
        )
    ):
        raise AssertionError("exact h*(s_t) must be a nonnegative integer")

    complete_by_trajectory = {
        trajectory: bool(np.all(progress_valid[trajectory_rows]))
        for trajectory, trajectory_rows in trajectories.items()
    }
    row_complete = np.asarray(
        [
            complete_by_trajectory[
                (base._stable_key(uid), base._stable_key(traj_uid))
            ]
            for uid, traj_uid in zip(uids, traj_uids)
        ],
        dtype=bool,
    )
    full_valid = progress_valid & row_complete
    token_weights = (
        response_mask.detach().float().sum(dim=-1).cpu().numpy()
    ).astype(np.float64)

    full = base._loss_conservative_flux(
        uids,
        traj_uids,
        turns,
        outcomes,
        h_before,
        h_after,
        token_weights,
        full_valid,
        shuffled=False,
        loss_layout=loss_layout,
        actor_measure="corrected-global-mini",
    )
    partial = base._loss_conservative_flux(
        uids,
        traj_uids,
        turns,
        outcomes,
        h_before,
        h_after,
        token_weights,
        progress_valid,
        shuffled=False,
        loss_layout=loss_layout,
        actor_measure="corrected-global-mini",
    )
    (
        full_process,
        full_quality,
        full_multiplicity,
        full_denominators,
        full_measure,
        full_scale,
        full_reference,
        full_diagnostics,
    ) = full
    (
        partial_process,
        partial_quality,
        partial_multiplicity,
        partial_denominators,
        partial_measure,
        partial_scale,
        partial_reference,
        partial_diagnostics,
    ) = partial
    for left, right, name in (
        (full_multiplicity, partial_multiplicity, "multiplicity"),
        (full_denominators, partial_denominators, "denominator"),
        (full_measure, partial_measure, "actor measure"),
    ):
        if not np.allclose(left, right, atol=1e-12, rtol=1e-10):
            raise AssertionError(f"full/partial {name} mismatch")

    process = np.zeros(rows, dtype=np.float64)
    estimator_quality = np.zeros(rows, dtype=np.float64)
    scale = np.zeros(rows, dtype=np.float64)
    reference = np.zeros(rows, dtype=np.float64)
    process[row_complete] = full_process[row_complete]
    estimator_quality[row_complete] = full_quality[row_complete]
    scale[row_complete] = full_scale[row_complete]
    reference[row_complete] = full_reference[row_complete]
    incomplete_exact = (~row_complete) & progress_valid
    process[incomplete_exact] = np.minimum(
        0.0, partial_process[incomplete_exact]
    )
    estimator_quality[incomplete_exact] = np.minimum(
        0.0, partial_quality[incomplete_exact]
    )
    scale[incomplete_exact] = partial_scale[incomplete_exact]
    reference[incomplete_exact] = partial_reference[incomplete_exact]
    fallback = incomplete_exact & (process < -1e-12)

    if np.any(process[~row_complete] > 1e-12):
        raise AssertionError("incomplete trajectory gained positive process")
    if np.any(np.abs(process[~progress_valid]) > 1e-12):
        raise AssertionError("missing exact label gained process")
    if np.max(np.abs(process)) > 1.0 + 2e-6:
        raise AssertionError("RegretShield exceeded unit bound")

    sequence_advantage = outcome_advantage + beta * process
    mixed_margins = []
    for prompt, prompt_trajs in prompt_trajectories.items():
        prompt_rows = np.asarray(
            [
                row
                for row, uid in enumerate(uids)
                if base._stable_key(uid) == prompt
            ],
            dtype=np.int64,
        )
        success = prompt_rows[outcomes[prompt_rows] == 1]
        failure = prompt_rows[outcomes[prompt_rows] == 0]
        if len(success) and len(failure):
            mixed_margins.append(
                float(
                    np.min(sequence_advantage[success])
                    - np.max(sequence_advantage[failure])
                )
            )
    if mixed_margins and min(mixed_margins) < 1.0 - 2.0 * beta - 2e-6:
        raise AssertionError("RegretShield outcome ordering failed")

    device = response_mask.device
    dtype = data.batch["token_level_rewards"].dtype
    sequence_tensor = torch.as_tensor(
        sequence_advantage, device=device, dtype=dtype
    )
    advantages = sequence_tensor.unsqueeze(-1) * response_mask
    data.batch["advantages"] = advantages
    data.batch["returns"] = advantages.clone()

    raw_quality = np.zeros(rows, dtype=np.float64)
    raw_quality[progress_valid] = (
        1.0
        - np.clip(regret[progress_valid], 0.0, cost_cap)
        / float(cost_cap)
    )
    _capture_evidence(
        data,
        rows=rows,
        uids=uids,
        traj_uids=traj_uids,
        turns=turns,
        episode_rewards=episode_rewards,
        outcomes=outcomes,
        outcome_advantage=outcome_advantage,
        raw_quality=raw_quality,
        estimator_quality=estimator_quality,
        process=process,
        sequence_advantage=sequence_advantage,
        progress_valid=progress_valid,
        h_before=h_before,
        h_after=h_after,
        token_weights=token_weights,
        multiplicity=full_multiplicity,
        denominators=full_denominators,
        action_measure=full_measure,
        scale=scale,
        reference=reference,
        row_complete=row_complete,
        fallback=fallback,
        beta=beta,
        cost_cap=cost_cap,
        loss_layout=loss_layout,
    )

    complete_values = list(complete_by_trajectory.values())
    diagnostics = {
        "variant": VARIANT,
        "beta": beta,
        "cost_cap": cost_cap,
        "rows": rows,
        "trajectories": len(trajectories),
        "prompt_groups": len(prompt_trajectories),
        "oracle_coverage": float(np.mean(progress_valid)),
        "complete_trajectory_rate": float(np.mean(complete_values)),
        "process_eligible_coverage": float(np.mean(progress_valid)),
        "process_nonzero_rate": float(np.mean(np.abs(process) > 1e-12)),
        "fallback_rows": int(np.sum(fallback)),
        "fallback_row_rate": float(np.mean(fallback)),
        "fallback_actor_mass": float(
            -np.sum(process[fallback] * full_measure[fallback])
        ),
        "incomplete_positive_process_rows": int(
            np.sum((~row_complete) & (process > 1e-12))
        ),
        "missing_nonzero_process_rows": int(
            np.sum((~progress_valid) & (np.abs(process) > 1e-12))
        ),
        "minimum_success_failure_margin": (
            min(mixed_margins) if mixed_margins else None
        ),
        "theoretical_minimum_margin": 1.0 - 2.0 * beta,
        "full_flux": full_diagnostics,
        "partial_flux": partial_diagnostics,
        "planner_status_after_counts": dict(
            sorted(
                Counter(
                    str(value)
                    for value in base._object_array(
                        data.non_tensor_batch.get(
                            "exact_planner_status_after",
                            np.asarray([], dtype=object),
                        )
                    )
                ).items()
            )
        ),
    }
    if "exact_planner_seconds" in data.non_tensor_batch:
        seconds = base._float_array(
            data.non_tensor_batch["exact_planner_seconds"]
        )
        finite = seconds[np.isfinite(seconds)]
        diagnostics["planner_seconds_mean"] = (
            float(np.mean(finite)) if len(finite) else None
        )
        diagnostics["planner_seconds_max"] = (
            float(np.max(finite)) if len(finite) else None
        )
    if "exact_planner_cache_hit" in data.non_tensor_batch:
        cache = np.asarray(
            data.non_tensor_batch["exact_planner_cache_hit"], dtype=bool
        ).reshape(-1)
        diagnostics["planner_cache_hit_rate"] = float(np.mean(cache))
    print(
        "[regretshield_advantage] "
        + json.dumps(diagnostics, sort_keys=True),
        flush=True,
    )
    data.meta_info["exact_regret_diagnostics"] = diagnostics
    return data


def install(config=None):
    """Patch the GRPO dispatch for the opt-in RegretShield entrypoint."""
    from verl.trainer.ppo import ray_trainer

    if getattr(ray_trainer.compute_advantage, "_exact_regret_patched", False):
        return
    configured_variant = os.environ.get("REGRET_VARIANT", VARIANT)
    if configured_variant != VARIANT:
        raise ValueError(
            f"RegretShield module requires REGRET_VARIANT={VARIANT}, "
            f"got {configured_variant!r}"
        )
    beta = float(os.environ.get("REGRET_BETA", "0.25"))
    cost_cap = float(os.environ.get("REGRET_COST_CAP", "2.0"))
    loss_layout = base._loss_layout_from_config(config)
    original = ray_trainer.compute_advantage

    def patched(data, adv_estimator, *args, **kwargs):
        if adv_estimator == ray_trainer.AdvantageEstimator.GRPO:
            return compute_regretshield_advantage(
                data,
                beta=beta,
                cost_cap=cost_cap,
                loss_layout=loss_layout,
            )
        return original(data, adv_estimator, *args, **kwargs)

    patched._exact_regret_patched = True
    ray_trainer.compute_advantage = patched
    print(
        "[regretshield_advantage] installed "
        f"variant={VARIANT} beta={beta} cost_cap={cost_cap} "
        f"loss_layout={json.dumps(loss_layout, sort_keys=True)}",
        flush=True,
    )

