import marimo

__generated_with = "0.20.4"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import networkx as nx
    from src.anyvis.widget import AnyVisWidget

    return AnyVisWidget, mo, nx


@app.cell
def _(AnyVisWidget, mo, nx):
    # 1. Create a dummy GraphRAG network using NetworkX
    G = nx.Graph()

    # Add Section Header
    G.add_node("sec1", label="Article 4", node_type="SectionHeader", page=12)

    # Add Text Chunks
    G.add_node(
        "chunk1",
        label="Chunk 1",
        node_type="Chunk",
        text="The company shall...",
        tokens=150,
    )
    G.add_node(
        "chunk2",
        label="Chunk 2",
        node_type="Chunk",
        text="Liability is limited to...",
        tokens=200,
    )

    # Add Legal Entities
    G.add_node("ent1", label="ACME Corp", node_type="LegalEntity", entity_id="E-993")
    G.add_node("ent2", label="Liability", node_type="LegalEntity")

    # Connect them
    G.add_edge("sec1", "chunk1", label="CONTAINS")
    G.add_edge("sec1", "chunk2", label="CONTAINS")
    G.add_edge("chunk1", "ent1", label="MENTIONS", confidence=0.98)
    G.add_edge("chunk2", "ent2", label="MENTIONS", confidence=0.85)
    G.add_edge("ent1", "ent2", label="HAS_RELATION")

    # 2. Initialize Widget and populate from NetworkX
    anyvis = AnyVisWidget()
    anyvis.from_networkx(G)

    # Optional: configure physics or size_by_degree
    anyvis.size_by_degree = True
    anyvis.physics_config = {"solver": "forceAtlas2Based"}

    # 3. Wrap with marimo for display
    widget = mo.ui.anywidget(anyvis)
    widget
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
