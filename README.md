# 🦠 Disease Spread Simulation on Social Networks

An interactive desktop application that models how infectious diseases propagate through synthetic social networks, using a probabilistic **SIR (Susceptible → Infected → Recovered)** model with real-time visualization.

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Status](https://img.shields.io/badge/status-active-brightgreen)

---

## ✨ Overview

This project simulates epidemic dynamics across three classic network topologies and renders the spread live on a graph, alongside an infection curve — giving an intuitive feel for how network structure shapes outbreak behavior.

| Topology | Description |
|---|---|
| **Erdős–Rényi** | Purely random connections — no structural bias |
| **Watts–Strogatz** | Small-world networks with high clustering and short path lengths |
| **Barabási–Albert** | Scale-free networks with hub nodes (preferential attachment) |

## 🎮 Features

- **Real-time simulation** — watch susceptible, infected, and recovered nodes update live on the graph
- **Configurable parameters** — infection probability, recovery probability, initial infected count, population size, simulation speed
- **Interactive visualization** — zoom/pan via an embedded Matplotlib toolbar, live infection curve, color-coded node states
- **Modern UI** — dark-themed Tkinter interface with responsive layout and hover effects
- **Performance insights** — per-step timing and time-complexity display

## 🖥️ Screenshots

*(Add a screenshot or GIF of the running simulation here — it makes the repo pop!)*

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- `networkx`, `matplotlib` (Tkinter ships with most standard Python installs)

```bash
pip install networkx matplotlib
```

> On some Linux distros, Tkinter needs a separate install:
> ```bash
> sudo apt-get install python3-tk
> ```

### Run

```bash
python -m disease_simulation.main
```

or

```bash
python disease_simulation/main.py
```

## 🧠 How It Works

Each simulation step applies two probabilistic rules across the network graph:

```
For each infected node i:
    For each susceptible neighbor j of i:
        infect j with probability p_infect
    recover i with probability p_recover
```

- **Time complexity:** O(|E|) per step
- **Space complexity:** O(|V| + |E|)

## 📁 Project Structure

```
disease_simulation/
├── main.py                # Application entry point
├── gui.py                 # Tkinter GUI and app controller
├── network_generator.py   # Graph topology generation (NetworkX)
├── simulation_engine.py   # Core SIR simulation logic
├── visualization.py       # Live Matplotlib rendering
└── utils/
    └── analysis.py        # Stats formatting helpers
```

## 🛠️ Tech Stack

- **NetworkX** — graph generation and layout
- **Matplotlib** — real-time plotting embedded in Tkinter
- **Tkinter** — desktop GUI framework

## 📄 Documentation

Full technical documentation, architecture diagrams, and algorithm details are in [`file.md`](./file.md). A written report and presentation slides are included as LaTeX source (`report.tex`, `presentation.tex`).

## 🔮 Possible Extensions

- Interventions: quarantine, social distancing, vaccination
- Multiple disease strains
- CSV/JSON export of simulation runs
- Network metrics panel (clustering coefficient, path length)

## 📜 License

MIT — feel free to use, modify, and learn from this project.
