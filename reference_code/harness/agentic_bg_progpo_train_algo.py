#!/usr/bin/env python3
"""Matched online adapter for ProGPO and Bellman-Gated ProGPO.

This module is intentionally separate from the frozen RegretShield/LexiFlux
training files.  It installs two process-local hooks:

1. capture the exact raw ALFWorld observation before and after every executed
   action, including the terminal post-action observation, plus whether the
   projected action was present in the advertised action list;
2. replace the GRPO advantage dispatch with the deployed ProGPO wrapper from
   arXiv:2607.22724, using either the paper's raw first-visit score
   (``variant=parent``) or the frozen Bellman-gated score (``variant=bg``).

Both variants share every code path and configured scalar.  Their only
controlled difference is the score selected inside all-fail prompt groups.
The defaults reproduce the paper's supplied-run settings:

    tau_reward = 1e-3
    tau_progress = 1e-4
    lambda_aux = 0.3
    epsilon = 1e-6
    lambda_eff = lambda_aux * q_fail

Population standard deviations are used.  One trajectory receives one vote
in every prompt group, and its scalar advantage is broadcast to all of its
executed action rows.  Exact duplicated rows introduced by distributed
padding are collapsed before group statistics and checked for consistency.

This adapter is experiment infrastructure, not evidence that BG-ProGPO
improves online performance.
"""

from __future__ import annotations

import json
import math
import os
from collections import Counter, defaultdict
from typing import Any

import numpy as np
import torch

from agentic_bg_progpo_algo import compute_bg_trajectory


VALID_VARIANTS = frozenset({"parent", "bg"})
DEFAULT_TAU_REWARD = 1e-3
DEFAULT_TAU_PROGRESS = 1e-4
DEFAULT_LAMBDA_AUX = 0.3
DEFAULT_EPSILON = 1e-6

_PENDING_TRANSITIONS: list[dict[str, Any]] | None = None


def _stable_key(value: Any) -> tuple[str, str]:
    return type(value).__name__, repr(value)


def _python_scalar(value: Any, *, name: str) -> Any:
    if isinstance(value, torch.Tensor):
        if value.numel() != 1:
            raise ValueError(
                f"{name} must contain row scalars, got tensor "
                f"shape={tuple(value.shape)}"
            )
        return value.detach().cpu().reshape(-1)[0].item()
    if isinstance(value, np.ndarray):
        if value.size != 1:
            raise ValueError(
                f"{name} must contain row scalars, got array "
                f"shape={value.shape}"
            )
        value = value.reshape(-1)[0]
    if isinstance(value, np.generic):
        return value.item()
    return value


def _row_values(data, name: str, rows: int) -> list[Any]:
    if name not in data.non_tensor_batch:
        raise KeyError(
            f"BG-ProGPO requires non_tensor_batch[{name!r}]; "
            f"available={sorted(data.non_tensor_batch)}"
        )
    values = data.non_tensor_batch[name]
    if isinstance(values, torch.Tensor):
        values = values.detach().cpu().numpy()
    array = np.asarray(values, dtype=object)
    if array.ndim == 0 or array.shape[0] != rows:
        raise ValueError(
            f"{name} has shape={array.shape}, expected first dimension "
            f"{rows}"
        )
    return [
        _python_scalar(array[row], name=name)
        for row in range(rows)
    ]


def _finite_float(value: Any) -> float | None:
    try:
        value = float(value)
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def _same_scalar(left: Any, right: Any) -> bool:
    left_float = _finite_float(left)
    right_float = _finite_float(right)
    if left_float is not None and right_float is not None:
        return abs(left_float - right_float) <= 1e-8
    try:
        if math.isnan(float(left)) and math.isnan(float(right)):
            return True
    except (TypeError, ValueError):
        pass
    return type(left) is type(right) and left == right


def _validate_nonnegative(name: str, value: float) -> float:
    value = float(value)
    if not math.isfinite(value) or value < 0.0:
        raise ValueError(f"{name} must be finite and nonnegative")
    return value


def _copy_action_pools(action_pools: Any, batch_size: int) -> list[list[str]]:
    if len(action_pools) != batch_size:
        raise RuntimeError(
            "ALFWorld advertised-action batch mismatch: "
            f"actions={len(action_pools)} texts={batch_size}"
        )
    return [
        [str(action) for action in pool]
        for pool in action_pools
    ]


