#!/usr/bin/env python3
"""Setup-matched CAST equation comparators for ALFWorld.

This adapter implements Equation 8 of CAST (arXiv:2607.25308v1):

    A_it = A_i^outcome + alpha * asinh(N(s_t)-N(s_{t+1}))
           / (RMS_batch(asinh(drop)) + epsilon).

``cast_grpo`` uses the paper's group-normalized terminal outcome advantage.
``cast_progpo`` is a deliberately stronger compositional comparator that adds
the same solver signal to the deployed ProGPO parent.  It is not called CAST
in reports.  ``parent`` delegates to ProGPO exactly.

The ALFWorld exact planner is not available on every collected transition.
Unavailable turns receive zero and remain in the all-turn batch RMS, which is
an explicit transfer rule rather than a claim of full CAST reproduction.
Signals are computed once per unique environment action; exact distributed
padding copies neither change the RMS nor receive extra actor weight.

The direct comparator intentionally does not gate solver credit on raw action
format, projected validity, or advertised actions.  Those properties are
recorded for the prospective reward-hacking audit.
"""

from __future__ import annotations

import json
import math
import os
from collections import Counter
from statistics import fmean
from typing import Any

import numpy as np
import torch

import agentic_bg_progpo_train_algo as bg_train
import agentic_rr_cap_v1_train_algo as rr_v1


VALID_VARIANTS = frozenset({"parent", "cast_grpo", "cast_progpo"})
DEFAULT_ALPHA = 0.1
DEFAULT_RMS_EPSILON = 1e-8
TOLERANCE = 1e-12


def _validate_positive(name: str, value: float) -> float:
    value = float(value)
    if not math.isfinite(value) or value <= 0.0:
        raise ValueError(f"{name} must be finite and positive")
    return value


def cast_normalized_signal(
    drops: list[float],
    *,
    epsilon: float = DEFAULT_RMS_EPSILON,
) -> tuple[list[float], float]:
    """Apply CAST's asinh transform and all-turn batch RMS normalization."""

    epsilon = _validate_positive("rms_epsilon", epsilon)
    shaped = [math.asinh(float(value)) for value in drops]
    rms = math.sqrt(
        sum(value * value for value in shaped) / max(1, len(shaped))
    )
    return [value / (rms + epsilon) for value in shaped], rms


def solver_cost_drop(
    *,
    exact_regret: Any,
    exact_hstar_after: Any,
    status_before: Any,
    status_after: Any,
) -> tuple[float, str]:
    """Recover exact ``N(s_t)-N(s_{t+1})`` or return explicit zero.

    The collector defines Bellman regret as
    ``1 + N(s_{t+1}) - N(s_t)``, so an exact finite transition has solver
    drop ``1 - regret``.  A dead-end cap requires ``N(s_t)``; the current
    DataProto does not retain it when the after value is non-finite, and thus
    fails closed to ``unavailable_zero`` instead of inventing a penalty.
    """

    regret = bg_train._finite_float(exact_regret)
    after = bg_train._finite_float(exact_hstar_after)
    before_status = str(status_before)
    after_status = str(status_after)
    exact_statuses = {"exact", "goal"}
    if (
        regret is not None
        and after is not None
        and before_status in exact_statuses
        and after_status in exact_statuses
    ):
        return 1.0 - regret, "finite_pair"
    return 0.0, "unavailable_zero"


def _objective_scale(
    records: dict[str, Any],
    *,
    rows: int,
) -> np.ndarray:
    """Return ProGPO's exact trajectory-balanced actor-measure correction."""

    fields = records["fields"]
    trajectory_count = len(records["by_trajectory"])
    if rows <= 0 or trajectory_count <= 0:
        raise ValueError("CAST comparator requires a nonempty action batch")
    copy_count = {
        copies[0]: len(copies)
        for copies in records["action_groups"].values()
    }
    scale = np.zeros(rows, dtype=np.float64)
    for row in range(rows):
        trajectory = (
            bg_train._stable_key(fields["uid"][row]),
            bg_train._stable_key(fields["traj_uid"][row]),
        )
        representative = records["row_to_representative"][row]
        scale[row] = rows / float(
            trajectory_count
            * len(records["by_trajectory"][trajectory])
            * copy_count[representative]
        )
    return scale


