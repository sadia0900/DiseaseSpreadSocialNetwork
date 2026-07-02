"""Utilities for generating social network graphs for the simulation.

This module centralises all graph creation logic so that the rest of the
application can request a network topology without worrying about the
underlying model-specific parameters. We rely on NetworkX for the actual
graph generation routines.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import networkx as nx

__all__ = [
    "generate_erdos_renyi_graph",
    "generate_watts_strogatz_graph",
    "generate_barabasi_albert_graph",
    "load_graph_from_edge_list",
]


def _validate_positive_int(value: int, name: str) -> None:
    """Raise a clear error if ``value`` is not a positive integer."""

    if value <= 0:
        raise ValueError(f"{name} must be a positive integer (got {value}).")


def _validate_probability(probability: float, name: str = "probability") -> None:
    """Ensure a probability parameter lies in the inclusive range [0, 1]."""

    if not 0.0 <= probability <= 1.0:
        raise ValueError(f"{name} must be in the range [0, 1] (got {probability}).")


def generate_erdos_renyi_graph(
    population: int,
    probability: float,
    seed: Optional[int] = None,
) -> nx.Graph:
    """Create an Erdős–Rényi :math:`G(n, p)` random graph."""

    _validate_positive_int(population, "population")
    _validate_probability(probability)
    return nx.erdos_renyi_graph(population, probability, seed=seed)


def generate_watts_strogatz_graph(
    population: int,
    nearest_neighbors: int,
    probability: float,
    seed: Optional[int] = None,
) -> nx.Graph:
    """Create a Watts–Strogatz small-world graph."""

    _validate_positive_int(population, "population")
    _validate_positive_int(nearest_neighbors, "nearest_neighbors")
    if nearest_neighbors >= population:
        raise ValueError("nearest_neighbors must be smaller than population.")
    if nearest_neighbors % 2 != 0:
        raise ValueError("nearest_neighbors must be an even integer.")
    _validate_probability(probability)
    return nx.watts_strogatz_graph(
        n=population,
        k=nearest_neighbors,
        p=probability,
        seed=seed,
    )


def generate_barabasi_albert_graph(
    population: int,
    edges_to_attach: int,
    seed: Optional[int] = None,
) -> nx.Graph:
    """Create a Barabási–Albert scale-free graph."""

    _validate_positive_int(population, "population")
    _validate_positive_int(edges_to_attach, "edges_to_attach")
    if edges_to_attach >= population:
        raise ValueError("edges_to_attach must be smaller than population.")
    return nx.barabasi_albert_graph(population, edges_to_attach, seed=seed)


def load_graph_from_edge_list(
    csv_path: str,
    delimiter: str = ",",
    has_header: bool = True,
) -> nx.Graph:
    """Load an undirected graph from an edge list stored as CSV."""

    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Edge list file not found: {csv_path}")

    graph = nx.Graph()
    with path.open("r", encoding="utf-8") as csv_file:
        if has_header:
            next(csv_file, None)
        for line_number, raw_line in enumerate(csv_file, start=1):
            stripped = raw_line.strip()
            if not stripped:
                continue
            try:
                source, target = stripped.split(delimiter)
            except ValueError as exc:  # pragma: no cover - explicit clarity
                raise ValueError(
                    f"Invalid edge format on line {line_number}: {stripped}"
                ) from exc
            graph.add_edge(source.strip(), target.strip())
    return graph