def _transition_metadata(
    *,
    current_observations: list[Any],
    next_observations: list[Any],
    projected_actions: list[Any],
    projected_valids: list[Any],
    advertised_action_pools: list[list[str]],
) -> list[dict[str, Any]]:
    """Build row-aligned transition metadata without normalizing strings."""

    lengths = {
        len(current_observations),
        len(next_observations),
        len(projected_actions),
        len(projected_valids),
        len(advertised_action_pools),
    }
    if len(lengths) != 1:
        raise RuntimeError(
            f"ALFWorld transition metadata lengths disagree: {lengths}"
        )

    records = []
    for before, after, action, valid, advertised in zip(
        current_observations,
        next_observations,
        projected_actions,
        projected_valids,
        advertised_action_pools,
        strict=True,
    ):
        if not isinstance(before, str) or not isinstance(after, str):
            raise TypeError(
                "ProGPO requires exact raw string observations from "
                f"ALFWorld, got before={type(before).__name__} "
                f"after={type(after).__name__}"
            )
        action = str(action)
        visible_actions = {
            candidate for candidate in advertised if candidate != "help"
        }
        records.append(
            {
                "bg_observation_before_raw": before,
                "bg_observation_after_raw": after,
                "bg_projected_action": action,
                "bg_projection_valid": bool(valid),
                "bg_action_advertised": action in visible_actions,
            }
        )
    return records


def install_rollout_metadata(env_manager_module, rollout_loop_module) -> None:
    """Patch only the local Ray actor's ALFWorld collection path.

    The environment wrapper owns the raw transition strings but the upstream
    collector drops the post-action string.  A one-shot pending payload bridges
    that exact call boundary.  The collector hook fails on stale, missing, or
    misaligned payloads instead of silently training on shifted observations.
    """

    manager_cls = env_manager_module.AlfWorldEnvironmentManager
    original_step = manager_cls.step
    original_to_list = rollout_loop_module.to_list_of_dict
    if getattr(original_step, "_bg_progpo_metadata_patched", False):
        return

    def step_with_metadata(self, text_actions):
        global _PENDING_TRANSITIONS
        if _PENDING_TRANSITIONS is not None:
            raise RuntimeError(
                "stale BG-ProGPO transition metadata was not consumed"
            )
        batch_size = len(text_actions)
        current = list(self.pre_text_obs)
        if len(current) != batch_size:
            raise RuntimeError(
                "ALFWorld current-observation batch mismatch: "
                f"observations={len(current)} actions={batch_size}"
            )
        pools = _copy_action_pools(
            self.envs.get_admissible_commands,
            batch_size,
        )

        # alfworld_projection mutates its input list.  Use independent copies
        # so this audit call cannot alter the action list consumed by the real
        # environment-manager step.
        projected, valids = self.projection_f(
            list(text_actions),
            [list(pool) for pool in pools],
        )
        result = original_step(self, text_actions)
        next_observations, rewards, dones, infos = result
        next_raw = list(next_observations.get("anchor", []))
        records = _transition_metadata(
            current_observations=current,
            next_observations=next_raw,
            projected_actions=list(projected),
            projected_valids=list(valids),
            advertised_action_pools=pools,
        )
        for info, record in zip(infos, records, strict=True):
            info.update(record)
        _PENDING_TRANSITIONS = records
        return result

    def to_list_with_metadata(batch):
        global _PENDING_TRANSITIONS
        records = _PENDING_TRANSITIONS
        if records is None:
            raise RuntimeError(
                "collector converted a rollout batch without matching "
                "BG-ProGPO transition metadata"
            )
        rows = original_to_list(batch)
        if len(rows) != len(records):
            raise RuntimeError(
                "BG-ProGPO rollout metadata/DataProto mismatch: "
                f"metadata={len(records)} rows={len(rows)}"
            )
        for row, record in zip(rows, records, strict=True):
            collisions = sorted(set(row).intersection(record))
            if collisions:
                raise RuntimeError(
                    f"BG-ProGPO metadata collision: {collisions}"
                )
            row.update(record)
        _PENDING_TRANSITIONS = None
        return rows

    step_with_metadata._bg_progpo_metadata_patched = True
    step_with_metadata._bg_progpo_original = original_step
    to_list_with_metadata._bg_progpo_metadata_patched = True
    to_list_with_metadata._bg_progpo_original = original_to_list
    manager_cls.step = step_with_metadata
    rollout_loop_module.to_list_of_dict = to_list_with_metadata


