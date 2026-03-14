import marimo

__generated_with = "0.20.4"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import networkx as nx
    from anyvis import AnyVisWidget

    return AnyVisWidget, mo, nx


@app.cell
def _(mo):
    mo.md("""
    # anyvis — Advanced Interactive Knowledge Graph

    A premium visualization widget for exploring **GraphRAG** pipelines,
    legal document structures, and any NetworkX graph — now with reactive selection
    and dynamic styling.
    """)
    return


@app.cell
def _(nx):
    # ── Rich GraphRAG Legal Document Graph ──────────────────────────────
    G_legal = nx.DiGraph()

    # Document root
    G_legal.add_node(
        "doc1",
        label="Contract #A-2024",
        node_type="SectionHeader",
        shape="box",
        page=1,
        summary="Master Services Agreement",
    )

    # Section headers
    for i in range(1, 5):
        sid = f"sec{i}"
        G_legal.add_node(
            sid,
            label=f"Article {i}",
            node_type="SectionHeader",
            shape="box",
            page=i * 2,
        )
        G_legal.add_edge("doc1", sid, label="HAS_SECTION")

    # Text chunks
    for i in range(1, 10):
        cid = f"chunk{i}"
        sec = f"sec{(i - 1) // 3 + 1}"
        G_legal.add_node(
            cid,
            label=f"Chunk {i}",
            node_type="Chunk",
            text=f"Legal text for chunk {i}...",
            tokens=100 + i,
        )
        G_legal.add_edge(sec, cid, label="CONTAINS")

    # Legal entities
    entities = [
        ("ent1", "ACME Corp", "Provider"),
        ("ent2", "GlobalTech", "Client"),
        ("ent3", "Liability", "Concept"),
    ]
    for eid, label, role in entities:
        G_legal.add_node(eid, label=label, node_type="LegalEntity", role=role)

    G_legal.add_edge("chunk1", "ent1", label="MENTIONS")
    G_legal.add_edge("chunk5", "ent3", label="MENTIONS")
    G_legal.add_edge("ent1", "ent2", label="CONTRACTS_WITH")
    return (G_legal,)


@app.cell
def _(mo):
    # ── Reactive Controls ───────────────────────────────────────────────
    solver_dropdown = mo.ui.dropdown(
        options=["forceAtlas2Based", "barnesHut", "repulsion"],
        value="forceAtlas2Based",
        label="Physics Solver",
    )
    layout_mode = mo.ui.dropdown(
        options=["Organic", "Hierarchical (UD)", "Hierarchical (LR)"],
        value="Organic",
        label="Layout Mode",
    )
    height_slider = mo.ui.slider(start=300, stop=800, value=500, label="Height")

    mo.hstack([solver_dropdown, layout_mode, height_slider], justify="start")
    return height_slider, layout_mode, solver_dropdown


@app.cell
def _(AnyVisWidget, G_legal, height_slider, layout_mode, mo, solver_dropdown):
    # Config based on controls
    physics = {"solver": solver_dropdown.value}
    if "Hierarchical" in layout_mode.value:
        direction = "UD" if "UD" in layout_mode.value else "LR"
        physics["hierarchical"] = {
            "enabled": True,
            "direction": direction,
            "sortMethod": "directed",
        }

    # Create widget
    anyvis = AnyVisWidget(
        height=height_slider.value,
        physics_config=physics,
        group_colors={
            "SectionHeader": {"background": "#ff4d4d", "border": "#990000"},
            "Chunk": {"background": "#4d94ff", "border": "#003d99"},
            "LegalEntity": {"background": "#5cd65c", "border": "#1f7a1f"},
        },
    )
    anyvis.from_networkx(G_legal)

    # Wrap in mo.ui.anywidget to get the .value (selected_node)
    widget = mo.ui.anywidget(anyvis)

    mo.vstack(
        [widget, mo.md(f"**Selection:** {widget.value['selected_node'] or 'None'}")]
    )
    return (widget,)


@app.cell
def _(G_legal, mo, widget):
    # Reactive detail view
    selected = widget.value["selected_node"]
    if selected and selected in G_legal.nodes:
        node_data = G_legal.nodes[selected]
        res = mo.vstack(
            [
                mo.md(f"### Details: {node_data.get('label', selected)}"),
                mo.md(f"**Type:** {node_data.get('node_type', 'N/A')}"),
                (
                    mo.table([node_data.get("metadata", {})])
                    if node_data.get("metadata")
                    else mo.md("_No metadata_")
                ),
            ]
        )
    else:
        res = mo.md("_Select a node in the graph to see details here_")

    mo.callout(res, kind="info")
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