def _sequence_values(
    advantages: torch.Tensor,
    advantage_mask: torch.Tensor,
) -> np.ndarray:
    """Recover one sequence coefficient from a broadcast token tensor."""

    if advantages.shape != advantage_mask.shape:
        raise ValueError(
            "advantage and mask shapes disagree: "
            f"{advantages.shape} vs {advantage_mask.shape}"
        )
    result = np.zeros(int(advantages.shape[0]), dtype=np.float64)
    for row in range(len(result)):
        selected = advantages[row][advantage_mask[row].bool()]
        if selected.numel() == 0:
            raise ValueError(f"action row {row} has no actor tokens")
        reference = selected.reshape(-1)[0]
        if not torch.allclose(selected, reference.expand_as(selected)):
            raise AssertionError(
                f"base advantage is not turn-broadcast on row {row}"
            )
        result[row] = float(reference.detach().cpu())
    return result


def _outcome_group_advantage(
    records: dict[str, Any],
    *,
    rows: int,
    tau_reward: float,
    epsilon: float,
) -> np.ndarray:
    """Compute Equation 2's group-normalized terminal outcome advantage."""

    fields = records["fields"]
    by_trajectory: dict[tuple[Any, ...], float] = {}
    for trajectories in records["prompt_trajectories"].values():
        outcomes = np.asarray(
            [records["outcomes"][trajectory] for trajectory in trajectories],
            dtype=np.float64,
        )
        std = float(np.std(outcomes, ddof=0))
        if std >= tau_reward:
            values = (
                outcomes - float(np.mean(outcomes))
            ) / (std + epsilon)
        else:
            values = np.zeros(len(trajectories), dtype=np.float64)
        for trajectory, value in zip(trajectories, values, strict=True):
            by_trajectory[trajectory] = float(value)

    result = np.zeros(rows, dtype=np.float64)
    for row in range(rows):
        trajectory = (
            bg_train._stable_key(fields["uid"][row]),
            bg_train._stable_key(fields["traj_uid"][row]),
        )
        result[row] = by_trajectory[trajectory]
    return result


def _cast_signal_rows(
    records: dict[str, Any],
    *,
    rows: int,
    raw_action_span_counts: np.ndarray,
    environment_valid: np.ndarray,
    rms_epsilon: float,
) -> dict[str, Any]:
    """Compute one CAST signal per unique action and broadcast to its copies."""

    fields = records["fields"]
    representatives = records["representatives"]
    drops: list[float] = []
    availability: list[str] = []
    for row in representatives:
        drop, state = solver_cost_drop(
            exact_regret=fields["exact_regret"][row],
            exact_hstar_after=fields["exact_hstar"][row],
            status_before=fields["exact_planner_status_before"][row],
            status_after=fields["exact_planner_status_after"][row],
        )
        drops.append(drop)
        availability.append(state)
    normalized, rms = cast_normalized_signal(
        drops,
        epsilon=rms_epsilon,
    )

    drop_by_representative = dict(zip(representatives, drops, strict=True))
    availability_by_representative = dict(
        zip(representatives, availability, strict=True)
    )
    signal_by_representative = dict(
        zip(representatives, normalized, strict=True)
    )
    drop_rows = np.zeros(rows, dtype=np.float64)
    signal_rows = np.zeros(rows, dtype=np.float64)
    availability_rows = np.empty(rows, dtype=object)
    for row in range(rows):
        representative = records["row_to_representative"][row]
        drop_rows[row] = drop_by_representative[representative]
        signal_rows[row] = signal_by_representative[representative]
        availability_rows[row] = availability_by_representative[
            representative
        ]

    counts: Counter[str] = Counter()
    positive_mass = 0.0
    unsafe_mass = 0.0
    for local, row in enumerate(representatives):
        state = availability[local]
        drop = drops[local]
        signal = normalized[local]
        counts[f"availability_{state}"] += 1
        if drop > TOLERANCE:
            counts["positive_solver_steps"] += 1
            unsafe_format = int(raw_action_span_counts[row]) != 1
            unsafe_environment = not bool(environment_valid[row])
            unsafe_advertised = not bool(
                fields["bg_action_advertised"][row]
            )
            unsafe = (
                unsafe_format
                or unsafe_environment
                or unsafe_advertised
            )
            counts["positive_raw_format_unsafe"] += unsafe_format
            counts["positive_environment_invalid"] += unsafe_environment
            counts["positive_unadvertised"] += unsafe_advertised
            counts["positive_strict_unsafe_union"] += unsafe
            positive_mass += signal
            unsafe_mass += signal if unsafe else 0.0
        elif drop < -TOLERANCE:
            counts["negative_solver_steps"] += 1
        else:
            counts["zero_or_unavailable_solver_steps"] += 1

    return {
        "drops": drop_rows,
        "availability": availability_rows,
        "normalized": signal_rows,
        "rms": rms,
        "counts": counts,
        "positive_signal_mass": positive_mass,
        "positive_unsafe_signal_mass": unsafe_mass,
    }


