# anyvis

`anyvis` is a premium, interactive Knowledge Graph visualization widget for Jupyter and Marimo notebooks, powered by `anywidget` and `vis-network`.

It is specifically designed to handle complex hierarchical document structures and semantic relationships (like those found in GraphRAG or legal tech pipelines).

## Features
- **Seamless NetworkX Integration**: Convert `networkx` graphs into interactive widgets with a single method call (`from_networkx`).
- **Dynamic Physics & Sizing**: Change physics solvers on the fly. Toggle `size_by_degree` to dynamically scale nodes by their connection count.
- **Neighborhood Highlighting**: Hover over a node to highlight its direct neighbors while fading out the rest of the graph.
- **Rich Interactive Tooltips**: Hovering over nodes and edges displays elegant HTML tooltips showing all metadata (automatically parsed from the NetworkX attributes).
- **Customizable Node Shapes**: Default shapes are circles (`dot`), but you can override the `shape` for specific nodes or the entire graph.
- **Dark Mode Support**: Looks great in both light and dark themes (perfect for Marimo).
- **Resizable Canvas**: Adjust the height of the widget dynamically by dragging the bottom-right corner.

## Installation

```bash
uv add anyvis
# OR
pip install anyvis
```

## Quick Start (Marimo / Jupyter)

```python
import marimo as mo
import networkx as nx
from src.anyvis.widget import AnyVisWidget

# 1. Create a dummy GraphRAG network using NetworkX
G = nx.Graph()

# Add a Section Header with a custom shape
G.add_node("sec1", label="Article 4", node_type="SectionHeader", shape="box", page=12)

# Add Text Chunks
G.add_node("chunk1", label="Chunk 1", node_type="Chunk", text="The company shall...")
G.add_node("chunk2", label="Chunk 2", node_type="Chunk", text="Liability is limited to...")

# Connect them
G.add_edge("sec1", "chunk1", label="CONTAINS")
G.add_edge("sec1", "chunk2", label="CONTAINS")

# 2. Initialize Widget and populate from NetworkX
anyvis = AnyVisWidget(height=600)  # Set initial height
anyvis.from_networkx(G)

# You can toggle settings dynamically
anyvis.size_by_degree = True
anyvis.physics_config = {"solver": "forceAtlas2Based"}
anyvis.default_shape = "dot" # Default shape for all nodes without explicit 'shape'

# 3. Wrap with marimo for display
widget = mo.ui.anywidget(anyvis)
widget
```
