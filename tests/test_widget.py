
import networkx as nx

from anyvis import AnyVisWidget, __version__


def test_version():
    assert isinstance(__version__, str)


def test_import_from_package():
    from anyvis import AnyVisWidget as AW

    assert AW is AnyVisWidget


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
    assert widget.group_colors == {}


def test_from_networkx_validation():
    widget = AnyVisWidget()
    widget.from_networkx(None)
    assert widget.nodes == []
    assert widget.edges == []


def test_from_networkx():
    G = nx.Graph()
    G.add_node(1, label="Node 1", node_type="Chunk", text="Some content")
    G.add_node(2, label="Node 2", node_type="LegalEntity", shape="box")
    G.add_edge(1, 2, label="REFERENCES", weight=0.5)

    widget = AnyVisWidget()
    widget.from_networkx(G)

    assert len(widget.nodes) == 2

    node1 = next(n for n in widget.nodes if n["id"] == "1")
    assert node1["label"] == "Node 1"
    assert node1["node_type"] == "Chunk"
    assert node1["shape"] is None
    assert node1["metadata"] == {"text": "Some content"}

    node2 = next(n for n in widget.nodes if n["id"] == "2")
    assert node2["label"] == "Node 2"
    assert node2["node_type"] == "LegalEntity"
    assert node2["shape"] == "box"
    assert node2["metadata"] == {}

    assert len(widget.edges) == 1
    edge = widget.edges[0]
    assert set([edge["source"], edge["target"]]) == {"1", "2"}
    assert edge["label"] == "REFERENCES"
    assert edge["metadata"] == {"weight": 0.5}


def test_node_color_string():
    G = nx.Graph()
    G.add_node("a", label="A", node_type="Chunk", color="#ff0000")
    widget = AnyVisWidget()
    widget.from_networkx(G)
    node = widget.nodes[0]
    assert node["color"] == "#ff0000"
    assert "color" not in node["metadata"]


def test_node_color_dict():
    G = nx.Graph()
    G.add_node(
        "a",
        label="A",
        node_type="Chunk",
        color={"background": "#ff0000", "border": "#990000"},
    )
    widget = AnyVisWidget()
    widget.from_networkx(G)
    node = widget.nodes[0]
    assert node["color"] == {"background": "#ff0000", "border": "#990000"}
    assert "color" not in node["metadata"]


def test_edge_color():
    G = nx.Graph()
    G.add_node(1, label="N1")
    G.add_node(2, label="N2")
    G.add_edge(1, 2, label="E", color="#00ff00")
    widget = AnyVisWidget()
    widget.from_networkx(G)
    edge = widget.edges[0]
    assert edge["color"] == "#00ff00"
    assert "color" not in edge["metadata"]


def test_no_color_stays_out_of_metadata():
    G = nx.Graph()
    G.add_node("a", label="A", text="hello")
    widget = AnyVisWidget()
    widget.from_networkx(G)
    node = widget.nodes[0]
    assert node["color"] is None
    assert "color" not in node["metadata"]
    assert node["metadata"] == {"text": "hello"}