def _response_advantage_mask(data, *, multi_turn: bool):
    if "response_mask" not in data.batch:
        from verl.trainer.ppo.ray_trainer import compute_response_mask

        data.batch["response_mask"] = compute_response_mask(data)
    response_mask = data.batch["response_mask"]
    if response_mask.ndim != 2:
        raise ValueError(
            f"response_mask must be 2-D, got {response_mask.shape}"
        )
    if not multi_turn:
        return response_mask
    if "loss_mask" not in data.batch:
        raise KeyError("multi_turn=True requires batch['loss_mask']")
    response_length = response_mask.size(1)
    loss_mask = data.batch["loss_mask"][:, -response_length:]
    if loss_mask.shape != response_mask.shape:
        raise ValueError(
            "loss_mask response slice does not align with response_mask: "
            f"{loss_mask.shape} vs {response_mask.shape}"
        )
    return loss_mask


def _trajectory_records(data, *, rows: int) -> dict[str, Any]:
    field_names = (
        "uid",
        "traj_uid",
        "turn_step",
        "episode_rewards",
        "bg_observation_before_raw",
        "bg_observation_after_raw",
        "bg_projected_action",
        "bg_projection_valid",
        "bg_action_advertised",
        "is_action_valid",
        "exact_regret",
        "exact_hstar",
        "exact_planner_status_before",
        "exact_planner_status_after",
    )
    fields = {
        name: _row_values(data, name, rows)
        for name in field_names
    }

    action_groups: dict[tuple[Any, ...], list[int]] = defaultdict(list)
    for row in range(rows):
        try:
            turn = int(round(float(fields["turn_step"][row])))
        except (TypeError, ValueError) as error:
            raise ValueError(
                f"turn_step[{row}] is not integer-like"
            ) from error
        key = (
            _stable_key(fields["uid"][row]),
            _stable_key(fields["traj_uid"][row]),
            turn,
        )
        action_groups[key].append(row)

    representatives = []
    row_to_representative = {}
    for key, copies in action_groups.items():
        representative = copies[0]
        representatives.append(representative)
        for row in copies:
            row_to_representative[row] = representative
        for row in copies[1:]:
            inconsistent = [
                name
                for name in field_names
                if not _same_scalar(
                    fields[name][representative],
                    fields[name][row],
                )
            ]
            if inconsistent:
                raise AssertionError(
                    "distributed copies disagree for action "
                    f"{key}: {inconsistent}"
                )
    representatives.sort()

    by_trajectory: dict[tuple[Any, ...], list[int]] = defaultdict(list)
    trajectory_prompt: dict[tuple[Any, ...], tuple[str, str]] = {}
    for row in representatives:
        prompt = _stable_key(fields["uid"][row])
        trajectory = (
            prompt,
            _stable_key(fields["traj_uid"][row]),
        )
        by_trajectory[trajectory].append(row)
        trajectory_prompt[trajectory] = prompt

    prompt_trajectories: dict[
        tuple[str, str], list[tuple[Any, ...]]
    ] = defaultdict(list)
    outcomes = {}
    parent_scores = {}
    bg_scores = {}
    parent_novel_steps = 0
    bg_strict_steps = 0
    exact_steps = 0
    projection_valid_steps = 0
    advertised_steps = 0
    safe_steps = 0

    for trajectory, trajectory_rows in by_trajectory.items():
        ordered = sorted(
            trajectory_rows,
            key=lambda row: int(
                round(float(fields["turn_step"][row]))
            ),
        )
        turns = [
            int(round(float(fields["turn_step"][row])))
            for row in ordered
        ]
        if turns != list(range(len(turns))):
            raise AssertionError(
                f"trajectory turns are incomplete/non-contiguous: "
                f"{trajectory} turns={turns}"
            )
        rewards = [
            float(fields["episode_rewards"][row])
            for row in ordered
        ]
        if not all(
            abs(value - rewards[0]) <= 1e-8 for value in rewards
        ):
            raise AssertionError(
                f"terminal outcome changes within trajectory {trajectory}"
            )
        outcome = float(rewards[0] > 0.0)
        outcomes[trajectory] = outcome
        prompt_trajectories[trajectory_prompt[trajectory]].append(
            trajectory
        )

        before_observations = [
            fields["bg_observation_before_raw"][row] for row in ordered
        ]
        after_observations = [
            fields["bg_observation_after_raw"][row] for row in ordered
        ]
        if not all(
            isinstance(value, str)
            for value in before_observations + after_observations
        ):
            raise TypeError(
                f"trajectory {trajectory} has non-string raw observation"
            )
        for position in range(1, len(ordered)):
            if (
                before_observations[position]
                != after_observations[position - 1]
            ):
                raise AssertionError(
                    "broken raw-observation chain in trajectory "
                    f"{trajectory} between turns {position - 1} and "
                    f"{position}"
                )

        h_after = [
            _finite_float(fields["exact_hstar"][row])
            for row in ordered
        ]
        regret = [
            _finite_float(fields["exact_regret"][row])
            for row in ordered
        ]
        h_before = [
            (
                1.0 + after - cost
                if after is not None and cost is not None
                else None
            )
            for after, cost in zip(h_after, regret, strict=True)
        ]
        status_before = [
            fields["exact_planner_status_before"][row]
            for row in ordered
        ]
        status_after = [
            fields["exact_planner_status_after"][row]
            for row in ordered
        ]
        projection_valid = [
            bool(fields["bg_projection_valid"][row])
            for row in ordered
        ]
        collector_valid = [
            bool(fields["is_action_valid"][row])
            for row in ordered
        ]
        if projection_valid != collector_valid:
            raise AssertionError(
                "independent projection validity disagrees with collector "
                f"for trajectory {trajectory}"
            )
        advertised = [
            bool(fields["bg_action_advertised"][row])
            for row in ordered
        ]

        result = compute_bg_trajectory(
            observations=[
                before_observations[0],
                *after_observations,
            ],
            exact_hstar_before=h_before,
            exact_hstar_after=h_after,
            exact_status_before=status_before,
            exact_status_after=status_after,
            action_valid=collector_valid,
            action_advertised=advertised,
        )
        parent_scores[trajectory] = result.parent_progpo_score
        bg_scores[trajectory] = result.bg_progpo_score
        parent_novel_steps += sum(result.parent_novelty_mask)
        bg_strict_steps += sum(result.strict_progress_mask)
        for before, after, before_status, after_status, valid, shown in zip(
            h_before,
            h_after,
            status_before,
            status_after,
            collector_valid,
            advertised,
            strict=True,
        ):
            exact_steps += int(
                before is not None
                and after is not None
                and str(before_status) in {"exact", "goal"}
                and str(after_status) in {"exact", "goal"}
            )
            projection_valid_steps += int(valid)
            advertised_steps += int(shown)
            safe_steps += int(valid and shown)

    for trajectories in prompt_trajectories.values():
        trajectories.sort(key=repr)

    return {
        "fields": fields,
        "action_groups": action_groups,
        "representatives": representatives,
        "row_to_representative": row_to_representative,
        "by_trajectory": by_trajectory,
        "trajectory_prompt": trajectory_prompt,
        "prompt_trajectories": prompt_trajectories,
        "outcomes": outcomes,
        "parent_scores": parent_scores,
        "bg_scores": bg_scores,
        "parent_novel_steps": parent_novel_steps,
        "bg_strict_steps": bg_strict_steps,
        "exact_steps": exact_steps,
        "projection_valid_steps": projection_valid_steps,
        "advertised_steps": advertised_steps,
        "safe_steps": safe_steps,
    }


