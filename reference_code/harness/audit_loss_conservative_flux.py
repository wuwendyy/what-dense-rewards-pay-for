#!/usr/bin/env python3
"""Offline audit for loss-measure-conservative potential credit.

The candidate process coefficient for exact action ``a`` is

    w_a = sum_{r in copies(a)} n_r / N_micro(r)
    p_a = L_prompt * (h*(s_a) - h*(s'_a))
          / (H_prompt * w_a),

where ``n_r`` is the number of policy-loss tokens in copied loss row ``r`` and
``N_micro(r)`` is the token denominator of the actor microbatch containing
that row. ``H_prompt`` is a linear potential bound and ``L_prompt`` is the
minimum action loss-measure weight for the prompt. This is the largest
parameter-free linear scaling that keeps ``|p_a| <= 1``. Under veRL's
per-microbatch token-mean loss, the fixed-surrogate scalar coefficient of
every fully observed state cycle is then zero:

    sum_a w_a p_a
        = L_prompt / H_prompt * sum_a Delta h_a = 0.

This is an offline re-estimation on fixed rollouts.  It does not claim a
counterfactual trained-policy result, cancellation of parameter-gradient
vectors, or invariance across sequential optimizer steps.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
from collections import Counter, defaultdict

import numpy as np

from agentic_regret_algo import (
    _global_optimizer_minibatch_token_mean_measure,
    _microbatch_token_mean_measure,
    _normalized_loss_layout,
    _rotate_within_strata,
)


FIELDS = (
    "step",
    "audit_prompt_uid",
    "audit_trajectory_uid",
    "audit_turn",
    "audit_outcome",
    "audit_outcome_advantage",
    "audit_exact_regret",
    "audit_exact_hstar_before",
    "audit_response_tokens",
    "audit_beta",
    "audit_process_advantage",
    "audit_state_hash_before",
    "audit_state_hash_after",
    "audit_core_state_hash_before",
    "audit_core_state_hash_after",
    "audit_variant",
)


def compact_row(row):
    missing = [field for field in FIELDS if field not in row]
    if missing:
        raise ValueError(f"missing fields {missing}")
    return tuple(row[field] for field in FIELDS)


def load(run_dir, max_step=None):
    records = []
    selected_paths = []
    for path in sorted(
        glob.glob(os.path.join(run_dir, "rollouts", "*.jsonl"))
    ):
        step = int(os.path.splitext(os.path.basename(path))[0])
        if max_step is not None and step > max_step:
            continue
        selected_paths.append(path)
        with open(path, encoding="utf-8") as source:
            for line in source:
                if line.strip():
                    records.append(compact_row(json.loads(line)))
    return selected_paths, records


def pearson(left, right):
    if len(left) < 2:
        return None
    if float(np.std(left)) <= 1e-12 or float(np.std(right)) <= 1e-12:
        return None
    return float(np.corrcoef(left, right)[0, 1])


def process_summary(process, loss_measure, beta):
    effective = beta * process
    denom = float(np.sum(loss_measure))
    return {
        "nonzero_rate": float(np.mean(np.abs(process) > 1e-12)),
        "positive_rate": float(np.mean(process > 1e-12)),
        "negative_rate": float(np.mean(process < -1e-12)),
        "abs_mean": float(np.mean(np.abs(process))),
        "abs_max": float(np.max(np.abs(process))),
        "effective_loss_measure_weighted_abs_mean": (
            float(np.sum(np.abs(effective) * loss_measure) / denom)
            if denom > 0
            else None
        ),
        "global_process_loss_measure_mass": float(
            np.sum(process * loss_measure)
        ),
    }


def pressure_summary(
    process,
    loss_measure,
    beta,
    steps,
    prompts,
    trajectories,
    outcomes,
):
    groups = defaultdict(list)
    trajectory_outcomes = {}
    for row, (step, prompt, trajectory, outcome) in enumerate(
        zip(steps, prompts, trajectories, outcomes)
    ):
        groups[(int(step), str(prompt))].append(row)
        trajectory_outcomes[str(trajectory)] = float(outcome)

    result = defaultdict(list)
    for rows in groups.values():
        trajectory_keys = {str(trajectories[row]) for row in rows}
        values = [trajectory_outcomes[key] for key in trajectory_keys]
        if values and all(value == 0.0 for value in values):
            kind = "all_fail"
        elif values and all(value == 1.0 for value in values):
            kind = "all_pass"
        else:
            kind = "mixed"
        row_array = np.asarray(rows, dtype=np.int64)
        mass = loss_measure[row_array]
        effective = beta[row_array] * process[row_array]
        result[kind].append(
            {
                "mass": float(np.sum(mass)),
                "abs_mass": float(np.sum(np.abs(effective) * mass)),
                "nonzero": bool(np.any(np.abs(effective) > 1e-12)),
            }
        )

    summary = {}
    for kind in ("all_fail", "mixed", "all_pass"):
        selected = result[kind]
        total_mass = sum(item["mass"] for item in selected)
        summary[kind] = {
            "groups": len(selected),
            "groups_with_nonzero_process": sum(
                item["nonzero"] for item in selected
            ),
            "effective_loss_measure_weighted_abs_mean": (
                sum(item["abs_mass"] for item in selected) / total_mass
                if total_mass > 0
                else None
            ),
        }
    return summary


def cycle_summary(
    process,
    beta,
    row_loss_measure,
    steps,
    trajectories,
    turns,
    before,
    after,
    outcomes,
    action_rows_by_key,
):
    representative = {}
    for row, (step, trajectory, turn) in enumerate(
        zip(steps, trajectories, turns)
    ):
        key = (int(step), str(trajectory), int(turn))
        representative.setdefault(key, row)

    by_trajectory = defaultdict(list)
    for key, row in representative.items():
        by_trajectory[key[:2]].append(row)

    masses = []
    failure_masses = []
    self_loops = 0
    multistep = 0
    for rows in by_trajectory.values():
        ordered = sorted(rows, key=lambda row: int(turns[row]))
        seen = {}
        for position, row in enumerate(ordered):
            if position == 0:
                seen[before[row]] = 0
            if after[row] in seen:
                segment = ordered[seen[after[row]] : position + 1]
                mass = 0.0
                for item in segment:
                    key = (
                        int(steps[item]),
                        str(trajectories[item]),
                        int(turns[item]),
                    )
                    mass += float(beta[item]) * sum(
                        float(process[copy])
                        * float(row_loss_measure[copy])
                        for copy in action_rows_by_key[key]
                    )
                masses.append(mass)
                if float(outcomes[segment[0]]) == 0.0:
                    failure_masses.append(mass)
                if len(segment) == 1:
                    self_loops += 1
                else:
                    multistep += 1
            seen[after[row]] = position + 1

    return {
        "cycles": len(masses),
        "self_loops": self_loops,
        "multistep": multistep,
        "positive_effective_cycles": sum(
            mass > 1e-8 for mass in masses
        ),
        "negative_effective_cycles": sum(
            mass < -1e-8 for mass in masses
        ),
        "nonzero_effective_cycles": sum(
            abs(mass) > 1e-8 for mass in masses
        ),
        "positive_effective_failure_cycles": sum(
            mass > 1e-8 for mass in failure_masses
        ),
        "maximum_absolute_effective_cycle_mass": (
            max(abs(mass) for mass in masses) if masses else None
        ),
    }


def mixed_margin_summary(
    process,
    outcome_advantage,
    beta,
    steps,
    prompts,
    outcomes,
):
    groups = defaultdict(list)
    for row, (step, prompt) in enumerate(zip(steps, prompts)):
        groups[(int(step), str(prompt))].append(row)
    margins = []
    for rows in groups.values():
        success = [row for row in rows if outcomes[row] == 1.0]
        failure = [row for row in rows if outcomes[row] == 0.0]
        if not success or not failure:
            continue
        sequence = outcome_advantage + beta * process
        margins.append(
            float(np.min(sequence[success]) - np.max(sequence[failure]))
        )
    return {
        "mixed_groups": len(margins),
        "minimum_success_failure_margin": min(margins)
        if margins
        else None,
        "mean_success_failure_margin": float(np.mean(margins))
        if margins
        else None,
    }


def trajectory_endpoint_residual(
    process,
    action_loss_measure,
    steps,
    trajectories,
    turns,
    h_before,
    h_after,
    eligible,
    prompt_scale,
    prompt_loss_measure_reference,
    prompts,
):
    representative = {}
    for row, (step, trajectory, turn) in enumerate(
        zip(steps, trajectories, turns)
    ):
        key = (int(step), str(trajectory), int(turn))
        representative.setdefault(key, row)
    by_trajectory = defaultdict(list)
    for key, row in representative.items():
        by_trajectory[key[:2]].append(row)

    residuals = []
    for rows in by_trajectory.values():
        ordered = sorted(rows, key=lambda row: int(turns[row]))
        if not ordered or not all(eligible[row] for row in ordered):
            continue
        observed = 0.0
        for row in ordered:
            observed += (
                float(process[row])
                * float(action_loss_measure[row])
            )
        scale = prompt_scale[(int(steps[ordered[0]]), str(prompts[ordered[0]]))]
        loss_measure_reference = prompt_loss_measure_reference[
            (int(steps[ordered[0]]), str(prompts[ordered[0]]))
        ]
        expected = (
            float(h_before[ordered[0]]) - float(h_after[ordered[-1]])
        ) * loss_measure_reference / scale
        residuals.append(observed - expected)
    return {
        "trajectories_checked": len(residuals),
        "maximum_absolute_residual": (
            max(abs(value) for value in residuals)
            if residuals
            else None
        ),
    }


def summarize_run(
    label,
    run_dir,
    loss_layout,
    max_step=None,
    actor_measure="legacy-micro",
):
    paths, records = load(run_dir, max_step=max_step)
    if not records:
        raise ValueError(f"{label}: no rollout records")
    columns = list(zip(*records))
    steps = np.asarray(columns[0], dtype=np.int64)
    prompts = np.asarray(columns[1], dtype=object)
    raw_trajectories = np.asarray(columns[2], dtype=object)
    trajectories = np.asarray(
        [
            f"{step}:{trajectory}"
            for step, trajectory in zip(steps, raw_trajectories)
        ],
        dtype=object,
    )
    turns = np.asarray(columns[3], dtype=np.int64)
    outcomes = np.asarray(columns[4], dtype=np.float64)
    outcome_advantage = np.asarray(columns[5], dtype=np.float64)
    regret = np.asarray(
        [np.nan if value is None else float(value) for value in columns[6]],
        dtype=np.float64,
    )
    h_before = np.asarray(
        [np.nan if value is None else float(value) for value in columns[7]],
        dtype=np.float64,
    )
    weights = np.asarray(columns[8], dtype=np.float64)
    beta = np.asarray(columns[9], dtype=np.float64)
    stored_process = np.asarray(columns[10], dtype=np.float64)
    full_before = np.asarray(columns[11], dtype=object)
    full_after = np.asarray(columns[12], dtype=object)
    core_before = np.asarray(columns[13], dtype=object)
    core_after = np.asarray(columns[14], dtype=object)
    variants = {str(value) for value in columns[15]}
    if len(variants) != 1:
        raise ValueError(f"{label}: mixed variants {variants}")

    action_keys = [
        (int(step), str(trajectory), int(turn))
        for step, trajectory, turn in zip(steps, trajectories, turns)
    ]
    multiplicity_by_key = Counter(action_keys)
    multiplicity = np.asarray(
        [multiplicity_by_key[key] for key in action_keys],
        dtype=np.float64,
    )
    action_rows_by_key = defaultdict(list)
    for row, key in enumerate(action_keys):
        action_rows_by_key[key].append(row)
    representative = {}
    for row, key in enumerate(action_keys):
        if key in representative:
            left = representative[key]
            comparable = (
                outcomes,
                outcome_advantage,
                regret,
                h_before,
                weights,
                beta,
                full_before,
                full_after,
                core_before,
                core_after,
            )
            for values in comparable:
                if values[row] != values[left] and not (
                    isinstance(values[row], (float, np.floating))
                    and isinstance(values[left], (float, np.floating))
                    and np.isnan(values[row])
                    and np.isnan(values[left])
                ):
                    raise ValueError(
                        f"{label}: conflicting exact-copy key {key}"
                    )
        else:
            representative[key] = row
    representative_rows = sorted(representative.values())

    microbatch_denominator = np.zeros(len(records), dtype=np.float64)
    row_loss_measure = np.zeros(len(records), dtype=np.float64)
    for step in sorted(set(int(value) for value in steps)):
        step_rows = np.flatnonzero(steps == step)
        if actor_measure == "legacy-micro":
            measure_fn = _microbatch_token_mean_measure
        elif actor_measure == "corrected-global-mini":
            measure_fn = (
                _global_optimizer_minibatch_token_mean_measure
            )
        else:
            raise ValueError(
                f"unknown actor measure {actor_measure!r}"
            )
        denominator, measure, _, _ = measure_fn(
            weights[step_rows],
            loss_layout,
        )
        microbatch_denominator[step_rows] = denominator
        row_loss_measure[step_rows] = measure
    action_loss_measure_by_key = {
        key: float(np.sum(row_loss_measure[rows]))
        for key, rows in action_rows_by_key.items()
    }
    action_loss_measure = np.asarray(
        [action_loss_measure_by_key[key] for key in action_keys],
        dtype=np.float64,
    )

    h_after = h_before + regret - 1.0
    oracle_valid = (
        np.isfinite(regret)
        & np.isfinite(h_before)
        & np.isfinite(h_after)
        & (h_before >= -1e-6)
        & (h_after >= -1e-6)
    )
    by_trajectory = defaultdict(list)
    for row in representative_rows:
        by_trajectory[str(trajectories[row])].append(row)
    complete = {
        trajectory: bool(np.all(oracle_valid[rows]))
        for trajectory, rows in by_trajectory.items()
    }
    row_complete = np.asarray(
        [complete[str(trajectory)] for trajectory in trajectories],
        dtype=bool,
    )
    eligible = (
        oracle_valid
        & row_complete
        & (weights > 0)
    )
    delta = h_before - h_after

    prompt_scale = {}
    prompt_loss_measure_reference = {}
    prompt_global_token_reference = {}
    by_prompt = defaultdict(list)
    for row in representative_rows:
        if eligible[row]:
            by_prompt[(int(steps[row]), str(prompts[row]))].append(row)
    for key, rows in by_prompt.items():
        prompt_scale[key] = max(
            1.0,
            max(abs(float(delta[row])) for row in rows),
        )
        prompt_loss_measure_reference[key] = min(
            float(action_loss_measure[row]) for row in rows
        )
        prompt_global_token_reference[key] = min(
            float(weights[row]) for row in rows
        )

    real_process = np.zeros(len(records), dtype=np.float64)
    prior_global_process = np.zeros(len(records), dtype=np.float64)
    for row in range(len(records)):
        if not eligible[row]:
            continue
        prompt_key = (int(steps[row]), str(prompts[row]))
        scale = prompt_scale[prompt_key]
        measure_reference = prompt_loss_measure_reference[prompt_key]
        real_process[row] = (
            measure_reference
            * delta[row]
            / (scale * action_loss_measure[row])
        )
        prior_global_process[row] = (
            prompt_global_token_reference[prompt_key]
            * delta[row]
            / (scale * weights[row] * multiplicity[row])
        )

    rep_index = {row: index for index, row in enumerate(representative_rows)}
    rep_delta = np.asarray(
        [delta[row] for row in representative_rows],
        dtype=np.float64,
    )
    rep_trajectory = np.asarray(
        [trajectories[row] for row in representative_rows],
        dtype=object,
    )
    rep_strata = defaultdict(list)
    for row in representative_rows:
        if eligible[row]:
            rep_strata[
                (
                    int(steps[row]),
                    str(prompts[row]),
                    int(outcomes[row]),
                    int(round(h_before[row])),
                )
            ].append(rep_index[row])
    shuffled_delta, shuffle_diagnostics = _rotate_within_strata(
        rep_delta,
        rep_strata,
        rep_trajectory,
    )
    shuffled_by_key = {
        action_keys[row]: shuffled_delta[rep_index[row]]
        for row in representative_rows
    }
    shuffled_process = np.zeros(len(records), dtype=np.float64)
    for row in range(len(records)):
        if not eligible[row]:
            continue
        prompt_key = (int(steps[row]), str(prompts[row]))
        scale = prompt_scale[prompt_key]
        measure_reference = prompt_loss_measure_reference[prompt_key]
        shuffled_process[row] = (
            measure_reference * shuffled_by_key[action_keys[row]]
            / (scale * action_loss_measure[row])
        )

    trajectory_outcome = {
        trajectory: float(outcomes[rows[0]])
        for trajectory, rows in by_trajectory.items()
    }
    complete_success = [
        float(complete[trajectory])
        for trajectory in by_trajectory
        if trajectory_outcome[trajectory] == 1.0
    ]
    complete_failure = [
        float(complete[trajectory])
        for trajectory in by_trajectory
        if trajectory_outcome[trajectory] == 0.0
    ]

    cycle_arguments = (
        beta,
        row_loss_measure,
        steps,
        trajectories,
        turns,
    )
    result = {
        "label": label,
        "run_dir": os.path.abspath(run_dir),
        "source_variant": next(iter(variants)),
        "actor_measure": actor_measure,
        "loss_layout": _normalized_loss_layout(loss_layout),
        "steps": sorted(set(int(value) for value in steps)),
        "files": len(paths),
        "loss_rows": len(records),
        "unique_action_rows": len(representative_rows),
        "exact_copy_rate": float(
            (len(records) - len(representative_rows)) / len(records)
        ),
        "trajectories": len(by_trajectory),
        "oracle_row_coverage": float(np.mean(oracle_valid)),
        "complete_trajectory_rate": float(np.mean(list(complete.values()))),
        "complete_success_trajectory_rate": (
            float(np.mean(complete_success)) if complete_success else None
        ),
        "complete_failure_trajectory_rate": (
            float(np.mean(complete_failure)) if complete_failure else None
        ),
        "eligible_row_coverage": float(np.mean(eligible)),
        "prompt_scale_max": max(prompt_scale.values())
        if prompt_scale
        else None,
        "microbatch_token_denominator_min": float(
            np.min(microbatch_denominator)
        ),
        "microbatch_token_denominator_max": float(
            np.max(microbatch_denominator)
        ),
        "prompt_loss_measure_reference_min": min(
            prompt_loss_measure_reference.values()
        )
        if prompt_loss_measure_reference
        else None,
        "prompt_loss_measure_reference_max": max(
            prompt_loss_measure_reference.values()
        )
        if prompt_loss_measure_reference
        else None,
        "stored_to_real_flux_pearson": pearson(
            stored_process[eligible],
            real_process[eligible],
        ),
        "real_flux": process_summary(
            real_process, row_loss_measure, beta
        ),
        "prior_global_token_copy_formula": process_summary(
            prior_global_process, row_loss_measure, beta
        ),
        "shuffled_flux": process_summary(
            shuffled_process, row_loss_measure, beta
        ),
        "real_pressure": pressure_summary(
            real_process,
            row_loss_measure,
            beta,
            steps,
            prompts,
            trajectories,
            outcomes,
        ),
        "shuffled_pressure": pressure_summary(
            shuffled_process,
            row_loss_measure,
            beta,
            steps,
            prompts,
            trajectories,
            outcomes,
        ),
        "real_mixed_margin": mixed_margin_summary(
            real_process,
            outcome_advantage,
            beta,
            steps,
            prompts,
            outcomes,
        ),
        "shuffled_mixed_margin": mixed_margin_summary(
            shuffled_process,
            outcome_advantage,
            beta,
            steps,
            prompts,
            outcomes,
        ),
        "real_endpoint_identity": trajectory_endpoint_residual(
            real_process,
            action_loss_measure,
            steps,
            trajectories,
            turns,
            h_before,
            h_after,
            eligible,
            prompt_scale,
            prompt_loss_measure_reference,
            prompts,
        ),
        "real_full_cycles": cycle_summary(
            real_process,
            *cycle_arguments,
            full_before,
            full_after,
            outcomes,
            action_rows_by_key,
        ),
        "prior_global_full_cycles": cycle_summary(
            prior_global_process,
            *cycle_arguments,
            full_before,
            full_after,
            outcomes,
            action_rows_by_key,
        ),
        "shuffled_full_cycles": cycle_summary(
            shuffled_process,
            *cycle_arguments,
            full_before,
            full_after,
            outcomes,
            action_rows_by_key,
        ),
        "real_core_cycles": cycle_summary(
            real_process,
            *cycle_arguments,
            core_before,
            core_after,
            outcomes,
            action_rows_by_key,
        ),
        "shuffled_core_cycles": cycle_summary(
            shuffled_process,
            *cycle_arguments,
            core_before,
            core_after,
            outcomes,
            action_rows_by_key,
        ),
        "shuffle_diagnostics": shuffle_diagnostics,
    }
    return result


def fmt(value, digits=4):
    if value is None:
        return "NA"
    if isinstance(value, int):
        return str(value)
    return f"{value:.{digits}f}"


def write_markdown(path, result):
    measure_name = {
        "legacy-micro": "legacy per-microbatch token mean",
        "corrected-global-mini": (
            "corrected synchronized optimizer-mini-batch token mean"
        ),
    }[result["actor_measure"]]
    lines = [
        "# Loss-measure-conservative potential-flux audit",
        "",
        "Offline re-estimation on fixed rollouts. This tests scalar advantage "
        f"mass under the {measure_name}; it is not "
        "a trained-policy result, a policy-invariance theorem, or a claim that "
        "parameter-gradient vectors cancel.",
        "",
        "Candidate: `w_a = sum_copy(action_tokens / "
        "actor_measure_denominator)` and `p_a = "
        "prompt_min(w) × (h_before - h_after) / "
        "(prompt_linear_scale × w_a)`.",
        "",
        "Actor layout: "
        f"`world_size={result['loss_layout']['world_size']}`, "
        f"`global_mini="
        f"{result['loss_layout']['global_optimizer_mini_batch_size']}`, "
        f"`runtime_local_mini="
        f"{result['loss_layout']['runtime_local_ppo_mini_batch_size']}`, "
        f"`micro={result['loss_layout']['ppo_micro_batch_size_per_gpu']}`, "
        "`loss_agg_mode=token-mean`, `dynamic_bsz=false`.",
        "",
        "| run | steps | complete trajectories (success/failure) | eligible "
        "rows | prompt scale max | loss-measure reference min–max | "
        "actor-measure token denominator min–max | "
        "stored→flux corr |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for run in result["runs"]:
        lines.append(
            f"| {run['label']} | {len(run['steps'])} | "
            f"{fmt(run['complete_trajectory_rate'])} "
            f"({fmt(run['complete_success_trajectory_rate'])}/"
            f"{fmt(run['complete_failure_trajectory_rate'])}) | "
            f"{fmt(run['eligible_row_coverage'])} | "
            f"{fmt(run['prompt_scale_max'])} | "
            f"{fmt(run['prompt_loss_measure_reference_min'])}–"
            f"{fmt(run['prompt_loss_measure_reference_max'])} | "
            f"{fmt(run['microbatch_token_denominator_min'])}–"
            f"{fmt(run['microbatch_token_denominator_max'])} | "
            f"{fmt(run['stored_to_real_flux_pearson'])} |"
        )
    lines.extend(
        [
            "",
            "| run | channel | nonzero rows | positive/negative rows | "
            "mean loss-measure-weighted \\|beta p\\| | full cycles nonzero "
            "(positive failure) | max \\|cycle mass\\| |",
            "|---|---|---:|---:|---:|---:|---:|",
        ]
    )
    channel_map = (
        ("real_flux", "real_full_cycles"),
        (
            "prior_global_token_copy_formula",
            "prior_global_full_cycles",
        ),
        ("shuffled_flux", "shuffled_full_cycles"),
    )
    for run in result["runs"]:
        for process_name, cycle_name in channel_map:
            process = run[process_name]
            cycle = run[cycle_name]
            lines.append(
                f"| {run['label']} | {process_name} | "
                f"{fmt(process['nonzero_rate'])} | "
                f"{fmt(process['positive_rate'])}/"
                f"{fmt(process['negative_rate'])} | "
                f"{fmt(process['effective_loss_measure_weighted_abs_mean'])} | "
                f"{cycle['nonzero_effective_cycles']} "
                f"({cycle['positive_effective_failure_cycles']}) | "
                f"{fmt(cycle['maximum_absolute_effective_cycle_mass'], 8)} |"
            )
    lines.extend(
        [
            "",
            "| run | channel | all-fail groups with signal | all-fail "
            "mean loss-measure-weighted \\|beta p\\| | minimum mixed "
            "outcome margin |",
            "|---|---|---:|---:|---:|",
        ]
    )
    for run in result["runs"]:
        for prefix in ("real", "shuffled"):
            pressure = run[f"{prefix}_pressure"]["all_fail"]
            margin = run[f"{prefix}_mixed_margin"]
            lines.append(
                f"| {run['label']} | {prefix} | "
                f"{pressure['groups_with_nonzero_process']}/"
                f"{pressure['groups']} | "
                f"{fmt(pressure['effective_loss_measure_weighted_abs_mean'])} | "
                f"{fmt(margin['minimum_success_failure_margin'])} |"
            )
    denominator_scope = (
        "each legacy microbatch"
        if result["actor_measure"] == "legacy-micro"
        else "each synchronized global optimizer mini-step"
    )
    lines.extend(
        [
            "",
            "The whole-update global-token formula is retained as an "
            "explicit falsification control. Because the actor normalizes "
            f"{denominator_scope} separately, whole-update action tokens × "
            "copy multiplicity are not the actor's measure and can leave "
            "nonzero cycle mass. The shuffled channel preserves the within-"
            "stratum delta multiset but breaks action/state alignment.",
            "",
        ]
    )
    with open(path, "w", encoding="utf-8") as output:
        output.write("\n".join(lines))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="append", required=True)
    parser.add_argument("--max-step", type=int, default=None)
    parser.add_argument("--world-size", type=int, default=8)
    parser.add_argument("--ppo-mini-batch-size", type=int, default=256)
    parser.add_argument(
        "--ppo-micro-batch-size-per-gpu",
        type=int,
        default=32,
    )
    parser.add_argument(
        "--actor-measure",
        choices=("legacy-micro", "corrected-global-mini"),
        default="legacy-micro",
    )
    parser.add_argument("--output-json", required=True)
    parser.add_argument("--output-md", required=True)
    args = parser.parse_args()

    loss_layout = {
        "world_size": args.world_size,
        "ppo_mini_batch_size": args.ppo_mini_batch_size,
        "ppo_micro_batch_size_per_gpu": (
            args.ppo_micro_batch_size_per_gpu
        ),
        "use_dynamic_bsz": False,
        "loss_agg_mode": "token-mean",
        "multi_turn": False,
        "policy_loss_mode": "vanilla",
    }
    runs = []
    for specification in args.run:
        if "=" not in specification:
            raise SystemExit(f"invalid --run {specification!r}")
        label, run_dir = specification.split("=", 1)
        runs.append(
            summarize_run(
                label,
                run_dir,
                loss_layout,
                max_step=args.max_step,
                actor_measure=args.actor_measure,
            )
        )
    result = {
        "schema_version": 2,
        "max_step": args.max_step,
        "actor_measure": args.actor_measure,
        "loss_layout": _normalized_loss_layout(loss_layout),
        "caveat": (
            "Fixed-rollout, fixed-surrogate scalar loss-measure audit, not "
            "policy performance, sequential-update invariance, or parameter-"
            "gradient cancellation."
        ),
        "runs": runs,
    }
    with open(args.output_json, "w", encoding="utf-8") as output:
        json.dump(result, output, indent=2, ensure_ascii=False)
        output.write("\n")
    write_markdown(args.output_md, result)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
