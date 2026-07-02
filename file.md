# Disease Spread Simulation on Social Networks - Project Documentation

## Table of Contents
1. [Project Overview](#project-overview)
2. [Project Structure](#project-structure)
3. [File-by-File Explanation](#file-by-file-explanation)
4. [Libraries and Dependencies](#libraries-and-dependencies)
5. [Workflow and Architecture](#workflow-and-architecture)
6. [Key Features](#key-features)
7. [Usage Guide](#usage-guide)
8. [Algorithm Details](#algorithm-details)

---

## Project Overview

This project is an interactive simulation tool that models the spread of infectious diseases across synthetic social network graphs. It implements a probabilistic SIR (Susceptible-Infected-Recovered) model to demonstrate how diseases propagate through different network topologies. The application features a modern graphical user interface with real-time visualization, allowing users to experiment with various parameters and observe the dynamics of disease spread.

### Key Capabilities
- Generate three types of social network topologies (Erdős–Rényi, Watts–Strogatz, Barabási–Albert)
- Simulate disease spread with configurable infection and recovery probabilities
- Real-time visualization of network state and infection curves
- Interactive zoom and pan controls for detailed graph exploration
- Modern, color-coded UI with intuitive controls

---

## Project Structure

```
Disease-Spread-SocialNetwork/
│
├── disease_simulation/          # Main package directory
│   ├── __init__.py              # Package initialization
│   ├── main.py                  # Application entry point
│   ├── gui.py                   # Graphical user interface
│   ├── network_generator.py     # Network topology generation
│   ├── simulation_engine.py     # Core simulation logic
│   ├── visualization.py         # Graph and chart rendering
│   └── utils/                   # Utility functions
│       ├── __init__.py
│       └── analysis.py          # Statistics and formatting
│
├── report.tex                   # LaTeX project report
├── presentation.tex             # LaTeX presentation slides
└── file.md                      # This documentation file
```

---

## File-by-File Explanation

### 1. `disease_simulation/main.py`

**Purpose**: Entry point for the application.

**Key Components**:
- `main()` function that launches the GUI application
- Handles both module import and direct script execution
- Simple wrapper that calls `launch_app()` from `gui.py`

**How it works**:
```python
def main() -> None:
    """Run the Tkinter application."""
    launch_app()
```

When executed, it initializes the Tkinter root window and starts the simulation application.

---

### 2. `disease_simulation/gui.py`

**Purpose**: Provides the complete graphical user interface for the simulation.

**Key Components**:

#### `SimulationApp` Class
- **Initialization**: Sets up the main window, color scheme, and UI components
- **Color Scheme**: Modern dark theme with vibrant accent colors
  - Primary background: `#2C3E50` (dark blue-gray)
  - Secondary background: `#34495E` (lighter blue-gray)
  - Accent colors: Blue (`#3498DB`), Green (`#2ECC71`), Red (`#E74C3C`), Orange (`#F39C12`)

#### Main UI Sections:
1. **Network Configuration Panel**
   - Graph type selection (Erdős–Rényi, Watts–Strogatz, Barabási–Albert)
   - Population size control
   - Graph-specific parameters (Parameter A and B)

2. **Simulation Parameters Panel**
   - Infection probability
   - Recovery probability
   - Initial infected count
   - Steps per tick (simulation speed)

3. **Control Buttons**
   - **Start**: Begins the simulation
   - **Pause**: Temporarily stops the simulation
   - **Reset**: Resets to initial state

4. **Statistics Display**
   - Real-time counts: Susceptible, Infected, Recovered
   - Current step number
   - Complexity information

5. **Visualization Area**
   - Network graph display (left panel)
   - Infection curve chart (right panel)
   - **Navigation Toolbar**: Provides zoom, pan, and save functionality

#### Key Methods:
- `_build_layout()`: Constructs all UI components
- `_configure_styles()`: Sets up modern ttk widget styles
- `start_simulation()`: Initializes and begins simulation
- `pause_simulation()`: Pauses running simulation
- `reset_simulation()`: Resets to initial state
- `_initialise_simulation()`: Creates graph and simulation engine
- `_setup_visualisation()`: Configures matplotlib canvas with zoom toolbar
- `_perform_step()`: Executes simulation steps and updates display

**UI Enhancements**:
- Modern color scheme with dark theme
- Hover effects on buttons
- Color-coded statistics
- Responsive layout with proper spacing
- Integrated matplotlib navigation toolbar for zoom/pan

---

### 3. `disease_simulation/network_generator.py`

**Purpose**: Generates different types of social network graphs using NetworkX.

**Key Functions**:

#### `generate_erdos_renyi_graph(population, probability, seed=None)`
- Creates a random graph where each possible edge exists with probability `p`
- **Parameters**:
  - `population`: Number of nodes
  - `probability`: Edge creation probability (0-1)
  - `seed`: Random seed for reproducibility
- **Characteristics**: Random connectivity, no particular structure

#### `generate_watts_strogatz_graph(population, nearest_neighbors, probability, seed=None)`
- Creates a small-world network
- **Parameters**:
  - `population`: Number of nodes
  - `nearest_neighbors`: Number of nearest neighbors (must be even)
  - `probability`: Rewiring probability (0-1)
  - `seed`: Random seed
- **Characteristics**: High clustering, short path lengths (small-world property)

#### `generate_barabasi_albert_graph(population, edges_to_attach, seed=None)`
- Creates a scale-free network using preferential attachment
- **Parameters**:
  - `population`: Number of nodes
  - `edges_to_attach`: Number of edges to attach from new nodes
  - `seed`: Random seed
- **Characteristics**: Power-law degree distribution, hub nodes

#### `load_graph_from_edge_list(csv_path, delimiter, has_header)`
- Loads a graph from a CSV edge list file
- Useful for importing real-world network data

**Validation Functions**:
- `_validate_positive_int()`: Ensures positive integer values
- `_validate_probability()`: Ensures probability values are in [0, 1]

---

### 4. `disease_simulation/simulation_engine.py`

**Purpose**: Core simulation logic implementing the SIR disease spread model.

**Key Classes**:

#### `SimulationParameters` (Dataclass)
- Stores simulation configuration:
  - `infection_probability`: Probability of infection per contact (0-1)
  - `recovery_probability`: Probability of recovery per step (0-1)
  - `initial_infected_count`: Number of initially infected nodes
  - `seed`: Random seed for reproducibility

#### `SimulationSnapshot` (Dataclass)
- Captures state at a single time step:
  - `step`: Current step number
  - `susceptible`: Set of susceptible node IDs
  - `infected`: Set of infected node IDs
  - `recovered`: Set of recovered node IDs
  - `elapsed`: Time taken for this step

#### `DiseaseSimulationEngine` Class

**State Management**:
- Maintains three sets: `_susceptible`, `_infected`, `_recovered`
- Tracks step count and infection history
- Records timing information for performance analysis

**Core Methods**:

1. **`__init__(graph, parameters)`**
   - Initializes the simulation with a graph and parameters
   - Randomly selects initial infected nodes
   - Sets up random number generator

2. **`step()` → SimulationSnapshot**
   - **Infection Phase**: For each infected node, attempts to infect susceptible neighbors
     - Probability of infection: `infection_probability`
   - **Recovery Phase**: Infected nodes may recover
     - Probability of recovery: `recovery_probability`
   - Updates state sets atomically
   - Records timing and updates history
   - Returns snapshot of new state

3. **`reset()`**
   - Resets simulation to initial state
   - Re-initializes infections

4. **`current_snapshot()` → SimulationSnapshot**
   - Returns current state without advancing time

5. **`run_steps(steps)` → List[SimulationSnapshot]**
   - Executes multiple steps at once
   - Returns list of snapshots

**Algorithm Complexity**:
- **Time**: O(|E|) per step in worst case (all nodes infected)
- **Space**: O(|V| + |E|) for graph and state sets

---

### 5. `disease_simulation/visualization.py`

**Purpose**: Handles all visualization of the network graph and infection statistics.

**Key Components**:

#### `VisualisationConfig` (Dataclass)
- Configuration for rendering:
  - `node_size`: Size of nodes in pixels
  - `layout_seed`: Seed for graph layout (ensures consistency)
  - `show_labels`: Whether to show node labels

#### `GraphVisualisation` Class

**Color Scheme**:
- **Susceptible (Healthy)**: `#2ECC71` (vibrant green)
- **Infected**: `#E74C3C` (vibrant red)
- **Recovered**: `#3498DB` (vibrant blue)
- **Edges**: `#BDC3C7` (light gray, semi-transparent)
- **Background**: `#ECF0F1` (light gray)

**Layout**:
- Uses NetworkX `spring_layout` algorithm for node positioning
- Two-panel matplotlib figure:
  - **Left panel**: Network graph visualization
  - **Right panel**: Infection curve over time

**Key Methods**:

1. **`draw_initial(susceptible, infected, recovered)`**
   - Renders initial network state
   - Colors nodes according to their state
   - Draws edges with transparency
   - Sets up step counter display

2. **`update_network(step, susceptible, infected, recovered)`**
   - Updates node colors to reflect current state
   - Updates step counter
   - Efficiently updates only changed elements

3. **`update_chart(infection_history)`**
   - Updates or creates infection curve
   - Shows infected count over time
   - Includes markers and grid for readability
   - Auto-scales axes

**Visual Enhancements**:
- Node borders (white) for better visibility
- Semi-transparent edges
- Grid and markers on charts
- Step counter with styled background box
- Legend on infection chart

---

### 6. `disease_simulation/utils/analysis.py`

**Purpose**: Provides utility functions for formatting and analyzing simulation data.

**Key Functions**:

#### `format_snapshot_stats(snapshot) → Dict[str, str]`
- Converts snapshot data into formatted strings for display
- Returns dictionary with formatted counts:
  - "Susceptible": Formatted number with commas
  - "Infected": Formatted number with commas
  - "Recovered": Formatted number with commas

#### `format_complexity(engine) → str`
- Returns human-readable complexity description
- Extracts from engine's `basic_time_complexity()` method

**Usage**: These functions are used by the GUI to display statistics in a user-friendly format.

---

## Libraries and Dependencies

### Core Libraries

#### 1. **NetworkX** (`networkx`)
- **Purpose**: Graph generation and manipulation
- **Usage**:
  - Creating graph structures (Erdős–Rényi, Watts–Strogatz, Barabási–Albert)
  - Graph layout algorithms (`spring_layout`)
  - Graph drawing utilities (`draw_networkx_nodes`, `draw_networkx_edges`)
- **Version**: Compatible with NetworkX 2.x and 3.x

#### 2. **Matplotlib** (`matplotlib`)
- **Purpose**: Data visualization and plotting
- **Usage**:
  - Creating figure and axes for network visualization
  - Plotting infection curves
  - Embedding plots in Tkinter GUI
  - Navigation toolbar for zoom/pan functionality
- **Components Used**:
  - `matplotlib.figure.Figure`
  - `matplotlib.backends.backend_tkagg.FigureCanvasTkAgg`
  - `matplotlib.backends.backend_tkagg.NavigationToolbar2Tk`
- **Version**: Compatible with Matplotlib 3.x

#### 3. **Tkinter** (`tkinter`)
- **Purpose**: Graphical user interface framework
- **Usage**:
  - Main application window
  - Widgets (buttons, labels, entries, spinboxes, comboboxes)
  - Event handling and scheduling
  - Layout management
- **Components Used**:
  - `tkinter` (main module)
  - `tkinter.ttk` (themed widgets)
  - `tkinter.messagebox` (error dialogs)
- **Note**: Tkinter is included with Python standard library

### Standard Library Modules

#### 4. **random**
- **Purpose**: Random number generation for probabilistic simulation
- **Usage**: `random.Random` for seeded random number generation

#### 5. **time**
- **Purpose**: Performance measurement
- **Usage**: `time.perf_counter()` for timing simulation steps

#### 6. **typing**
- **Purpose**: Type hints for code clarity
- **Usage**: `Optional`, `Dict`, `List`, `Set`, `Sequence`, `Iterable`

#### 7. **dataclasses**
- **Purpose**: Creating data classes
- **Usage**: `@dataclass` decorator for configuration and snapshot classes

#### 8. **pathlib**
- **Purpose**: File path handling
- **Usage**: `Path` class for loading graph files

### Installation

To install required dependencies:

```bash
pip install networkx matplotlib
```

Note: Tkinter is typically included with Python installations. On some Linux distributions, you may need to install it separately:
```bash
sudo apt-get install python3-tk  # Debian/Ubuntu
```

---

## Workflow and Architecture

### Application Flow

```
┌─────────────────────────────────────────────────────────────┐
│                    User Launches Application                 │
│                      (main.py → gui.py)                      │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              GUI Initialization (SimulationApp)              │
│  • Create main window with modern UI                         │
│  • Set up control panels and visualization area              │
│  • Configure color scheme and styles                         │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              User Configures Parameters                      │
│  • Select graph type and parameters                          │
│  • Set infection/recovery probabilities                      │
│  • Choose initial infected count                             │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              User Clicks "Start" Button                      │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│         _initialise_simulation() Method Called               │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 1. network_generator.py                              │   │
│  │    • Generate graph based on selected type           │   │
│  │    • Returns NetworkX Graph object                   │   │
│  └─────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 2. simulation_engine.py                              │   │
│  │    • Create DiseaseSimulationEngine                  │   │
│  │    • Initialize with graph and parameters            │   │
│  │    • Randomly select initial infected nodes          │   │
│  └─────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 3. visualization.py                                  │   │
│  │    • Create GraphVisualisation object                │   │
│  │    • Compute graph layout (spring_layout)            │   │
│  │    • Draw initial network state                      │   │
│  └─────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 4. Embed in GUI                                      │   │
│  │    • Create matplotlib canvas                        │   │
│  │    • Add navigation toolbar (zoom/pan)               │   │
│  │    • Display initial statistics                      │   │
│  └─────────────────────────────────────────────────────┘   │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              Simulation Loop Begins                          │
│              (_schedule_step() → _perform_step())            │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              Each Simulation Step                            │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 1. engine.step()                                     │   │
│  │    • For each infected node:                         │   │
│  │      - Check all neighbors                           │   │
│  │      - Infect susceptible neighbors (probabilistic)  │   │
│  │    • Recover infected nodes (probabilistic)          │   │
│  │    • Update state sets                               │   │
│  │    • Record snapshot and timing                      │   │
│  └─────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 2. visualization.update_network()                    │   │
│  │    • Update node colors based on new state           │   │
│  │    • Update step counter                             │   │
│  └─────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 3. visualization.update_chart()                      │   │
│  │    • Update infection curve                          │   │
│  │    • Adjust axes if needed                           │   │
│  └─────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 4. _update_stats()                                   │   │
│  │    • Format and display statistics                   │   │
│  │    • Update complexity information                   │   │
│  └─────────────────────────────────────────────────────┘   │
│  ┌─────────────────────────────────────────────────────┐   │
│  │ 5. Schedule next step (if not paused/stopped)        │   │
│  └─────────────────────────────────────────────────────┘   │
└───────────────────────────┬─────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────┐
│              User Interactions                               │
│  • Pause: Stops simulation loop                             │
│  • Reset: Returns to initial state                          │
│  • Zoom/Pan: Use matplotlib toolbar                         │
│  • Parameter changes: Require reset to take effect          │
└─────────────────────────────────────────────────────────────┘
```

### Data Flow

1. **Graph Generation**:
   ```
   User Parameters → network_generator.py → NetworkX Graph
   ```

2. **Simulation State**:
   ```
   Graph + Parameters → DiseaseSimulationEngine → State Sets (S, I, R)
   ```

3. **Visualization**:
   ```
   State Sets → GraphVisualisation → Matplotlib Figure → Tkinter Canvas
   ```

4. **User Feedback**:
   ```
   Simulation State → analysis.py → Formatted Strings → GUI Labels
   ```

### Component Interactions

- **GUI ↔ Simulation Engine**: GUI creates and controls the engine, receives snapshots
- **GUI ↔ Visualization**: GUI creates visualization, passes state updates
- **Simulation Engine ↔ Network**: Engine operates on NetworkX graph structure
- **Visualization ↔ Network**: Visualization reads graph structure for layout and drawing

---

## Key Features

### 1. **Multiple Network Topologies**
- **Erdős–Rényi**: Random graphs with uniform edge probability
- **Watts–Strogatz**: Small-world networks with high clustering
- **Barabási–Albert**: Scale-free networks with hub nodes

### 2. **Configurable Simulation Parameters**
- Infection probability (0-1)
- Recovery probability (0-1)
- Initial infected count
- Steps per tick (simulation speed)

### 3. **Real-Time Visualization**
- Live network graph with color-coded nodes
- Infection curve showing spread over time
- Step counter and statistics display

### 4. **Interactive Controls**
- Start/Pause/Reset buttons
- Zoom and pan via matplotlib toolbar
- Save graph/chart functionality

### 5. **Modern UI Design**
- Dark theme with vibrant accent colors
- Color-coded statistics
- Hover effects on buttons
- Responsive layout

### 6. **Performance Monitoring**
- Step timing information
- Complexity analysis display
- Efficient state updates

---

## Usage Guide

### Running the Application

1. **From command line**:
   ```bash
   python -m disease_simulation.main
   ```
   or
   ```bash
   python disease_simulation/main.py
   ```

2. **As a module**:
   ```python
   from disease_simulation.gui import launch_app
   launch_app()
   ```

### Using the Interface

1. **Configure Network**:
   - Select graph type from dropdown
   - Set population size (10-5000)
   - Adjust graph-specific parameters (Parameter A and B)

2. **Set Simulation Parameters**:
   - **Infection Probability**: Likelihood of transmission per contact (0.0-1.0)
   - **Recovery Probability**: Likelihood of recovery per step (0.0-1.0)
   - **Initial Infected**: Number of nodes to start as infected
   - **Steps per Tick**: How many simulation steps per update (1-50)

3. **Start Simulation**:
   - Click "▶ Start" button
   - Watch the network evolve in real-time
   - Observe infection curve on the right panel

4. **Interact with Visualization**:
   - **Zoom**: Use toolbar zoom tool or mouse wheel
   - **Pan**: Use toolbar pan tool or drag
   - **Reset View**: Use toolbar home button
   - **Save**: Use toolbar save button to export image

5. **Control Simulation**:
   - **Pause**: Temporarily stop simulation
   - **Reset**: Return to initial state (requires new start)

### Parameter Guidelines

#### Graph Types and Parameters:

**Erdős–Rényi**:
- Parameter A: Edge probability (0.01-0.1 recommended)
- Parameter B: Not used

**Watts–Strogatz**:
- Parameter A: Nearest neighbors (even number, 4-20 recommended)
- Parameter B: Rewiring probability (0.1-0.5 recommended)

**Barabási–Albert**:
- Parameter A: Edges to attach (2-10 recommended)
- Parameter B: Not used

#### Simulation Parameters:

- **Low Infection (0.01-0.05)**: Slow, controlled spread
- **Medium Infection (0.05-0.15)**: Moderate spread
- **High Infection (0.15-0.5)**: Rapid spread
- **Recovery (0.01-0.1)**: Allows nodes to recover and become immune

---

## Algorithm Details

### SIR Model Implementation

The simulation implements a discrete-time SIR (Susceptible-Infected-Recovered) model:

1. **States**:
   - **S (Susceptible)**: Can become infected
   - **I (Infected)**: Can infect others, may recover
   - **R (Recovered)**: Immune, cannot be reinfected

2. **Transitions**:
   - **S → I**: When a susceptible node has an infected neighbor, infection occurs with probability `p_infect`
   - **I → R**: An infected node recovers with probability `p_recover` per step

3. **Update Rules** (per step):
   ```
   For each infected node i:
       For each neighbor j of i:
           If j is susceptible:
               Infect j with probability p_infect
       
       Recover i with probability p_recover
   ```

### Complexity Analysis

- **Time Complexity per Step**: O(|E|)
  - In worst case (all nodes infected), we check every edge once
  - Each edge is checked at most once per step (from infected node to neighbor)
  
- **Space Complexity**: O(|V| + |E|)
  - Graph storage: O(|V| + |E|)
  - State sets: O(|V|)
  - Layout positions: O(|V|)
  - History: O(steps)

### Graph Layout Algorithm

The visualization uses NetworkX's `spring_layout` algorithm:
- Models nodes as particles with repulsive forces
- Models edges as springs with attractive forces
- Iteratively minimizes energy to find stable layout
- Deterministic when seed is provided

---

## Future Enhancements

Potential improvements and extensions:

1. **Dynamic Parameters**: Adjust parameters during simulation
2. **Interventions**: Quarantine, social distancing, vaccination
3. **Multiple Strains**: Different disease variants with varying properties
4. **Export Functionality**: Save simulation data to CSV/JSON
5. **3D Visualization**: Use Plotly for interactive 3D graphs
6. **Network Metrics**: Display clustering coefficient, path length, etc.
7. **Animation Controls**: Speed adjustment, step-by-step mode
8. **Multiple Simulations**: Compare different parameter sets side-by-side

---

## Conclusion

This project provides a comprehensive tool for understanding disease spread dynamics in social networks. The modular architecture makes it easy to extend with new features, and the modern UI makes it accessible for both educational and research purposes. The combination of different network topologies and configurable parameters allows for extensive experimentation and analysis.

---

**Last Updated**: 2024
**Version**: 1.0
**License**: See project repository for license information