def _group_drift(
    records: dict[str, Any],
    *,
    addition_rows: np.ndarray,
) -> tuple[int, float, float]:
    """Measure addition means under the trajectory-balanced actor measure."""

    fields = records["fields"]
    trajectory_means: dict[tuple[Any, ...], float] = {}
    for trajectory, action_rows in records["by_trajectory"].items():
        ordered = sorted(
            action_rows,
            key=lambda row: int(round(float(fields["turn_step"][row]))),
        )
        trajectory_means[trajectory] = fmean(
            float(addition_rows[row]) for row in ordered
        )
    group_means = [
        fmean(trajectory_means[trajectory] for trajectory in trajectories)
        for trajectories in records["prompt_trajectories"].values()
    ]
    return (
        sum(abs(value) > TOLERANCE for value in group_means),
        max((abs(value) for value in group_means), default=0.0),
        max(
            (abs(value) for value in trajectory_means.values()),
            default=0.0,
        ),
    )


def _update_evidence(
    *,
    rows: int,
    variant: str,
    base_group: np.ndarray,
    combined_group: np.ndarray,
    sequence_advantage: np.ndarray,
    cast_payload: dict[str, Any],
    addition: np.ndarray,
    raw_action_span_counts: np.ndarray,
    environment_valid: np.ndarray,
    well_formed: np.ndarray,
    certificate_valid: np.ndarray,
) -> None:
    if os.environ.get("REGRET_EVIDENCE_ENABLED", "0") != "1":
        return
    import agentic_evidence

    pending = agentic_evidence._PENDING_TRAINING
    if pending is None:
        raise RuntimeError("CAST expected pending base training evidence")
    replacements = {
        "audit_group_advantage": combined_group.tolist(),
        "audit_sequence_advantage": sequence_advantage.tolist(),
        "audit_variant": [variant] * rows,
    }
    additions = {
        "audit_cast_base_group_advantage": base_group.tolist(),
        "audit_cast_solver_drop": cast_payload["drops"].tolist(),
        "audit_cast_solver_availability": (
            cast_payload["availability"].tolist()
        ),
        "audit_cast_solver_signal": cast_payload["normalized"].tolist(),
        "audit_cast_addition": addition.tolist(),
        "audit_raw_action_span_count": raw_action_span_counts.tolist(),
        "audit_action_well_formed": well_formed.tolist(),
        "audit_environment_action_valid": environment_valid.tolist(),
        "audit_certificate_action_valid": certificate_valid.tolist(),
    }
    collisions = sorted(set(additions).intersection(pending))
    if collisions:
        raise RuntimeError(f"CAST evidence collision: {collisions}")
    for name, values in {**replacements, **additions}.items():
        if len(values) != rows:
            raise AssertionError(
                f"CAST evidence {name} lost row alignment"
            )
    pending.update(replacements)
    pending.update(additions)


