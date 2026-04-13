import anywidget
import traitlets
import pathlib
import networkx as nx


class AnyVisWidget(anywidget.AnyWidget):
    _esm = pathlib.Path(__file__).parent / "widget.js"
    _css = pathlib.Path(__file__).parent / "widget.css"

    nodes = traitlets.List(traitlets.Dict()).tag(sync=True)
    edges = traitlets.List(traitlets.Dict()).tag(sync=True)
    physics_config = traitlets.Dict(default_value={"solver": "forceAtlas2Based"}).tag(
        sync=True
    )
    size_by_degree = traitlets.Bool(False).tag(sync=True)

    # New visual traits
    default_shape = traitlets.Unicode("dot").tag(sync=True)
    height = traitlets.Int(600).tag(sync=True)

    # Selection and Status
    selected_node = traitlets.Unicode("").tag(sync=True)
    is_stabilizing = traitlets.Bool(True).tag(sync=True)

    # Dynamic styling
    group_colors = traitlets.Dict(
        default_value={
            "SectionHeader": {"background": "#ff9999", "border": "#cc0000"},
            "Chunk": {"background": "#99ccff", "border": "#0066cc"},
            "LegalEntity": {"background": "#99ff99", "border": "#00cc00"},
            "Default": {"background": "#cccccc", "border": "#888888"},
        }
    ).tag(sync=True)

    def from_networkx(self, G: nx.Graph):
        """
        Parses a NetworkX Graph and populates nodes and edges traitlets.
        Supports 'label', 'node_type', and 'shape' attributes.
        Everything else goes to 'metadata'.
        """
        if G is None:
            self.nodes = []
            self.edges = []
            return

        parsed_nodes = []
        for n, attr in G.nodes(data=True):
            node_data = {
                "id": str(n),
                "label": str(attr.get("label", n)),
                "node_type": str(attr.get("node_type", "Default")),
                "shape": attr.get("shape", None),
                "color": attr.get("color", None),
                "metadata": {
                    k: v
                    for k, v in attr.items()
                    if k not in ["label", "node_type", "shape", "color"]
                },
            }
            parsed_nodes.append(node_data)

        parsed_edges = []
        for u, v, attr in G.edges(data=True):
            edge_data = {
                "source": str(u),
                "target": str(v),
                "label": str(attr.get("label", "")),
                "color": attr.get("color", None),
                "metadata": {
                    k: v for k, v in attr.items() if k not in ["label", "color"]
                },
            }
            parsed_edges.append(edge_data)

        self.nodes = parsed_nodes
        self.edges = parsed_edges
