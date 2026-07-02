"""Matplotlib-based visualisation helpers for the disease simulation."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, Optional, Sequence

import networkx as nx
from matplotlib.figure import Figure

HEALTHY_COLOR = "#2ECC71"  # vibrant green
INFECTED_COLOR = "#E74C3C"  # vibrant red
RECOVERED_COLOR = "#3498DB"  # vibrant blue
EDGE_COLOR = "#5D6D7E"  # darker gray for edges
BACKGROUND_COLOR = "#ECF0F1"  # light background


@dataclass(frozen=True)
class VisualisationConfig:
    """Configuration values for rendering the network and charts."""

    node_size: int = 80
    layout_seed: Optional[int] = None
    show_labels: bool = False


class GraphVisualisation:
    """
    Handle drawing of the network graph and infection statistics.

    The class produces a Matplotlib ``Figure`` with two axes: the network
    visualisation and an infection curve. It exposes update methods that the
    GUI layer can call after each simulation step.
    """

    def __init__(self, graph: nx.Graph, config: Optional[VisualisationConfig] = None) -> None:
        self.graph = graph
        self.config = config or VisualisationConfig()
        self.layout: Dict[int, Sequence[float]] = nx.spring_layout(
            self.graph, seed=self.config.layout_seed
        )

        # Lazy imports keep Tkinter-friendly backends optional at runtime.
        from matplotlib import pyplot as plt  # noqa: WPS433 - local import intentional

        self.figure: Figure = Figure(figsize=(12, 6), dpi=100, facecolor=BACKGROUND_COLOR)
        self.graph_ax = self.figure.add_subplot(1, 2, 1, facecolor=BACKGROUND_COLOR)
        self.chart_ax = self.figure.add_subplot(1, 2, 2, facecolor=BACKGROUND_COLOR)

        self.graph_ax.set_title("Social Network", fontsize=14, fontweight='bold', pad=15)
        self.graph_ax.axis("off")

        self.chart_ax.set_title("Active Infections Over Time", fontsize=14, fontweight='bold', pad=15)
        self.chart_ax.set_xlabel("Step", fontsize=11, fontweight='bold')
        self.chart_ax.set_ylabel("Infected Nodes", fontsize=11, fontweight='bold')
        self.chart_ax.grid(True, alpha=0.3, linestyle='--')
        self.chart_ax.set_facecolor(BACKGROUND_COLOR)
        self.chart_line = None

        self._node_collection = None
        self._step_text = self.graph_ax.text(
            0.02, 0.98, "", transform=self.graph_ax.transAxes, va="top"
        )

    # ------------------------------------------------------------------
    # Public API for drawing and updates.
    # ------------------------------------------------------------------
    def draw_initial(
        self,
        susceptible: Iterable[int],
        infected: Iterable[int],
        recovered: Iterable[int],
    ) -> None:
        """Render the network with the initial infection state."""

        self.graph_ax.clear()
        self.graph_ax.set_title("Social Network", fontsize=14, fontweight='bold', pad=15)
        self.graph_ax.axis("off")
        self.graph_ax.set_facecolor(BACKGROUND_COLOR)

        colors = self._build_color_map(susceptible, infected, recovered)
        self._node_collection = nx.draw_networkx_nodes(
            self.graph,
            self.layout,
            nodelist=list(self.graph.nodes()),
            node_color=colors,
            node_size=self.config.node_size,
            ax=self.graph_ax,
            alpha=0.9,
            edgecolors='white',
            linewidths=1.5,
        )
        nx.draw_networkx_edges(
            self.graph, 
            self.layout, 
            ax=self.graph_ax, 
            alpha=0.4,
            edge_color=EDGE_COLOR,
            width=0.8
        )

        if self.config.show_labels:
            nx.draw_networkx_labels(
                self.graph, 
                self.layout, 
                font_size=6, 
                ax=self.graph_ax,
                font_color='black',
                font_weight='bold'
            )

        self._step_text = self.graph_ax.text(
            0.02, 0.98, 
            "Step: 0", 
            transform=self.graph_ax.transAxes, 
            va="top",
            fontsize=12,
            fontweight='bold',
            bbox=dict(boxstyle='round', facecolor='white', alpha=0.8, edgecolor='gray')
        )
        self.figure.tight_layout()

    def update_network(
        self,
        step: int,
        susceptible: Iterable[int],
        infected: Iterable[int],
        recovered: Iterable[int],
    ) -> None:
        """Update node colours to reflect the latest simulation state."""

        if self._node_collection is None:
            raise RuntimeError("draw_initial must be called before update_network.")

        colors = self._build_color_map(susceptible, infected, recovered)
        self._node_collection.set_color(colors)
        self._step_text.set_text(f"Step: {step}")
        self.graph_ax.figure.canvas.draw_idle()
        
        # Enable interactive zoom and pan
        self.graph_ax.set_autoscale_on(False)

    def update_chart(self, infection_history: Sequence[int]) -> None:
        """Update (or create) the infection curve plot."""

        if self.chart_line is None:
            (self.chart_line,) = self.chart_ax.plot(
                list(range(len(infection_history))),
                list(infection_history),
                color=INFECTED_COLOR,
                linewidth=2.5,
                marker='o',
                markersize=4,
                markerfacecolor=INFECTED_COLOR,
                markeredgecolor='white',
                markeredgewidth=1,
                label='Infected',
                alpha=0.8
            )
            self.chart_ax.legend(loc='upper right', fontsize=9, framealpha=0.9)
        else:
            x_data = list(range(len(infection_history)))
            y_data = list(infection_history)
            self.chart_line.set_data(x_data, y_data)
        
        x_data = list(range(len(infection_history)))
        y_data = list(infection_history)
        if len(x_data) > 0:
            self.chart_ax.set_xlim(-0.5, max(1, len(x_data) - 1) + 0.5)
            self.chart_ax.set_ylim(-0.5, max(1, max(y_data, default=0)) * 1.1)

        self.chart_ax.figure.canvas.draw_idle()

    # ------------------------------------------------------------------
    # Internal helpers.
    # ------------------------------------------------------------------
    def _build_color_map(
        self,
        susceptible: Iterable[int],
        infected: Iterable[int],
        recovered: Iterable[int],
    ) -> Sequence[str]:
        """Create a list of colours aligned with ``graph.nodes`` ordering."""

        susceptible_set = set(susceptible)
        infected_set = set(infected)
        recovered_set = set(recovered)

        colors = []
        for node in self.graph.nodes():
            if node in infected_set:
                colors.append(INFECTED_COLOR)
            elif node in recovered_set:
                colors.append(RECOVERED_COLOR)
            elif node in susceptible_set:
                colors.append(HEALTHY_COLOR)
            else:
                colors.append("#9E9E9E")  # fallback (should not happen)
        return colors

