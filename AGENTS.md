# AGENTS.md

## What this is

`anyvis` is an `anywidget`-based interactive Knowledge Graph widget for Marimo notebooks. Python (traitlets + NetworkX adapter) ↔ JavaScript (vis-network via ESM CDN). Not targeted at Jupyter.

## Commands

Uses `uv` — do not use pip/poetry directly.

```bash
uv sync                                    # install deps
PYTHONPATH=. uv run pytest                # run all tests
PYTHONPATH=. uv run pytest tests/test_widget.py::test_from_networkx  # single test
uv run ruff check src/ tests/             # lint
uv run marimo edit example.py             # visual verification
```

## Architecture

```
src/anyvis/
├── __init__.py          # exports AnyVisWidget + __version__
├── widget.py            # AnyVisWidget class, traitlets, from_networkx()
└── static/
    ├── widget.js        # ES module: render({ model, el }), vis-network CDN
    └── widget.css       # all classes prefixed anyvis-
```

`static/` follows the anywidget convention — JS/CSS are loaded via `pathlib.Path(__file__).parent / "static" / "widget.js"`. No build step; imports come from `esm.sh` CDN.

`example.py` is the Marimo notebook for manual testing.

## Wire format (Python → JS)

- **Nodes**: `{id: str, label: str, node_type: str, shape: str|null, color: str|dict|null, metadata: {...}}`
- **Edges**: `{source: str, target: str, label: str, color: str|dict|null, metadata: {...}}`
  
Key rules:
- `from_networkx` casts all node IDs to `str` (avoids JS type coercion) and packs unrecognized attributes into `metadata`
- JS maps `source` → `from` and `node_type` → `group` for vis-network
- `color: null` is deleted on JS side so group colors remain the fallback
- `group_colors` defaults to `{}` — the user must supply colors per node type; no domain-specific defaults

## Conventions

- Python: 3.14 (`.python-version`), build system: hatchling
- CSS classes: always prefixed `anyvis-`
- Dark mode: `@media (prefers-color-scheme: dark)` in widget.css
- JS cleanup: `render()` must return `() => network.destroy()` to prevent memory leaks
- In Marimo: wrap with `mo.ui.anywidget(widget)` to access `.value['selected_node']`
- Widget handles empty/None state gracefully (G=None → empty lists)
- Tests import from `anyvis` package (not `anyvis.widget` directly)