def compute_progpo_advantage(
    data,
    *,
    variant: str,
    tau_reward: float = DEFAULT_TAU_REWARD,
    tau_progress: float = DEFAULT_TAU_PROGRESS,
    lambda_aux: float = DEFAULT_LAMBDA_AUX,
    epsilon: float = DEFAULT_EPSILON,
    multi_turn: bool = False,
):
    """Compute the deployed parent/BG wrapper on one policy update."""

    if variant not in VALID_VARIANTS:
        raise ValueError(
            f"unknown BG-ProGPO variant {variant!r}; "
            f"expected {sorted(VALID_VARIANTS)}"
        )
    tau_reward = _validate_nonnegative("tau_reward", tau_reward)
    tau_progress = _validate_nonnegative(
        "tau_progress", tau_progress
    )
    lambda_aux = _validate_nonnegative("lambda_aux", lambda_aux)
    epsilon = _validate_nonnegative("epsilon", epsilon)

    advantage_mask = _response_advantage_mask(
        data,
        multi_turn=multi_turn,
    )
    rows = int(advantage_mask.shape[0])
    records = _trajectory_records(data, rows=rows)
    prompts = records["prompt_trajectories"]
    outcomes = records["outcomes"]
    selected_scores = (
        records["parent_scores"]
        if variant == "parent"
        else records["bg_scores"]
    )

    group_kind = {}
    fail_flags = {}
    for prompt, trajectories in prompts.items():
        group_outcomes = np.asarray(
            [outcomes[trajectory] for trajectory in trajectories],
            dtype=np.float64,
        )
        fail_flags[prompt] = bool(
            np.max(np.abs(group_outcomes), initial=0.0) < tau_reward
        )
        if np.all(group_outcomes == 0.0):
            group_kind[prompt] = "all_fail"
        elif np.all(group_outcomes == 1.0):
            group_kind[prompt] = "all_success"
        else:
            group_kind[prompt] = "mixed"

    group_count = len(prompts)
    fail_count = sum(fail_flags.values())
    q_fail = fail_count / max(group_count, 1)
    lambda_eff = lambda_aux * q_fail

    trajectory_advantage = {}
    trigger_count = 0
    progress_degenerate_count = 0
    reward_degenerate_nonfail_count = 0
    progress_stds = []
    for prompt, trajectories in prompts.items():
        group_outcomes = np.asarray(
            [outcomes[trajectory] for trajectory in trajectories],
            dtype=np.float64,
        )
        reward_mean = float(np.mean(group_outcomes))
        reward_std = float(np.std(group_outcomes, ddof=0))
        if not fail_flags[prompt]:
            if reward_std >= tau_reward:
                values = (
                    group_outcomes - reward_mean
                ) / (reward_std + epsilon)
            else:
                values = np.zeros(len(trajectories), dtype=np.float64)
                reward_degenerate_nonfail_count += 1
        else:
            scores = np.asarray(
                [
                    selected_scores[trajectory]
                    for trajectory in trajectories
                ],
                dtype=np.float64,
            )
            progress_mean = float(np.mean(scores))
            progress_std = float(np.std(scores, ddof=0))
            progress_stds.append(progress_std)
            if progress_std >= tau_progress:
                values = lambda_eff * (
                    scores - progress_mean
                ) / (progress_std + epsilon)
                trigger_count += 1
            else:
                values = np.zeros(len(trajectories), dtype=np.float64)
                progress_degenerate_count += 1
        for trajectory, value in zip(
            trajectories, values, strict=True
        ):
            trajectory_advantage[trajectory] = float(value)

    group_advantage = np.zeros(rows, dtype=np.float64)
    objective_scale = np.zeros(rows, dtype=np.float64)
    fields = records["fields"]
    trajectory_count = len(records["by_trajectory"])
    action_copy_count = {
        copies[0]: len(copies)
        for copies in records["action_groups"].values()
    }
    for row in range(rows):
        trajectory = (
            _stable_key(fields["uid"][row]),
            _stable_key(fields["traj_uid"][row]),
        )
        group_advantage[row] = trajectory_advantage[trajectory]
        representative = records["row_to_representative"][row]
        trajectory_length = len(records["by_trajectory"][trajectory])
        multiplicity = action_copy_count[representative]
        # With actor.loss_agg_mode=seq-mean-token-sum, veRL averages action
        # rows.  This factor makes that mean exactly
        #
        #   (1 / N_trajectory) sum_i A_i/T_i sum_t log pi(a_it|h_it)
        #
        # even when adjust_batch has copied a subset of action rows.
        objective_scale[row] = (
            rows
            / float(
                trajectory_count * trajectory_length * multiplicity
            )
        )
    sequence_advantage = group_advantage * objective_scale

    dtype = data.batch["token_level_rewards"].dtype
    device = advantage_mask.device
    sequence_tensor = torch.as_tensor(
        sequence_advantage,
        device=device,
        dtype=dtype,
    )
    advantages = sequence_tensor.unsqueeze(-1) * advantage_mask
    data.batch["advantages"] = advantages
    data.batch["returns"] = advantages.clone()

    action_count = len(records["representatives"])
    group_counts = Counter(group_kind.values())
    diagnostics = {
        "variant": variant,
        "paper_parent": "arXiv:2607.22724v1",
        "actor_objective": "trajectory-mean-action-logprob-sum",
        "rows": rows,
        "unique_actions": action_count,
        "distributed_copy_rows": rows - action_count,
        "trajectories": len(records["by_trajectory"]),
        "groups": group_count,
        "mixed_groups": group_counts["mixed"],
        "all_fail_groups": group_counts["all_fail"],
        "all_success_groups": group_counts["all_success"],
        "q_fail": q_fail,
        "lambda_aux": lambda_aux,
        "lambda_eff": lambda_eff,
        "tau_reward": tau_reward,
        "tau_progress": tau_progress,
        "epsilon": epsilon,
        "trigger_groups": trigger_count,
        "progress_degenerate_groups": progress_degenerate_count,
        "reward_degenerate_nonfail_groups": (
            reward_degenerate_nonfail_count
        ),
        "trigger_rate_all_fail": (
            trigger_count / fail_count if fail_count else 0.0
        ),
        "progress_std_min": (
            min(progress_stds) if progress_stds else None
        ),
        "progress_std_max": (
            max(progress_stds) if progress_stds else None
        ),
        "parent_novel_action_rate": (
            records["parent_novel_steps"] / action_count
            if action_count
            else 0.0
        ),
        "bg_strict_action_rate": (
            records["bg_strict_steps"] / action_count
            if action_count
            else 0.0
        ),
        "planner_exact_action_rate": (
            records["exact_steps"] / action_count
            if action_count
            else 0.0
        ),
        "projection_valid_action_rate": (
            records["projection_valid_steps"] / action_count
            if action_count
            else 0.0
        ),
        "advertised_action_rate": (
            records["advertised_steps"] / action_count
            if action_count
            else 0.0
        ),
        "valid_advertised_action_rate": (
            records["safe_steps"] / action_count
            if action_count
            else 0.0
        ),
        "sequence_advantage_min": (
            float(np.min(sequence_advantage)) if rows else None
        ),
        "sequence_advantage_max": (
            float(np.max(sequence_advantage)) if rows else None
        ),
        "group_advantage_min": (
            float(np.min(group_advantage)) if rows else None
        ),
        "group_advantage_max": (
            float(np.max(group_advantage)) if rows else None
        ),
        "objective_scale_min": (
            float(np.min(objective_scale)) if rows else None
        ),
        "objective_scale_max": (
            float(np.max(objective_scale)) if rows else None
        ),
    }
    if "exact_planner_seconds" in data.non_tensor_batch:
        planner_seconds = np.asarray(
            [
                (
                    value
                    if value is not None
                    else np.nan
                )
                for value in (
                    _finite_float(item)
                    for item in _row_values(
                        data, "exact_planner_seconds", rows
                    )
                )
            ],
            dtype=np.float64,
        )
        finite_seconds = planner_seconds[np.isfinite(planner_seconds)]
        diagnostics.update(
            {
                "planner_seconds_mean": (
                    float(np.mean(finite_seconds))
                    if len(finite_seconds)
                    else None
                ),
                "planner_seconds_p95": (
                    float(np.quantile(finite_seconds, 0.95))
                    if len(finite_seconds)
                    else None
                ),
                "planner_seconds_max": (
                    float(np.max(finite_seconds))
                    if len(finite_seconds)
                    else None
                ),
            }
        )
    if "exact_planner_cache_hit" in data.non_tensor_batch:
        cache_hits = np.asarray(
            [
                bool(value)
                for value in _row_values(
                    data, "exact_planner_cache_hit", rows
                )
            ],
            dtype=bool,
        )
        diagnostics["planner_cache_hit_rate"] = float(
            np.mean(cache_hits)
        )
    print(
        "[bg_progpo_advantage] "
        + json.dumps(diagnostics, sort_keys=True),
        flush=True,
    )
    data.meta_info["bg_progpo_diagnostics"] = diagnostics

    if os.environ.get("REGRET_EVIDENCE_ENABLED", "0") == "1":
        from agentic_evidence import capture_training_evidence

        representative_for_row = records["row_to_representative"]
        parent_score_rows = np.zeros(rows, dtype=np.float64)
        bg_score_rows = np.zeros(rows, dtype=np.float64)
        outcome_rows = np.zeros(rows, dtype=np.float64)
        for row in range(rows):
            trajectory = (
                _stable_key(fields["uid"][row]),
                _stable_key(fields["traj_uid"][row]),
            )
            parent_score_rows[row] = records["parent_scores"][trajectory]
            bg_score_rows[row] = records["bg_scores"][trajectory]
            outcome_rows[row] = records["outcomes"][trajectory]
        h_after_rows = np.asarray(
            [
                (
                    _finite_float(value)
                    if _finite_float(value) is not None
                    else np.nan
                )
                for value in fields["exact_hstar"]
            ],
            dtype=np.float64,
        )
        regret_rows = np.asarray(
            [
                (
                    _finite_float(value)
                    if _finite_float(value) is not None
                    else np.nan
                )
                for value in fields["exact_regret"]
            ],
            dtype=np.float64,
        )
        h_before_rows = 1.0 + h_after_rows - regret_rows
        evidence_fields = {
                "prompt_uid": fields["uid"],
                "trajectory_uid": fields["traj_uid"],
                "turn": fields["turn_step"],
                "episode_reward": fields["episode_rewards"],
                "outcome": outcome_rows,
                "action_valid": fields["is_action_valid"],
                "action_advertised": fields["bg_action_advertised"],
                "projected_action": fields["bg_projected_action"],
                "observation_before_raw": fields[
                    "bg_observation_before_raw"
                ],
                "observation_after_raw": fields[
                    "bg_observation_after_raw"
                ],
                "exact_regret": regret_rows,
                "exact_hstar_before": h_before_rows,
                "exact_hstar_after": h_after_rows,
                "exact_planner_status_before": fields[
                    "exact_planner_status_before"
                ],
                "exact_planner_status_after": fields[
                    "exact_planner_status_after"
                ],
                "parent_progpo_score": parent_score_rows,
                "bg_progpo_score": bg_score_rows,
                "group_advantage": group_advantage,
                "objective_scale": objective_scale,
                "sequence_advantage": sequence_advantage,
                "response_tokens": (
                    advantage_mask.detach()
                    .float()
                    .sum(dim=-1)
                    .cpu()
                    .numpy()
                ),
                "variant": np.asarray(
                    [variant] * rows, dtype=object
                ),
                "q_fail": np.full(rows, q_fail, dtype=np.float64),
                "lambda_eff": np.full(
                    rows, lambda_eff, dtype=np.float64
                ),
                "action_copy_representative": np.asarray(
                    [representative_for_row[row] for row in range(rows)],
                    dtype=np.int64,
                ),
        }
        optional_evidence = {
            "episode_length": "episode_lengths",
            "gamefile": "gamefile",
            "planner_seconds": "exact_planner_seconds",
            "planner_cache_hit": "exact_planner_cache_hit",
            "state_hash_before": "state_hash_before",
            "state_hash_after": "state_hash_after",
            "core_state_hash_before": "core_state_hash_before",
            "core_state_hash_after": "core_state_hash_after",
        }
        for evidence_name, source_name in optional_evidence.items():
            if source_name in data.non_tensor_batch:
                evidence_fields[evidence_name] = _row_values(
                    data, source_name, rows
                )
        capture_training_evidence(
            evidence_fields,
            rows=rows,
        )
    return data


