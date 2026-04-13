# AGENTS.md

## What this is

`anyvis` is an `anywidget`-based interactive Knowledge Graph widget for Jupyter/Marimo notebooks. Python (traitlets + NetworkX adapter) ↔ JavaScript (vis-network via ESM CDN).

## Commands

Uses `uv` — do not use pip/poetry directly.

```bash
uv sync                          # install deps
PYTHONPATH=. uv run pytest      # run all tests
PYTHONPATH=. uv run pytest tests/test_widget.py::test_from_networkx  # single test
uv run marimo edit example.py    # visual verification
```

No separate lint/typecheck step is configured. Verify manually via tests.

## Architecture (two files that matter)

- `src/anyvis/widget.py` — Python side. Single class `AnyVisWidget(anywidget.AnyWidget)`. Defines traitlets, loads `_esm`/`_css` from sibling files via `pathlib.Path`. The `from_networkx(G)` method is the main data adapter.
- `src/anyvis/widget.js` — JS side. ES module, loads `vis-network` and `vis-data` from `esm.sh` CDN. Must export `render({ model, el })` and `export default { render }`.
- `src/anyvis/widget.css` — styles, all classes prefixed `anyvis-`.

`main.py` is a stub; `example.py` is the Marimo notebook for manual testing.

## Wire format (Python → JS)

- **Nodes**: `{id: str, label: str, node_type: str, shape: str|null, color: str|dict|null, metadata: {...}}`
- **Edges**: `{source: str, target: str, label: str, color: str|dict|null, metadata: {...}}`
  
Key rule: `from_networkx` casts all node IDs to `str` (avoids JS type coercion) and packs unrecognized attributes into `metadata`. The JS side maps `source` → `from` and `node_type` → `group` for vis-network.

## Conventions

- Python version: 3.14 (`.python-version`)
- Build system: hatchling (`pyproject.toml`)
- CSS classes: always prefixed with `anyvis-`
- Dark mode: `@media (prefers-color-scheme: dark)` in widget.css
- JS cleanup: `render()` must return a cleanup callback (`network.destroy()`) to prevent memory leaks on cell re-render
- In Marimo: wrap widget with `mo.ui.anywidget(widget)` to access `.value['selected_node']`
- Widget handles empty/None state gracefully (G=None → empty lists)
- Tests import from `anyvis.widget` directly, not from the package top-level