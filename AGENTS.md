# Agentic Guidelines (`AGENTS.md`)

Welcome, autonomous agent! This document outlines the core architecture, coding standards, and essential commands for the `anyvis` repository. You must adhere strictly to these guidelines when operating within this codebase.

## 1. Project Overview

`anyvis` is a premium, interactive Knowledge Graph visualization widget designed for Jupyter and Marimo notebooks. It integrates Python (`anywidget`, `traitlets`, `networkx`) with a Vanilla JS frontend (`vis-network` loaded via ESM). 

### Key Characteristics
*   **Target Environment:** Primarily built for reactive Marimo notebooks.
*   **Architecture:** Separation of concerns. Python handles data processing (`NetworkX` adapter) and state synchronization (`Traitlets`). JavaScript handles rendering (`vis-network`), interactions (hover effects, tooltips), and DOM manipulation.
*   **Domain:** Optimized for complex, hierarchical structures (e.g., GraphRAG, Legal Entities, Document Chunks).

## 2. Essential Commands

We use `uv` as the primary project and dependency manager. **Do not use `pip` or `poetry` directly unless specifically instructed.**

### Installation & Environment
*   **Initialize/Sync Environment:** `uv sync` (Installs all dependencies from `pyproject.toml`).
*   **Add Dependency:** `uv add <package>` (or `uv add --dev <package>` for dev dependencies).

### Testing
We use `pytest`. All tests must pass before completing a task.
*   **Run all tests:** 
    ```bash
    PYTHONPATH=. uv run pytest
    ```
*   **Run a specific test file:** 
    ```bash
    PYTHONPATH=. uv run pytest tests/test_widget.py
    ```
*   **Run a specific test function:** 
    ```bash
    PYTHONPATH=. uv run pytest tests/test_widget.py::test_from_networkx
    ```

### Running the Example (Marimo)
To visually verify changes, use the provided Marimo notebook:
```bash
uv run marimo edit example.py
```

## 3. Code Style & Architecture Guidelines

### 3.1 Python Backend (`src/anyvis/`)
*   **Dependencies:** Prefer built-in libraries (`pathlib`, etc.) where possible. Rely on `anywidget`, `traitlets`, and `networkx` for core widget functionality.
*   **Typing:** Use type hints for all public methods (e.g., `def from_networkx(self, G: nx.Graph):`).
*   **Traitlets:** 
    *   Always use `.tag(sync=True)` for variables that need to be passed to the frontend.
    *   Prefer strong typing in traitlets (e.g., `traitlets.List(traitlets.Dict())`, `traitlets.Int()`).
*   **Methodology:** The backend should focus on data preparation. The `from_networkx` method is the primary adapter; it must handle arbitrary attributes gracefully by packing unknown attributes into the `metadata` dictionary to avoid breaking the frontend schema. Node IDs must be cast to `str` to avoid JS type coercion issues.

### 3.2 Frontend (`src/anyvis/widget.js` & `widget.css`)
*   **Vanilla JS over Frameworks:** Do not introduce React, Vue, or Svelte. Use pure, modern ES6+ JavaScript.
*   **Imports:** Load external libraries (like `vis-network` and `vis-data`) exclusively via ESM CDNs (e.g., `esm.sh`) directly in the `widget.js` file. Do not bundle them.
*   **Anywidget Pattern:** 
    *   Always define the `export function render({ model, el }) { ... }`.
    *   Always `export default { render };` at the end of the file.
*   **State Management (Traitlets):**
    *   Subscribe to changes using `model.on("change:trait_name", callback)`.
    *   Read state using `model.get("trait_name")`.
    *   Update state (if necessary) using `model.set("trait_name", value)` followed by `model.save_changes()`.
*   **DOM & CSS:**
    *   Prefix all CSS classes with `anyvis-` to avoid global namespace pollution in the notebook environment.
    *   The widget container must support dynamic resizing (`resize: vertical` in CSS) and respect the `height` traitlet.
    *   Ensure proper cleanup: the `render` function must return a cleanup callback (e.g., `return () => { if (network) network.destroy(); };`) to prevent memory leaks when cells re-render.
*   **Styling (Dark Mode):** Always provide native dark mode support using the `@media (prefers-color-scheme: dark)` CSS media query. Colors should be legible in both modes.

### 3.3 Graph Data Structure expectations
When passing data between Python and JS, adhere to this structure:
*   **Nodes:** `[{id: "str", label: "str", group/node_type: "str", shape: "str|null", metadata: {...}}]`
*   **Edges:** `[{source/from: "str", target/to: "str", label: "str", metadata: {...}}]`

## 4. Workflows & Proactiveness

*   **Marimo First:** Remember that this widget operates inside a notebook. Cell execution order matters. Ensure the widget handles empty states gracefully if data hasn't been passed yet.
*   **Simplicity:** Dumber is better. Prefer obvious, top-to-bottom readable code over clever abstractions.
*   **Verification:** After writing code, *always* run the tests using the command provided above. If tests fail, fix them before presenting the solution to the user.
*   **Absolute Paths:** When reading or writing files, construct full absolute paths using the project root.