#!/usr/bin/env python3
"""Localize responsibility inside certified unrecovered exact-state cycles.

For a deterministic unit-cost cycle

    s_0 --a_0--> s_1 --...--> s_L = s_0,

exact Bellman regret d_t = 1 + h*(s_{t+1}) - h*(s_t) satisfies
sum_t d_t = L by telescoping.  Hence at least one transition in every exact
cycle has positive regret.  Penalizing the closure action is not justified:
it can have zero regret and be the locally correct return from a detour.

This audit compares five retrospective localizers:

* broad: every transition in a certified unrecovered cycle;
* bellman_positive: every positive-exact-regret transition in such a cycle;
* belief_repeat_bellman: the subset whose resulting exact-state/observation
  pair has already appeared in the trajectory;
* entry: the first transition of that cycle;
* closure: the transition that returns to the repeated state;
* max_regret: the earliest maximum-exact-regret transition in the cycle.

No policy is trained here.  The audit is an operator-selection gate only.
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from audit_g2po_allfail_closure import (
    EXACT_PLANNER_STATUSES,
    advertised_actions,
    current_observation,
    projected_action,
)
from audit_online_reward_channels import load_rows


def _rate(numerator: int | float, denominator: int | float) -> float | None:
    return numerator / denominator if denominator else None


def _finite(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _exact(row: dict[str, Any], suffix: str) -> float | None:
    status = str(row.get(f"audit_exact_planner_status_{suffix}"))
    value = _finite(row.get(f"audit_exact_hstar_{suffix}"))
    return value if status in EXACT_PLANNER_STATUSES else None


def _normalized_observation(row: dict[str, Any]) -> str | None:
    try:
        observation = current_observation(str(row["input"]))
    except (KeyError, ValueError):
        return None
    return " ".join(observation.lower().split())


def trajectory_localizers(
    rows: list[dict[str, Any]],
) -> dict[str, Any]:
    ordered = sorted(rows, key=lambda row: int(row["audit_turn"]))
    masks = {
        name: [False] * len(ordered)
        for name in (
            "broad",
            "bellman_positive",
            "belief_repeat_bellman",
            "entry",
            "closure",
            "max_regret",
        )
    }
    counts = Counter()
    conservation_errors: list[float] = []
    if not ordered or float(ordered[0]["audit_outcome"]) != 0.0:
        return {
            "rows": ordered,
            "masks": masks,
            "counts": dict(counts),
            "conservation_errors": conservation_errors,
        }

    seen = {str(ordered[0]["audit_state_hash_before"]): 0}
    for end, row in enumerate(ordered):
        after = str(row["audit_state_hash_after"])
        if after in seen:
            start = seen[after]
            length = end + 1 - start
            if length > 1:
                counts["cycles"] += 1
                close_hstar = _exact(row, "after")
                suffix = [_exact(item, "after") for item in ordered[end + 1 :]]
                if close_hstar is None or any(
                    value is None for value in suffix
                ):
                    counts["missing_suffix"] += 1
                elif any(
                    float(value) < float(close_hstar)
                    for value in suffix
                    if value is not None
                ):
                    counts["recovered"] += 1
                else:
                    segment = ordered[start : end + 1]
                    regrets = [
                        _finite(item.get("audit_exact_regret"))
                        for item in segment
                    ]
                    exact_segment = all(
                        _exact(item, "before") is not None
                        and _exact(item, "after") is not None
                        and regret is not None
                        for item, regret in zip(segment, regrets)
                    )
                    if not exact_segment:
                        counts["unrecovered_missing_segment_exact"] += 1
                    else:
                        numeric = [float(value) for value in regrets]
                        error = abs(sum(numeric) - length)
                        conservation_errors.append(error)
                        if error > 1e-8:
                            counts["conservation_failures"] += 1
                        else:
                            counts["certified_exact_unrecovered"] += 1
                            for position in range(start, end + 1):
                                masks["broad"][position] = True
                            for offset, value in enumerate(numeric):
                                if value > 1e-12:
                                    masks["bellman_positive"][
                                        start + offset
                                    ] = True
                            masks["entry"][start] = True
                            masks["closure"][end] = True
                            maximum = max(numeric)
                            max_offset = next(
                                offset
                                for offset, value in enumerate(numeric)
                                if abs(value - maximum) <= 1e-12
                            )
                            masks["max_regret"][start + max_offset] = True
                            counts["max_regret_nonpositive"] += int(
                                maximum <= 1e-12
                            )
        seen[after] = end + 1

    # Resolve the POMDP aliasing that an environment-state cycle alone
    # cannot: a state-preserving examine/look action may reveal a new
    # observation.  We mark a positive-regret cycle action only when the
    # *resulting* (exact latent state, current observation) node has already
    # been seen.  The final action has no recorded next prompt and therefore
    # fails closed.
    seen_belief_nodes: set[tuple[str, str]] = set()
    for position, row in enumerate(ordered):
        before_observation = _normalized_observation(row)
        if before_observation is not None:
            seen_belief_nodes.add(
                (
                    str(row["audit_state_hash_before"]),
                    before_observation,
                )
            )
        if position + 1 >= len(ordered):
            continue
        next_row = ordered[position + 1]
        if str(row["audit_state_hash_after"]) != str(
            next_row["audit_state_hash_before"]
        ):
            counts["broken_state_chain"] += 1
            continue
        after_observation = _normalized_observation(next_row)
        if after_observation is None:
            counts["missing_after_observation"] += 1
            continue
        after_belief_node = (
            str(row["audit_state_hash_after"]),
            after_observation,
        )
        if (
            masks["bellman_positive"][position]
            and after_belief_node in seen_belief_nodes
        ):
            masks["belief_repeat_bellman"][position] = True
        seen_belief_nodes.add(after_belief_node)
    return {
        "rows": ordered,
        "masks": masks,
        "counts": dict(counts),
        "conservation_errors": conservation_errors,
    }


def _mask_summary(
    records: list[dict[str, Any]],
    name: str,
    allfail_trajectory_keys: set[tuple[int, str]],
) -> dict[str, Any]:
    selected = []
    repeated_action = []
    repeated_exact_state_action = []
    repeated_exact_transition = []
    projection_valid_marks = 0
    excluded_unadvertised_marks = 0
    failure_actions = 0
    trajectories_hit = 0
    for record in records:
        rows = record["rows"]
        if not rows:
            continue
        trajectory_key = (
            int(rows[0]["step"]),
            str(rows[0]["audit_trajectory_uid"]),
        )
        if trajectory_key not in allfail_trajectory_keys:
            continue
        failure_actions += len(rows)
        hit = False
        prior_actions: set[str] = set()
        prior_exact_state_actions: set[tuple[str, str]] = set()
        prior_exact_transitions: set[tuple[str, str, str]] = set()
        for position, row in enumerate(rows):
            action = projected_action(str(row["output"]))
            state_action = (
                str(row["audit_state_hash_before"]),
                action,
            )
            transition = (
                str(row["audit_state_hash_before"]),
                action,
                str(row["audit_state_hash_after"]),
            )
            if record["masks"][name][position] and bool(
                row.get("audit_action_valid", False)
            ):
                projection_valid_marks += 1
                is_advertised = action in set(
                    advertised_actions(str(row["input"]))
                )
                if not is_advertised:
                    excluded_unadvertised_marks += 1
                else:
                    selected.append(row)
                    repeated_action.append(action in prior_actions)
                    repeated_exact_state_action.append(
                        state_action in prior_exact_state_actions
                    )
                    repeated_exact_transition.append(
                        transition in prior_exact_transitions
                    )
                    hit = True
            prior_actions.add(action)
            prior_exact_state_actions.add(state_action)
            prior_exact_transitions.add(transition)
        trajectories_hit += int(hit)

    regrets = [_finite(row.get("audit_exact_regret")) for row in selected]
    regrets = [value for value in regrets if value is not None]
    advertised = [
        projected_action(str(row["output"]))
        in set(advertised_actions(str(row["input"])))
        for row in selected
    ]
    return {
        "marked_actions": len(selected),
        "projection_valid_marks_before_advertised_filter": (
            projection_valid_marks
        ),
        "excluded_unadvertised_marks": excluded_unadvertised_marks,
        "excluded_unadvertised_rate": _rate(
            excluded_unadvertised_marks, projection_valid_marks
        ),
        "marked_allfail_action_rate": _rate(
            len(selected), failure_actions
        ),
        "allfail_trajectories_hit": trajectories_hit,
        "exact_regret_coverage": _rate(len(regrets), len(selected)),
        "zero_exact_regret_rate": _rate(
            sum(abs(value) <= 1e-8 for value in regrets), len(regrets)
        ),
        "positive_exact_regret_rate": _rate(
            sum(value > 1e-8 for value in regrets), len(regrets)
        ),
        "unit_exact_regret_rate": _rate(
            sum(abs(value - 1.0) <= 1e-8 for value in regrets),
            len(regrets),
        ),
        "regressive_exact_regret_rate": _rate(
            sum(value > 1.0 + 1e-8 for value in regrets), len(regrets)
        ),
        "lexiflux_raw_zero_rate": _rate(
            sum(abs(1.0 - value) <= 1e-8 for value in regrets),
            len(regrets),
        ),
        "dpepo_depth_action_repeat_rate": _rate(
            sum(repeated_action), len(repeated_action)
        ),
        "dpepo_depth_exact_state_action_repeat_rate": _rate(
            sum(repeated_exact_state_action),
            len(repeated_exact_state_action),
        ),
        "exact_transition_repeat_rate": _rate(
            sum(repeated_exact_transition),
            len(repeated_exact_transition),
        ),
        "mean_exact_regret": (
            statistics.mean(regrets) if regrets else None
        ),
        "advertised_action_valid_rate": _rate(
            sum(advertised), len(advertised)
        ),
        "verb_counts": dict(
            sorted(
                Counter(
                    projected_action(str(row["output"])).split(maxsplit=1)[0]
                    for row in selected
                ).items()
            )
        ),
    }


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_trajectory: dict[tuple[int, str], list[dict[str, Any]]] = defaultdict(
        list
    )
    by_prompt: dict[tuple[int, str], list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_trajectory[
            (int(row["step"]), str(row["audit_trajectory_uid"]))
        ].append(row)
        by_prompt[
            (int(row["step"]), str(row["audit_prompt_uid"]))
        ].append(row)

    allfail_prompts = set()
    allfail_trajectory_keys = set()
    for prompt_key, prompt_rows in by_prompt.items():
        outcomes = {
            str(row["audit_trajectory_uid"]): float(row["audit_outcome"])
            for row in prompt_rows
        }
        if set(outcomes.values()) == {0.0}:
            allfail_prompts.add(prompt_key)
            allfail_trajectory_keys.update(
                (prompt_key[0], trajectory) for trajectory in outcomes
            )

    records = [
        trajectory_localizers(trajectory_rows)
        for trajectory_rows in by_trajectory.values()
    ]
    counts = Counter()
    conservation_errors = []
    for record in records:
        counts.update(record["counts"])
        conservation_errors.extend(record["conservation_errors"])

    summaries = {
        name: _mask_summary(records, name, allfail_trajectory_keys)
        for name in (
            "broad",
            "bellman_positive",
            "belief_repeat_bellman",
            "entry",
            "closure",
            "max_regret",
        )
    }
    group_support = {}
    record_by_key = {
        (
            int(record["rows"][0]["step"]),
            str(record["rows"][0]["audit_trajectory_uid"]),
        ): record
        for record in records
        if record["rows"]
    }
    for name in summaries:
        varying = 0
        any_signal = 0
        for prompt_key in allfail_prompts:
            prompt_rows = by_prompt[prompt_key]
            trajectory_ids = sorted(
                {str(row["audit_trajectory_uid"]) for row in prompt_rows}
            )
            costs = []
            for trajectory_id in trajectory_ids:
                record = record_by_key[(prompt_key[0], trajectory_id)]
                valid_marks = sum(
                    bool(marked)
                    and bool(row.get("audit_action_valid", False))
                    for row, marked in zip(
                        record["rows"], record["masks"][name]
                    )
                )
                costs.append(valid_marks / len(record["rows"]))
            any_signal += int(any(value > 0 for value in costs))
            varying += int(max(costs, default=0) - min(costs, default=0) > 1e-12)
        group_support[name] = {
            "allfail_any_signal_rate": _rate(
                any_signal, len(allfail_prompts)
            ),
            "allfail_varying_signal_rate": _rate(
                varying, len(allfail_prompts)
            ),
        }

    return {
        "rows": len(rows),
        "trajectories": len(by_trajectory),
        "allfail_prompt_groups": len(allfail_prompts),
        "cycle_counts": dict(sorted(counts.items())),
        "conservation": {
            "cycles_checked": len(conservation_errors),
            "maximum_absolute_sum_regret_minus_length": (
                max(conservation_errors) if conservation_errors else None
            ),
            "failures_over_1e_8": sum(
                error > 1e-8 for error in conservation_errors
            ),
        },
        "operators": summaries,
        "group_support": group_support,
    }


def analyze(runs: dict[str, Path], max_step: int) -> dict[str, Any]:
    arms = {}
    for label, run_dir in runs.items():
        _paths, rows, _loss_rows, _duplicates, failures = load_rows(
            str(run_dir), max_step=max_step
        )
        if failures:
            raise ValueError(f"{label}: {failures[:3]}")
        observed = sorted({int(row["step"]) for row in rows})
        if observed != list(range(1, max_step + 1)):
            raise ValueError(f"{label}: incomplete steps {observed}")
        arms[label] = summarize(rows)
    return {
        "analysis": "certified_cycle_responsibility",
        "scope": (
            "Retrospective frozen-rollout credit-localization gate. "
            "No candidate policy was trained."
        ),
        "max_step": max_step,
        "arms": arms,
    }


def _pct(value: float | None) -> str:
    return "NA" if value is None else f"{100 * value:.2f}%"


def render(result: dict[str, Any]) -> str:
    lines = [
        "# Certified cycle responsibility audit",
        "",
        result["scope"],
        "",
        "For every exact unit-cost cycle, Bellman regret telescopes to "
        "`sum(delta_t) = cycle_length`. This audit verifies that identity "
        "before using regret to localize responsibility.",
        "",
        "| arm | localizer | all-fail actions marked | exact regret=0 | exact regret=1 / LexiFlux raw=0 | prior exact (state,action) repeat | mean exact regret | all-fail groups varying |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for arm, summary in result["arms"].items():
        for name in (
            "broad",
            "bellman_positive",
            "belief_repeat_bellman",
            "entry",
            "closure",
            "max_regret",
        ):
            operator = summary["operators"][name]
            support = summary["group_support"][name]
            lines.append(
                f"| {arm} | {name} | "
                f"{_pct(operator['marked_allfail_action_rate'])} | "
                f"{_pct(operator['zero_exact_regret_rate'])} | "
                f"{_pct(operator['lexiflux_raw_zero_rate'])} | "
                f"{_pct(operator['dpepo_depth_exact_state_action_repeat_rate'])} | "
                f"{operator['mean_exact_regret']} | "
                f"{_pct(support['allfail_varying_signal_rate'])} |"
            )
    lines.extend(["", "## Conservation integrity", ""])
    for arm, summary in result["arms"].items():
        conservation = summary["conservation"]
        lines.append(
            f"- **{arm}**: checked {conservation['cycles_checked']} cycles; "
            "max `|sum(regret)-length|` = "
            f"{conservation['maximum_absolute_sum_regret_minus_length']}; "
            f"failures = {conservation['failures_over_1e_8']}."
        )
    lines.extend(
        [
            "",
            "A closure or entry rule is rejected if it frequently selects "
            "zero-regret transitions. `bellman_positive` is the union of "
            "positive-regret actions in certified cycles; unlike a broad "
            "loop penalty, it never blames an exact-regret-zero recovery "
            "action. Rows with exact regret one are also the precise blind "
            "spot of raw LexiFlux potential difference "
            "`h*(s)-h*(s') = 1-regret = 0`. Neither `bellman_positive` nor "
            "`belief_repeat_bellman` nor `max_regret` is yet an accepted "
            "algorithm: online value must "
            "still be tested against G2PO, LexiFlux, and generic repeat "
            "penalties, with no-wandering and held-out-success gates.",
            "",
        ]
    )
    return "\n".join(lines)


def _parse_run(value: str) -> tuple[str, Path]:
    if "=" not in value:
        raise argparse.ArgumentTypeError("--run requires LABEL=PATH")
    label, path = value.split("=", 1)
    return label, Path(path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run", action="append", type=_parse_run, required=True)
    parser.add_argument("--max-step", type=int, required=True)
    parser.add_argument("--output-json", type=Path, required=True)
    parser.add_argument("--output-md", type=Path, required=True)
    args = parser.parse_args()
    result = analyze(dict(args.run), args.max_step)
    args.output_json.write_text(
        json.dumps(result, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    args.output_md.write_text(render(result), encoding="utf-8")
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
