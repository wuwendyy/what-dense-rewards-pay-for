"""Advantage couplings C0-C9 (see core.py docstring)."""
from .core import (
    C0, C1, C2, C3, C4, C5, C6, C7, C8, C9, REGISTRY, Coupling, CouplingOutput,
    anchored_potential, batch_diagnostics, bounded_progress, centred_rank, group_kind,
    make_coupling, outcome_advantage, success_failure_margin,
)

__all__ = [n for n in dir() if not n.startswith("_")]
