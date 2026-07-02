"""Core infection spread simulation logic.

This module encapsulates a simple discrete-time SIR style model that can be
plugged into different user interfaces or visualisations. The engine operates
directly on a provided NetworkX graph instance and maintains the infection
state of each node across iterations.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Set

import networkx as nx

import random
import time

__all__ = ["SimulationParameters", "SimulationSnapshot", "DiseaseSimulationEngine"]


@dataclass(frozen=True)
class SimulationParameters:
    """Configuration values for a simulation run."""

    infection_probability: float
    recovery_probability: float = 0.0
    initial_infected_count: int = 1
    seed: Optional[int] = None

    def __post_init__(self) -> None:
        if not 0.0 <= self.infection_probability <= 1.0:
            raise ValueError("infection_probability must be in [0, 1].")
        if not 0.0 <= self.recovery_probability <= 1.0:
            raise ValueError("recovery_probability must be in [0, 1].")
        if self.initial_infected_count < 0:
            raise ValueError("initial_infected_count must be >= 0.")


@dataclass
class SimulationSnapshot:
    """Immutable capture of simulation state at a single time step."""

    step: int
    susceptible: Set[int]
    infected: Set[int]
    recovered: Set[int]
    elapsed: float

    def to_dict(self) -> Dict[str, object]:
        """Return a serialisable representation of the snapshot."""

        return {
            "step": self.step,
            "susceptible": list(self.susceptible),
            "infected": list(self.infected),
            "recovered": list(self.recovered),
            "elapsed": self.elapsed,
        }


class DiseaseSimulationEngine:
    """Simulate probabilistic disease spread across a social network graph."""

    def __init__(
        self,
        graph: nx.Graph,
        parameters: SimulationParameters,
    ) -> None:
        if graph.number_of_nodes() == 0:
            raise ValueError("Graph must contain at least one node.")

        self.graph = graph
        self.parameters = parameters
        self._rng = random.Random(parameters.seed)

        self.step_count: int = 0
        self._susceptible: Set[int] = set(graph.nodes())
        self._infected: Set[int] = set()
        self._recovered: Set[int] = set()
        self.infection_history: List[int] = []
        self._elapsed_per_step: List[float] = []

        self._initialise_infections()

    # ------------------------------------------------------------------
    # Properties exposing the current state.
    # ------------------------------------------------------------------
    @property
    def susceptible(self) -> Set[int]:
        return set(self._susceptible)

    @property
    def infected(self) -> Set[int]:
        return set(self._infected)

    @property
    def recovered(self) -> Set[int]:
        return set(self._recovered)

    @property
    def elapsed_per_step(self) -> Sequence[float]:
        return tuple(self._elapsed_per_step)

    # ------------------------------------------------------------------
    # Core simulation API.
    # ------------------------------------------------------------------
    def reset(self) -> None:
        """Reset the simulation to the initial state."""

        self.step_count = 0
        self._susceptible = set(self.graph.nodes())
        self._infected.clear()
        self._recovered.clear()
        self.infection_history.clear()
        self._elapsed_per_step.clear()
        self._initialise_infections()

    def run_steps(self, steps: int) -> List[SimulationSnapshot]:
        """Advance the simulation by ``steps`` discrete time units."""

        if steps < 0:
            raise ValueError("steps must be non-negative.")

        snapshots: List[SimulationSnapshot] = []
        for _ in range(steps):
            snapshot = self.step()
            snapshots.append(snapshot)
        return snapshots

    def step(self) -> SimulationSnapshot:
        """Advance the simulation by one time step and return the snapshot."""

        start_time = time.perf_counter()
        newly_infected: Set[int] = set()
        newly_recovered: Set[int] = set()

        for node in list(self._infected):
            for neighbour in self.graph.neighbors(node):
                if neighbour in self._susceptible:
                    if self._rng.random() <= self.parameters.infection_probability:
                        newly_infected.add(neighbour)
            if (
                self.parameters.recovery_probability > 0
                and self._rng.random() <= self.parameters.recovery_probability
            ):
                newly_recovered.add(node)

        # Update state sets atomically after we have processed all infections.
        self._susceptible.difference_update(newly_infected)
        self._infected.update(newly_infected)
        self._infected.difference_update(newly_recovered)
        self._recovered.update(newly_recovered)

        self.step_count += 1
        elapsed = time.perf_counter() - start_time
        self._elapsed_per_step.append(elapsed)
        self.infection_history.append(len(self._infected))

        return SimulationSnapshot(
            step=self.step_count,
            susceptible=self.susceptible,
            infected=self.infected,
            recovered=self.recovered,
            elapsed=elapsed,
        )

    def current_snapshot(self) -> SimulationSnapshot:
        """Return a snapshot of the current state without advancing time."""

        elapsed = self._elapsed_per_step[-1] if self._elapsed_per_step else 0.0
        return SimulationSnapshot(
            step=self.step_count,
            susceptible=self.susceptible,
            infected=self.infected,
            recovered=self.recovered,
            elapsed=elapsed,
        )

    # ------------------------------------------------------------------
    # Analytics helpers.
    # ------------------------------------------------------------------
    def basic_time_complexity(self) -> str:
        """
        Provide a human-readable description of algorithmic complexity.

        For the simple SIR model used here, each step inspects all edges that
        emanate from currently infected nodes. In the worst case (everyone
        infected), this touches every edge once per step, yielding ``O(|E|)``.
        """

        return "Per-step complexity: O(|E|) in the worst case; space: O(|V|)."

    def current_metrics(self) -> Dict[str, object]:
        """Return aggregate metrics useful for status displays."""

        return {
            "step": self.step_count,
            "susceptible": len(self._susceptible),
            "infected": len(self._infected),
            "recovered": len(self._recovered),
            "elapsed_last_step": self._elapsed_per_step[-1] if self._elapsed_per_step else 0.0,
            "avg_elapsed": (
                sum(self._elapsed_per_step) / len(self._elapsed_per_step)
                if self._elapsed_per_step
                else 0.0
            ),
        }

    # ------------------------------------------------------------------
    # Internal helpers.
    # ------------------------------------------------------------------
    def _initialise_infections(self) -> None:
        """Randomly select initial infected nodes."""

        initial_count = min(
            self.parameters.initial_infected_count,
            len(self._susceptible),
        )
        if initial_count <= 0:
            self.infection_history.append(0)
            return

        initial_infected = self._rng.sample(list(self._susceptible), k=initial_count)
        self._susceptible.difference_update(initial_infected)
        self._infected.update(initial_infected)
        self.infection_history.append(len(self._infected))