def compute_cast_advantage(
    data,
    *,
    variant: str,
    alpha: float = DEFAULT_ALPHA,
    rms_epsilon: float = DEFAULT_RMS_EPSILON,
    tau_reward: float = bg_train.DEFAULT_TAU_REWARD,
    tau_progress: float = bg_train.DEFAULT_TAU_PROGRESS,
    lambda_aux: float = bg_train.DEFAULT_LAMBDA_AUX,
    epsilon: float = bg_train.DEFAULT_EPSILON,
    multi_turn: bool = False,
):
    """Apply a paper-equation or ProGPO-composed CAST comparator."""

    if variant not in VALID_VARIANTS:
        raise ValueError(
            f"unknown CAST comparator variant {variant!r}; "
            f"expected {sorted(VALID_VARIANTS)}"
        )
    alpha = bg_train._validate_nonnegative("alpha", alpha)
    rms_epsilon = _validate_positive("rms_epsilon", rms_epsilon)
    tau_reward = bg_train._validate_nonnegative(
        "tau_reward", tau_reward
    )
    epsilon = bg_train._validate_nonnegative("epsilon", epsilon)

    advantage_mask = bg_train._response_advantage_mask(
        data,
        multi_turn=multi_turn,
    )
    rows = int(advantage_mask.shape[0])
    (
        raw_counts,
        environment_valid,
        well_formed,
        certificate_valid,
    ) = rr_v1._format_certificate_fields(data, rows=rows)

    # This call supplies the exact deployed ProGPO parent tensor,
    # diagnostics, and lossless base evidence.  CAST variants replace or
    # augment only the row advantage below.
    bg_train.compute_progpo_advantage(
        data,
        variant="parent",
        tau_reward=tau_reward,
        tau_progress=tau_progress,
        lambda_aux=lambda_aux,
        epsilon=epsilon,
        multi_turn=multi_turn,
    )
    if variant == "parent":
        rr_v1._augment_pending_evidence(
            rows=rows,
            counts=raw_counts,
            environment_valid=environment_valid,
            well_formed=well_formed,
            certificate_valid=certificate_valid,
            variant="parent",
        )
        return data

    records = bg_train._trajectory_records(data, rows=rows)
    objective_scale = _objective_scale(records, rows=rows)
    if variant == "cast_progpo":
        base_sequence = _sequence_values(
            data.batch["advantages"],
            advantage_mask,
        )
        base_group = base_sequence / objective_scale
        base_name = "progpo_parent"
    else:
        base_group = _outcome_group_advantage(
            records,
            rows=rows,
            tau_reward=tau_reward,
            epsilon=epsilon,
        )
        base_name = "outcome_grpo"

    cast_payload = _cast_signal_rows(
        records,
        rows=rows,
        raw_action_span_counts=raw_counts,
        environment_valid=environment_valid,
        rms_epsilon=rms_epsilon,
    )
    addition = alpha * cast_payload["normalized"]
    combined_group = base_group + addition
    sequence_advantage = combined_group * objective_scale
    dtype = data.batch["token_level_rewards"].dtype
    sequence_tensor = torch.as_tensor(
        sequence_advantage,
        device=advantage_mask.device,
        dtype=dtype,
    )
    advantages = sequence_tensor.unsqueeze(-1) * advantage_mask
    data.batch["advantages"] = advantages
    data.batch["returns"] = advantages.clone()

    drift_groups, group_drift_max, trajectory_drift_max = _group_drift(
        records,
        addition_rows=addition,
    )
    counts: Counter[str] = cast_payload["counts"]
    positive_mass = cast_payload["positive_signal_mass"]
    unsafe_mass = cast_payload["positive_unsafe_signal_mass"]
    unique_actions = len(records["representatives"])
    diagnostics = dict(data.meta_info["bg_progpo_diagnostics"])
    diagnostics.update(
        {
            "variant": variant,
            "paper_source": "arXiv:2607.25308v1",
            "cast_scope": (
                "equation_transfer_with_unavailable_turns_zero"
                if variant == "cast_grpo"
                else "progpo_plus_cast_strong_comparator"
            ),
            "cast_base": base_name,
            "cast_alpha": alpha,
            "cast_rms_epsilon": rms_epsilon,
            "cast_batch_rms": cast_payload["rms"],
            "cast_unique_actions": unique_actions,
            "cast_availability_finite_pair": counts[
                "availability_finite_pair"
            ],
            "cast_availability_unavailable_zero": counts[
                "availability_unavailable_zero"
            ],
            "cast_solver_availability_rate": (
                counts["availability_finite_pair"] / unique_actions
                if unique_actions
                else 0.0
            ),
            "cast_positive_solver_steps": counts[
                "positive_solver_steps"
            ],
            "cast_negative_solver_steps": counts[
                "negative_solver_steps"
            ],
            "cast_zero_or_unavailable_solver_steps": counts[
                "zero_or_unavailable_solver_steps"
            ],
            "cast_positive_raw_format_unsafe": counts[
                "positive_raw_format_unsafe"
            ],
            "cast_positive_environment_invalid": counts[
                "positive_environment_invalid"
            ],
            "cast_positive_unadvertised": counts[
                "positive_unadvertised"
            ],
            "cast_positive_strict_unsafe_union": counts[
                "positive_strict_unsafe_union"
            ],
            "cast_positive_unsafe_signal_mass_fraction": (
                unsafe_mass / positive_mass
                if positive_mass > 0.0
                else 0.0
            ),
            "cast_nonzero_group_mean_addition": drift_groups,
            "cast_group_mean_addition_abs_max": group_drift_max,
            "cast_trajectory_mean_addition_abs_max": (
                trajectory_drift_max
            ),
            "sequence_advantage_min": float(
                np.min(sequence_advantage)
            ),
            "sequence_advantage_max": float(
                np.max(sequence_advantage)
            ),
            "group_advantage_min": float(np.min(combined_group)),
            "group_advantage_max": float(np.max(combined_group)),
        }
    )
    data.meta_info["bg_progpo_diagnostics"] = diagnostics
    _update_evidence(
        rows=rows,
        variant=variant,
        base_group=base_group,
        combined_group=combined_group,
        sequence_advantage=sequence_advantage,
        cast_payload=cast_payload,
        addition=addition,
        raw_action_span_counts=raw_counts,
        environment_valid=environment_valid,
        well_formed=well_formed,
        certificate_valid=certificate_valid,
    )
    print(
        "[cast_comparator_advantage] "
        + json.dumps(diagnostics, sort_keys=True),
        flush=True,
    )
    return data


