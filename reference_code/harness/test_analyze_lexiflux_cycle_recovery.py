#!/usr/bin/env python3
"""Small exact reconstruction tests for cycle recovery diagnostics."""

from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "harness/analyze_lexiflux_cycle_recovery.py"


def load_module():
    spec = importlib.util.spec_from_file_location("cycle_recovery", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def row(
    turn: int,
    before: str,
    after: str,
    hstar: float,
    *,
    outcome: float = 1.0,
    process: float = 0.0,
) -> dict:
    return {
        "audit_turn": turn,
        "audit_state_hash_before": before,
        "audit_state_hash_after": after,
        "audit_core_state_hash_before": before,
        "audit_core_state_hash_after": after,
        "audit_exact_hstar_after": hstar,
        "audit_outcome": outcome,
        "audit_process_advantage": process,
        "audit_beta": 0.25,
    }


def main() -> None:
    module = load_module()
    rows = [
        row(1, "a", "b", 4.0, process=1.0),
        row(2, "b", "a", 5.0, process=-1.0),
        row(3, "a", "c", 3.0),
    ]
    events = module.reconstruct_events(
        rows,
        before_key="audit_state_hash_before",
        after_key="audit_state_hash_after",
        actor_measure_weight=lambda _row: 1.0,
    )
    assert len(events) == 1
    assert events[0]["length"] == 2
    assert events[0]["later_lower_exact_hstar"]
    assert abs(events[0]["raw_process_actor_mass"]) < 1e-12
    assert abs(events[0]["effective_process_actor_mass"]) < 1e-12

    no_recovery = rows[:2]
    events = module.reconstruct_events(
        no_recovery,
        before_key="audit_state_hash_before",
        after_key="audit_state_hash_after",
        actor_measure_weight=lambda _row: 1.0,
    )
    assert len(events) == 1
    assert not events[0]["later_lower_exact_hstar"]
    print(
        {
            "multistep_reconstruction": "PASS",
            "future_lower_hstar": "PASS",
            "telescoping_mass": "PASS",
        }
    )


if __name__ == "__main__":
    main()
