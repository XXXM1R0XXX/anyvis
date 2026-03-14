import pytest
import networkx as nx
from anyvis.widget import AnyVisWidget


def test_anyvis_widget_initialization():
    widget = AnyVisWidget()
    assert widget.nodes == []
    assert widget.edges == []
    assert widget.physics_config == {"solver": "forceAtlas2Based"}
    assert widget.size_by_degree is False
    assert widget.default_shape == "dot"
    assert widget.height == 600
    assert widget.selected_node == ""
    assert widget.is_stabilizing is True
    assert "SectionHeader" in widget.group_colors


def test_from_networkx_validation():
    widget = AnyVisWidget()
    widget.from_networkx(None)
    assert widget.nodes == []
    assert widget.edges == []


def test_from_networkx():
    G = nx.Graph()
    G.add_node(1, label="Node 1", node_type="Chunk", text="Some content")
    # This node has a specific shape defined
    G.add_node(2, label="Node 2", node_type="LegalEntity", shape="box")
    G.add_edge(1, 2, label="REFERENCES", weight=0.5)

    widget = AnyVisWidget()
    widget.from_networkx(G)

    # Check nodes
    assert len(widget.nodes) == 2

    node1 = next(n for n in widget.nodes if n["id"] == "1")
    assert node1["label"] == "Node 1"
    assert node1["node_type"] == "Chunk"
    assert node1["shape"] is None  # Falls back to default_shape in JS
    assert node1["metadata"] == {"text": "Some content"}

    node2 = next(n for n in widget.nodes if n["id"] == "2")
    assert node2["label"] == "Node 2"
    assert node2["node_type"] == "LegalEntity"
    assert node2["shape"] == "box"
    assert node2["metadata"] == {}

    # Check edges
    assert len(widget.edges) == 1
    edge = widget.edges[0]
    # In NetworkX undirected graphs, source/target order isn't strictly guaranteed
    assert set([edge["source"], edge["target"]]) == {"1", "2"}
    assert edge["label"] == "REFERENCES"
    assert edge["metadata"] == {"weight": 0.5}