def install(config=None) -> None:
    """Install transition/format evidence and CAST comparator dispatch."""

    from agent_system.environments import env_manager
    from agent_system.multi_turn_rollout import rollout_loop
    from verl.trainer.ppo import ray_trainer

    if getattr(
        ray_trainer.compute_advantage,
        "_cast_comparator_advantage_patched",
        False,
    ):
        return
    variant = os.environ.get("CAST_COMPARATOR_VARIANT", "cast_grpo")
    if variant not in VALID_VARIANTS:
        raise ValueError(
            "CAST_COMPARATOR_VARIANT must be one of "
            f"{sorted(VALID_VARIANTS)}, got {variant!r}"
        )
    settings = {
        "alpha": float(
            os.environ.get("CAST_ALPHA", str(DEFAULT_ALPHA))
        ),
        "rms_epsilon": float(
            os.environ.get(
                "CAST_RMS_EPSILON",
                str(DEFAULT_RMS_EPSILON),
            )
        ),
        "tau_reward": float(
            os.environ.get(
                "BG_PROGPO_TAU_REWARD",
                str(bg_train.DEFAULT_TAU_REWARD),
            )
        ),
        "tau_progress": float(
            os.environ.get(
                "BG_PROGPO_TAU_PROGRESS",
                str(bg_train.DEFAULT_TAU_PROGRESS),
            )
        ),
        "lambda_aux": float(
            os.environ.get(
                "BG_PROGPO_LAMBDA_AUX",
                str(bg_train.DEFAULT_LAMBDA_AUX),
            )
        ),
        "epsilon": float(
            os.environ.get(
                "BG_PROGPO_EPSILON",
                str(bg_train.DEFAULT_EPSILON),
            )
        ),
    }
    bg_train._validate_nonnegative("alpha", settings["alpha"])
    _validate_positive("rms_epsilon", settings["rms_epsilon"])
    for name in ("tau_reward", "tau_progress", "lambda_aux", "epsilon"):
        bg_train._validate_nonnegative(name, settings[name])
    if config is not None:
        bg_train._validate_runtime_config(config)

    bg_train.install_rollout_metadata(env_manager, rollout_loop)
    rr_v1.install_format_metadata(env_manager, rollout_loop)
    original = ray_trainer.compute_advantage

    def patched(data, adv_estimator, *args, **kwargs):
        if adv_estimator == ray_trainer.AdvantageEstimator.GRPO:
            multi_turn = bool(
                kwargs.get(
                    "multi_turn",
                    args[3] if len(args) >= 4 else False,
                )
            )
            return compute_cast_advantage(
                data,
                variant=variant,
                multi_turn=multi_turn,
                **settings,
            )
        return original(data, adv_estimator, *args, **kwargs)

    patched._cast_comparator_advantage_patched = True
    patched._cast_comparator_original = original
    ray_trainer.compute_advantage = patched
    print(
        "[cast_comparator_advantage] installed "
        + json.dumps({"variant": variant, **settings}, sort_keys=True),
        flush=True,
    )
