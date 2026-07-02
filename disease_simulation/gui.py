"""Tkinter-based graphical interface for the disease spread simulation."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk
from typing import Optional

import networkx as nx
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk

try:  # pragma: no cover - convenience for running as script
    from .network_generator import (
        generate_barabasi_albert_graph,
        generate_erdos_renyi_graph,
        generate_watts_strogatz_graph,
    )
    from .simulation_engine import DiseaseSimulationEngine, SimulationParameters
    from .utils.analysis import format_complexity, format_snapshot_stats
    from .visualization import GraphVisualisation, VisualisationConfig
except ImportError:  # pragma: no cover
    from network_generator import (  # type: ignore
        generate_barabasi_albert_graph,
        generate_erdos_renyi_graph,
        generate_watts_strogatz_graph,
    )
    from simulation_engine import DiseaseSimulationEngine, SimulationParameters  # type: ignore
    from utils.analysis import format_complexity, format_snapshot_stats  # type: ignore
    from visualization import GraphVisualisation, VisualisationConfig  # type: ignore


class SimulationApp:
    """Encapsulate Tkinter widgets and simulation management."""

    GRAPH_TYPES = ("Erdos-Renyi", "Watts-Strogatz", "Barabasi-Albert")

    def __init__(self, master: tk.Tk) -> None:
        self.master = master
        self.master.title("Disease Spread Simulation")
        self.master.geometry("1400x800")
        
        # Modern color scheme
        self.colors = {
            'bg_primary': '#2C3E50',
            'bg_secondary': '#34495E',
            'bg_tertiary': '#ECF0F1',
            'accent': '#3498DB',
            'success': '#2ECC71',
            'danger': '#E74C3C',
            'warning': '#F39C12',
            'text_light': '#FFFFFF',
            'text_dark': '#2C3E50'
        }
        
        # Configure style
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self._configure_styles()

        self.graph: Optional[nx.Graph] = None
        self.engine: Optional[DiseaseSimulationEngine] = None
        self.visualisation: Optional[GraphVisualisation] = None
        self.canvas: Optional[FigureCanvasTkAgg] = None
        self.toolbar: Optional[NavigationToolbar2Tk] = None
        self._after_id: Optional[str] = None
        self._running: bool = False

        # Tk variables for controls.
        self.graph_type_var = tk.StringVar(value=self.GRAPH_TYPES[0])
        self.population_var = tk.IntVar(value=200)
        self.infection_prob_var = tk.DoubleVar(value=0.05)
        self.recovery_prob_var = tk.DoubleVar(value=0.02)
        self.initial_infected_var = tk.IntVar(value=3)
        self.param_a_var = tk.DoubleVar(value=0.02)  # meaning depends on graph
        self.param_b_var = tk.DoubleVar(value=0.1)
        self.steps_per_tick_var = tk.IntVar(value=1)

        self.stats_labels: dict[str, tk.StringVar] = {}

        self.param_a_entry: Optional[ttk.Entry] = None
        self.param_b_entry: Optional[ttk.Entry] = None

        self._build_layout()
        self._attach_events()
        self._update_parameter_fields()
    
    def _configure_styles(self) -> None:
        """Configure modern ttk styles with colors."""
        self.style.configure('Title.TLabel', 
                           background=self.colors['bg_primary'],
                           foreground=self.colors['text_light'],
                           font=('Segoe UI', 14, 'bold'))
        self.style.configure('Header.TLabelFrame',
                           background=self.colors['bg_secondary'],
                           foreground=self.colors['text_light'],
                           borderwidth=2,
                           relief='raised')
        self.style.configure('Header.TLabelFrame.Label',
                           background=self.colors['bg_secondary'],
                           foreground=self.colors['text_light'],
                           font=('Segoe UI', 10, 'bold'))
        self.style.configure('Primary.TButton',
                           background=self.colors['accent'],
                           foreground=self.colors['text_light'],
                           font=('Segoe UI', 9, 'bold'),
                           padding=5)
        self.style.map('Primary.TButton',
                      background=[('active', '#2980B9'), ('pressed', '#21618C')])
        self.style.configure('Success.TButton',
                           background=self.colors['success'],
                           foreground=self.colors['text_light'],
                           font=('Segoe UI', 9, 'bold'),
                           padding=5)
        self.style.map('Success.TButton',
                      background=[('active', '#27AE60'), ('pressed', '#229954')])
        self.style.configure('Danger.TButton',
                           background=self.colors['danger'],
                           foreground=self.colors['text_light'],
                           font=('Segoe UI', 9, 'bold'),
                           padding=5)
        self.style.map('Danger.TButton',
                      background=[('active', '#C0392B'), ('pressed', '#A93226')])
        self.style.configure('Stats.TLabel',
                           background=self.colors['bg_tertiary'],
                           foreground=self.colors['text_dark'],
                           font=('Segoe UI', 9))
        self.style.configure('StatsValue.TLabel',
                           background=self.colors['bg_tertiary'],
                           foreground=self.colors['accent'],
                           font=('Segoe UI', 10, 'bold'))

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_layout(self) -> None:
        # Main container with background
        main_container = tk.Frame(self.master, bg=self.colors['bg_tertiary'])
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Control panel with modern styling
        control_frame = tk.Frame(main_container, bg=self.colors['bg_primary'], width=320)
        control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=2, pady=2)
        control_frame.pack_propagate(False)
        
        # Title
        title_label = tk.Label(control_frame, 
                              text="Disease Spread\nSimulation",
                              bg=self.colors['bg_primary'],
                              fg=self.colors['text_light'],
                              font=('Segoe UI', 13, 'bold'),
                              pady=8)
        title_label.pack(fill=tk.X)

        graph_frame = tk.LabelFrame(control_frame, 
                                    text="Network Configuration", 
                                    bg=self.colors['bg_secondary'],
                                    fg=self.colors['text_light'],
                                    font=('Segoe UI', 9, 'bold'),
                                    padx=8, pady=6,
                                    relief='raised',
                                    bd=2)
        graph_frame.pack(fill=tk.X, pady=(0, 6), padx=8)

        self._add_labeled_widget(graph_frame, "Graph Type", self._graph_type_widget, bg=self.colors['bg_secondary'])
        self._add_labeled_widget(graph_frame, "Population", lambda parent: self._spinbox(parent, self.population_var, 10, 5000), bg=self.colors['bg_secondary'])
        self.param_a_label, _ = self._add_labeled_widget(graph_frame, "Parameter A", self._param_a_widget, bg=self.colors['bg_secondary'])
        self.param_b_label, _ = self._add_labeled_widget(graph_frame, "Parameter B", self._param_b_widget, bg=self.colors['bg_secondary'])

        simulation_frame = tk.LabelFrame(control_frame,
                                         text="Simulation Parameters",
                                         bg=self.colors['bg_secondary'],
                                         fg=self.colors['text_light'],
                                         font=('Segoe UI', 9, 'bold'),
                                         padx=8, pady=6,
                                         relief='raised',
                                         bd=2)
        simulation_frame.pack(fill=tk.X, pady=(0, 6), padx=8)

        self._add_labeled_widget(
            simulation_frame,
            "Infection Probability",
            lambda parent: ttk.Entry(parent, textvariable=self.infection_prob_var, width=12),
            bg=self.colors['bg_secondary']
        )
        self._add_labeled_widget(
            simulation_frame,
            "Recovery Probability",
            lambda parent: ttk.Entry(parent, textvariable=self.recovery_prob_var, width=12),
            bg=self.colors['bg_secondary']
        )
        self._add_labeled_widget(
            simulation_frame,
            "Initial Infected",
            lambda parent: self._spinbox(parent, self.initial_infected_var, 0, 500),
            bg=self.colors['bg_secondary']
        )
        self._add_labeled_widget(
            simulation_frame,
            "Steps / Tick",
            lambda parent: self._spinbox(parent, self.steps_per_tick_var, 1, 50),
            bg=self.colors['bg_secondary']
        )

        button_frame = tk.Frame(control_frame, bg=self.colors['bg_primary'])
        button_frame.pack(fill=tk.X, pady=(0, 6), padx=8)

        self.start_button = tk.Button(button_frame, 
                                      text="▶ Start", 
                                      command=self.start_simulation,
                                      bg=self.colors['success'],
                                      fg=self.colors['text_light'],
                                      font=('Segoe UI', 9, 'bold'),
                                      relief='raised',
                                      bd=2,
                                      padx=8,
                                      pady=5,
                                      cursor='hand2')
        self.pause_button = tk.Button(button_frame, 
                                     text="⏸ Pause", 
                                     command=self.pause_simulation, 
                                     state=tk.DISABLED,
                                     bg=self.colors['warning'],
                                     fg=self.colors['text_light'],
                                     font=('Segoe UI', 9, 'bold'),
                                     relief='raised',
                                     bd=2,
                                     padx=8,
                                     pady=5,
                                     cursor='hand2')
        self.reset_button = tk.Button(button_frame, 
                                     text="⏹ Reset", 
                                     command=self.reset_simulation, 
                                     state=tk.DISABLED,
                                     bg=self.colors['danger'],
                                     fg=self.colors['text_light'],
                                     font=('Segoe UI', 9, 'bold'),
                                     relief='raised',
                                     bd=2,
                                     padx=8,
                                     pady=5,
                                     cursor='hand2')

        self.start_button.pack(fill=tk.X, pady=2)
        self.pause_button.pack(fill=tk.X, pady=2)
        self.reset_button.pack(fill=tk.X, pady=2)
        
        # Add hover effects
        self._add_button_hover(self.start_button, self.colors['success'], '#27AE60')
        self._add_button_hover(self.pause_button, self.colors['warning'], '#E67E22')
        self._add_button_hover(self.reset_button, self.colors['danger'], '#C0392B')

        # Collapsible stats panel at the bottom
        self.stats_expanded = True  # Start expanded by default
        stats_container = tk.Frame(control_frame, bg=self.colors['bg_primary'])
        stats_container.pack(side=tk.BOTTOM, fill=tk.X, padx=8, pady=(0, 8))
        
        # Stats header button (clickable)
        self.stats_header = tk.Button(stats_container,
                                     text="▲ Current Stats",
                                     command=self._toggle_stats,
                                     bg=self.colors['bg_secondary'],
                                     fg=self.colors['text_light'],
                                     font=('Segoe UI', 9, 'bold'),
                                     relief='raised',
                                     bd=2,
                                     padx=8,
                                     pady=5,
                                     cursor='hand2',
                                     anchor='w')
        self.stats_header.pack(fill=tk.X, side=tk.BOTTOM)
        self._add_button_hover(self.stats_header, self.colors['bg_secondary'], '#3D4E5F')
        
        # Stats content frame with scrollbar (expanded by default, shows upward)
        self.stats_content = tk.LabelFrame(stats_container,
                                          text="",
                                          bg=self.colors['bg_tertiary'],
                                          fg=self.colors['text_dark'],
                                          font=('Segoe UI', 9, 'bold'),
                                          padx=0, pady=0,
                                          relief='raised',
                                          bd=2)
        # Pack it initially since we start expanded
        self.stats_content.pack(fill=tk.BOTH, side=tk.BOTTOM, pady=(0, 3), expand=False)
        
        # Create canvas and scrollbar for scrollable stats
        self.stats_canvas = tk.Canvas(self.stats_content,
                                bg=self.colors['bg_tertiary'],
                                highlightthickness=0,
                                height=120)  # Set a fixed height to enable scrolling
        self.stats_scrollbar = tk.Scrollbar(self.stats_content,
                                      orient="vertical",
                                      command=self.stats_canvas.yview,
                                      bg=self.colors['bg_secondary'],
                                      troughcolor=self.colors['bg_tertiary'],
                                      width=12)
        self.stats_scrollable_frame = tk.Frame(self.stats_canvas, bg=self.colors['bg_tertiary'])
        
        def update_scroll_region(event=None):
            self.stats_canvas.configure(scrollregion=self.stats_canvas.bbox("all"))
        
        self.stats_scrollable_frame.bind("<Configure>", update_scroll_region)
        
        self.stats_canvas.create_window((0, 0), window=self.stats_scrollable_frame, anchor="nw")
        self.stats_canvas.configure(yscrollcommand=self.stats_scrollbar.set)
        
        # Pack canvas and scrollbar
        self.stats_canvas.pack(side="left", fill="both", expand=True, padx=8, pady=8)
        self.stats_scrollbar.pack(side="right", fill="y")
        
        # Bind mousewheel to canvas
        def _on_mousewheel(event):
            self.stats_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        self.stats_canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        # Update scroll region when canvas is resized
        self.stats_canvas.bind('<Configure>', lambda e: self.stats_canvas.itemconfig(
            self.stats_canvas.find_all()[0], width=e.width) if self.stats_canvas.find_all() else None)

        stats_colors = {
            "Susceptible": self.colors['success'],
            "Infected": self.colors['danger'],
            "Recovered": self.colors['accent'],
            "Step": self.colors['warning']
        }
        
        for label in ("Susceptible", "Infected", "Recovered", "Step"):
            var = tk.StringVar(value="0")
            stat_container_inner = tk.Frame(self.stats_scrollable_frame, bg=self.colors['bg_tertiary'])
            stat_container_inner.pack(fill=tk.X, pady=3, padx=4)
            
            label_widget = tk.Label(stat_container_inner, 
                                   text=f"{label}:",
                                   bg=self.colors['bg_tertiary'],
                                   fg=self.colors['text_dark'],
                                   font=('Segoe UI', 8),
                                   anchor='w',
                                   width=15)
            label_widget.pack(fill=tk.X, pady=(0, 1))
            
            value_widget = tk.Label(stat_container_inner,
                                   textvariable=var,
                                   bg=self.colors['bg_tertiary'],
                                   fg=stats_colors.get(label, self.colors['text_dark']),
                                   font=('Segoe UI', 9, 'bold'),
                                   anchor='w',
                                   width=15)
            value_widget.pack(fill=tk.X)
            self.stats_labels[label] = var

        # Canvas frame for matplotlib figure with zoom controls
        self.figure_container = tk.Frame(main_container, bg=self.colors['bg_tertiary'])
        self.figure_container.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=2, pady=2)

    def _attach_events(self) -> None:
        self.graph_type_var.trace_add("write", lambda *_: self._update_parameter_fields())

    def _graph_type_widget(self, parent: ttk.Frame) -> ttk.Widget:
        combo = ttk.Combobox(parent, textvariable=self.graph_type_var, values=self.GRAPH_TYPES, state="readonly")
        return combo

    def _param_a_widget(self, parent: ttk.Frame) -> ttk.Widget:
        self.param_a_entry = ttk.Entry(parent, textvariable=self.param_a_var, width=12)
        return self.param_a_entry

    def _param_b_widget(self, parent: ttk.Frame) -> ttk.Widget:
        self.param_b_entry = ttk.Entry(parent, textvariable=self.param_b_var, width=12)
        return self.param_b_entry

    def _spinbox(self, parent: ttk.Frame, variable: tk.Variable, minimum: int, maximum: int) -> ttk.Spinbox:
        return ttk.Spinbox(parent, from_=minimum, to=maximum, textvariable=variable, width=12)

    def _add_labeled_widget(self, parent, label: str, widget_factory, bg=None):
        bg = bg or self.colors['bg_secondary']
        row = tk.Frame(parent, bg=bg)
        row.pack(fill=tk.X, pady=2, padx=3)
        
        label_widget = tk.Label(row, 
                               text=label,
                               bg=bg,
                               fg=self.colors['text_light'],
                               font=('Segoe UI', 8),
                               anchor='w',
                               width=20)  # Fixed width for consistent alignment
        label_widget.pack(side=tk.LEFT, padx=(0, 5))
        
        widget = widget_factory(row) if callable(widget_factory) else widget_factory
        # Ensure widget is packed to the right
        if hasattr(widget, 'pack'):
            widget.pack(side=tk.RIGHT, anchor='e')
        return label_widget, widget
    
    def _add_button_hover(self, button, normal_color, hover_color):
        """Add hover effect to buttons."""
        def on_enter(e):
            if button['state'] != 'disabled':
                button.config(bg=hover_color)
        
        def on_leave(e):
            if button['state'] != 'disabled':
                button.config(bg=normal_color)
        
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)
    
    def _toggle_stats(self) -> None:
        """Toggle the stats panel expansion (opens upward)."""
        if self.stats_expanded:
            # Collapse: hide the content
            self.stats_content.pack_forget()
            self.stats_header.config(text="▼ Current Stats")
            self.stats_expanded = False
        else:
            # Expand: show the content above the header
            # Pack content at bottom - it will appear above the header since header is already packed
            self.stats_content.pack(fill=tk.X, side=tk.BOTTOM, pady=(0, 3))
            self.stats_header.config(text="▲ Current Stats")
            self.stats_expanded = True

    # ------------------------------------------------------------------
    # Simulation lifecycle controls
    # ------------------------------------------------------------------
    def start_simulation(self) -> None:
        if self._running:
            return

        try:
            if self.engine is None:
                self._initialise_simulation()
        except ValueError as exc:
            messagebox.showerror("Invalid parameters", str(exc))
            return

        if self.engine is None or self.visualisation is None:
            return

        self._running = True
        self.pause_button.configure(state=tk.NORMAL)
        self.reset_button.configure(state=tk.NORMAL)
        self.start_button.configure(state=tk.DISABLED)
        self._schedule_step()

    def pause_simulation(self) -> None:
        if not self._running:
            return
        self._running = False
        if self._after_id is not None:
            self.master.after_cancel(self._after_id)
            self._after_id = None
        self.start_button.configure(state=tk.NORMAL)

    def reset_simulation(self) -> None:
        self.pause_simulation()

        if self.engine is not None and self.visualisation is not None:
            self.engine.reset()
            snapshot = self.engine.current_snapshot()
            self.visualisation.draw_initial(
                snapshot.susceptible,
                snapshot.infected,
                snapshot.recovered,
            )
            self.visualisation.update_chart(self.engine.infection_history)
            self._update_stats(snapshot)
            self.canvas.draw()

        self.pause_button.configure(state=tk.DISABLED)
        self.reset_button.configure(state=tk.DISABLED)
        self.start_button.configure(state=tk.NORMAL)
        self.engine = None
        self.graph = None

    # ------------------------------------------------------------------
    # Simulation execution
    # ------------------------------------------------------------------
    def _schedule_step(self) -> None:
        if not self._running:
            return
        self._after_id = self.master.after(100, self._perform_step)

    def _perform_step(self) -> None:
        if not self._running or self.engine is None or self.visualisation is None:
            return

        steps = max(1, int(self.steps_per_tick_var.get()))
        snapshot = None
        for _ in range(steps):
            snapshot = self.engine.step()
            if not snapshot.infected:
                break
        if snapshot is None:
            return

        self.visualisation.update_network(
            snapshot.step,
            snapshot.susceptible,
            snapshot.infected,
            snapshot.recovered,
        )
        self.visualisation.update_chart(self.engine.infection_history)
        self._update_stats(snapshot)

        # Auto-stop if disease dies out.
        if not snapshot.infected:
            self.pause_simulation()
        else:
            self._schedule_step()

    # ------------------------------------------------------------------
    # Setup helpers
    # ------------------------------------------------------------------
    def _initialise_simulation(self) -> None:
        population = int(self.population_var.get())
        infection_prob = float(self.infection_prob_var.get())
        recovery_prob = float(self.recovery_prob_var.get())
        initial_infected = int(self.initial_infected_var.get())
        param_a = float(self.param_a_var.get())
        param_b = float(self.param_b_var.get())

        graph_type = self.graph_type_var.get()
        self.graph = self._generate_graph(graph_type, population, param_a, param_b)

        params = SimulationParameters(
            infection_probability=infection_prob,
            recovery_probability=recovery_prob,
            initial_infected_count=initial_infected,
        )
        self.engine = DiseaseSimulationEngine(self.graph, params)
        self._setup_visualisation()

        snapshot = self.engine.current_snapshot()
        if self.visualisation is not None:
            self.visualisation.draw_initial(
                snapshot.susceptible,
                snapshot.infected,
                snapshot.recovered,
            )
            self.visualisation.update_chart(self.engine.infection_history)
            self.canvas.draw()
        self._update_stats(snapshot)

    def _setup_visualisation(self) -> None:
        if self.graph is None:
            return

        if self.canvas is not None:
            self.canvas.get_tk_widget().destroy()
        if self.toolbar is not None:
            self.toolbar.destroy()

        self.visualisation = GraphVisualisation(
            self.graph,
            config=VisualisationConfig(layout_seed=42),
        )
        self.canvas = FigureCanvasTkAgg(self.visualisation.figure, master=self.figure_container)
        widget = self.canvas.get_tk_widget()
        widget.pack(fill=tk.BOTH, expand=True)
        
        # Add navigation toolbar with zoom and pan capabilities
        self.toolbar = NavigationToolbar2Tk(self.canvas, self.figure_container)
        self.toolbar.update()
        self.canvas.draw()

    def _generate_graph(
        self,
        graph_type: str,
        population: int,
        param_a: float,
        param_b: float,
    ) -> nx.Graph:
        if graph_type == "Erdos-Renyi":
            return generate_erdos_renyi_graph(population, param_a)
        if graph_type == "Watts-Strogatz":
            k = int(param_a)
            if k % 2 != 0:
                raise ValueError("Parameter A must be even for Watts-Strogatz (nearest neighbours).")
            return generate_watts_strogatz_graph(population, k, param_b)
        if graph_type == "Barabasi-Albert":
            return generate_barabasi_albert_graph(population, int(param_a))
        raise ValueError(f"Unsupported graph type: {graph_type}")

    def _update_stats(self, snapshot) -> None:
        if self.engine is None:
            return

        formatted = format_snapshot_stats(snapshot)
        for key, value in formatted.items():
            if key in self.stats_labels:
                self.stats_labels[key].set(value)
        if "Step" in self.stats_labels:
            self.stats_labels["Step"].set(str(snapshot.step))
        if "Complexity" in self.stats_labels:
            self.stats_labels["Complexity"].set(format_complexity(self.engine))

    def _update_parameter_fields(self) -> None:
        graph_type = self.graph_type_var.get()
        if graph_type == "Erdos-Renyi":
            self.param_a_var.set(0.02)
            self.param_b_var.set(0.0)
            self.param_a_label.configure(text="Edge Probability")
            self.param_b_label.configure(text="(unused)")
        elif graph_type == "Watts-Strogatz":
            self.param_a_var.set(6)
            self.param_b_var.set(0.1)
            self.param_a_label.configure(text="Nearest Neighbours")
            self.param_b_label.configure(text="Rewire Probability")
        else:  # Barabasi-Albert
            self.param_a_var.set(3)
            self.param_b_var.set(0.0)
            self.param_a_label.configure(text="Edges to Attach")
            self.param_b_label.configure(text="(unused)")

        # Parameter B is only meaningful for Watts-Strogatz.
        state = tk.NORMAL if graph_type == "Watts-Strogatz" else tk.DISABLED
        if self.param_b_entry is not None:
            self.param_b_entry.configure(state=state)


def launch_app() -> None:
    """Entry point used by ``main.py`` to display the GUI."""

    root = tk.Tk()
    SimulationApp(root)
    root.mainloop()