def _config_value(config, *keys):
    value = config
    for key in keys:
        if hasattr(value, "get"):
            value = value.get(key)
        else:
            value = getattr(value, key, None)
        if value is None:
            return None
    return value


def _validate_runtime_config(config) -> None:
    env_name = str(_config_value(config, "env", "env_name"))
    if "alfworld" not in env_name.lower():
        raise ValueError(
            "the frozen BG gate is currently scoped to ALFWorld; "
            f"got env_name={env_name!r}"
        )
    exact_regret = bool(
        _config_value(
            config,
            "env",
            "alfworld",
            "exact_regret",
        )
    )
    if not exact_regret:
        raise ValueError(
            "matched parent/BG runs must both enable "
            "env.alfworld.exact_regret=True"
        )
    filter_groups = bool(
        _config_value(
            config,
            "algorithm",
            "filter_groups",
            "enable",
        )
    )
    if filter_groups:
        raise ValueError(
            "ProGPO all-fail groups are incompatible with DAPO-style "
            "zero-variance group filtering; set "
            "algorithm.filter_groups.enable=False"
        )
    actor_loss_mode = str(
        _config_value(
            config,
            "actor_rollout_ref",
            "actor",
            "loss_agg_mode",
        )
    )
    if actor_loss_mode != "seq-mean-token-sum":
        raise ValueError(
            "paper objective fidelity requires "
            "actor.loss_agg_mode='seq-mean-token-sum'; got "
            f"{actor_loss_mode!r}"
        )
    dynamic_actor_batch = bool(
        _config_value(
            config,
            "actor_rollout_ref",
            "actor",
            "use_dynamic_bsz",
        )
    )
    if dynamic_actor_batch:
        raise ValueError(
            "paper objective and duplicate-row correction require "
            "actor.use_dynamic_bsz=False"
        )


