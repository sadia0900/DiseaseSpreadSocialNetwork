"""Utility helpers for presenting simulation analytics."""

from __future__ import annotations

from typing import Dict

from ..simulation_engine import DiseaseSimulationEngine, SimulationSnapshot


def format_complexity(engine: DiseaseSimulationEngine) -> str:
    """Return a short human-readable complexity string."""

    return engine.basic_time_complexity()


def format_snapshot_stats(snapshot: SimulationSnapshot) -> Dict[str, str]:
    """
    Convert the latest snapshot and metrics into strings for display.

    The GUI layer consumes these formatted values to update labels without
    duplicating logic.
    """

    totals = {
        "Susceptible": len(snapshot.susceptible),
        "Infected": len(snapshot.infected),
        "Recovered": len(snapshot.recovered),
    }
    return {key: f"{value:,}" for key, value in totals.items()}

