# anyvis

`anyvis` is a premium, interactive Knowledge Graph visualization widget for Jupyter and Marimo notebooks, powered by `anywidget` and `vis-network`.

It is specifically designed to handle complex hierarchical document structures and semantic relationships (like those found in GraphRAG or legal tech pipelines).

## Features
- **Seamless NetworkX Integration**: Convert `networkx` graphs into interactive widgets with a single method call (`from_networkx`).
- **Reactive Selection**: Click on any node to sync its ID back to Python via the `selected_node` traitlet.
- **Dynamic Physics & Sizing**: Change physics solvers or switch to **Hierarchical Layout** on the fly. Toggle `size_by_degree` to scale nodes by connection count.
- **Neighborhood Highlighting**: Hover over a node to focus on its 1st-degree neighbors while fading the rest of the graph.
- **Rich Metadata Tooltips**: Automatic generation of elegant HTML tooltips from all node/edge attributes in your NetworkX graph.
- **Customizable Styling**: Define `group_colors` for different node types and override `shape` (dot, box, diamond, etc.) globally or per node.
- **Modern UX**: Includes a "Fit View" button, vertical resizing, and native Dark Mode support.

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
from anyvis import AnyVisWidget

# 1. Create a graph using NetworkX
G = nx.DiGraph()
G.add_node("sec1", label="Article 4", node_type="SectionHeader", shape="box")
G.add_node("chunk1", label="Chunk 1", node_type="Chunk", text="The company shall...")
G.add_edge("sec1", "chunk1", label="CONTAINS")

# 2. Initialize Widget
anyvis = AnyVisWidget(
    height=500,
    group_colors={
        "SectionHeader": {"background": "#ff4d4d", "border": "#990000"},
        "Chunk": {"background": "#4d94ff", "border": "#003d99"},
    }
)
anyvis.from_networkx(G)

# 3. Use in Marimo (wrap to access .value['selected_node'])
widget = mo.ui.anywidget(anyvis)
widget

# React to selection in another cell
# print(widget.value['selected_node'])
```

## Advanced Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `selected_node` | `str` | `""` | ID of the currently selected node (read-only from Python) |
| `group_colors` | `dict` | `...` | Mapping of `node_type` to `{"background", "border"}` |
| `physics_config`| `dict` | `...` | vis-network physics settings (supports `hierarchical`) |
| `size_by_degree`| `bool` | `False` | Scale node size by degree |
| `default_shape` | `str` | `"dot"` | Fallback shape for nodes |
| `height` | `int` | `600` | Canvas height in pixels |
| `is_stabilizing`| `bool` | `True` | True while physics are calculating |