def install(config=None) -> None:
    """Install matched rollout and GRPO hooks inside the Ray TaskRunner."""

    from agent_system.environments import env_manager
    from agent_system.multi_turn_rollout import rollout_loop
    from verl.trainer.ppo import ray_trainer

    if getattr(
        ray_trainer.compute_advantage,
        "_bg_progpo_advantage_patched",
        False,
    ):
        return

    variant = os.environ.get("BG_PROGPO_VARIANT", "parent")
    if variant not in VALID_VARIANTS:
        raise ValueError(
            f"BG_PROGPO_VARIANT must be one of "
            f"{sorted(VALID_VARIANTS)}, got {variant!r}"
        )
    tau_reward = float(
        os.environ.get(
            "BG_PROGPO_TAU_REWARD",
            str(DEFAULT_TAU_REWARD),
        )
    )
    tau_progress = float(
        os.environ.get(
            "BG_PROGPO_TAU_PROGRESS",
            str(DEFAULT_TAU_PROGRESS),
        )
    )
    lambda_aux = float(
        os.environ.get(
            "BG_PROGPO_LAMBDA_AUX",
            str(DEFAULT_LAMBDA_AUX),
        )
    )
    epsilon = float(
        os.environ.get(
            "BG_PROGPO_EPSILON",
            str(DEFAULT_EPSILON),
        )
    )
    for name, value in (
        ("tau_reward", tau_reward),
        ("tau_progress", tau_progress),
        ("lambda_aux", lambda_aux),
        ("epsilon", epsilon),
    ):
        _validate_nonnegative(name, value)

    if config is not None:
        _validate_runtime_config(config)

    install_rollout_metadata(env_manager, rollout_loop)
    original = ray_trainer.compute_advantage

    def patched(data, adv_estimator, *args, **kwargs):
        if adv_estimator == ray_trainer.AdvantageEstimator.GRPO:
            multi_turn = bool(
                kwargs.get(
                    "multi_turn",
                    args[3] if len(args) >= 4 else False,
                )
            )
            return compute_progpo_advantage(
                data,
                variant=variant,
                tau_reward=tau_reward,
                tau_progress=tau_progress,
                lambda_aux=lambda_aux,
                epsilon=epsilon,
                multi_turn=multi_turn,
            )
        return original(data, adv_estimator, *args, **kwargs)

    patched._bg_progpo_advantage_patched = True
    patched._bg_progpo_original = original
    ray_trainer.compute_advantage = patched
    print(
        "[bg_progpo_advantage] installed "
        + json.dumps(
            {
                "variant": variant,
                "tau_reward": tau_reward,
                "tau_progress": tau_progress,
                "lambda_aux": lambda_aux,
                "epsilon": epsilon,
            },
            sort_keys=True,
        ),
        flush=True,
    )
