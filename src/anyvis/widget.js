import { Network } from "https://esm.sh/vis-network@9.1.9/standalone/esm/vis-network.min.js";
import { DataSet } from "https://esm.sh/vis-data@7.1.9/standalone/esm/vis-data.min.js";

export function render({ model, el }) {
    const container = document.createElement("div");
    container.classList.add("anyvis-container");
    container.style.height = `${model.get("height")}px`;
    
    const networkDiv = document.createElement("div");
    networkDiv.classList.add("anyvis-network");

    const tooltip = document.createElement("div");
    tooltip.classList.add("anyvis-tooltip");
    tooltip.style.display = "none";

    const loadingOverlay = document.createElement("div");
    loadingOverlay.classList.add("anyvis-loading-overlay");
    loadingOverlay.innerHTML = ``;
    
    const fitButton = document.createElement("button");
    fitButton.classList.add("anyvis-fit-button");
    fitButton.innerHTML = "Fit View";
    fitButton.onclick = () => network && network.fit();

    container.appendChild(networkDiv);
    container.appendChild(tooltip);
    container.appendChild(loadingOverlay);
    container.appendChild(fitButton);
    el.appendChild(container);

    const nodesData = new DataSet();
    const edgesData = new DataSet();
    let network = null;

    let mouseX = 0;
    let mouseY = 0;
    container.addEventListener('mousemove', (e) => {
        const rect = container.getBoundingClientRect();
        mouseX = e.clientX - rect.left;
        mouseY = e.clientY - rect.top;
        if (tooltip.style.display === 'block') updateTooltipPosition();
    });

    function formatEdges(pythonEdges) {
        return pythonEdges.map((e, index) => {
            const edge = {
                ...e,
                id: e.id || `edge-${e.source}-${e.target}-${index}`,
                from: e.source,
                to: e.target,
                label: e.label || undefined,
            };
            if (!edge.color) delete edge.color;
            return edge;
        });
    }

    function formatNodes(pythonNodes, pythonEdges, sizeByDegree, defaultShape) {
        const degrees = {};
        if (sizeByDegree) {
            pythonNodes.forEach(n => degrees[n.id] = 0);
            pythonEdges.forEach(e => {
                if (degrees[e.source] !== undefined) degrees[e.source]++;
                if (degrees[e.target] !== undefined) degrees[e.target]++;
            });
        }

        return pythonNodes.map(n => {
            const node = {
                ...n,
                group: n.node_type,
                label: n.label || n.id,
                shape: n.shape || defaultShape
            };
            if (!node.color) delete node.color;
            if (sizeByDegree) {
                node.value = degrees[n.id] || 1;
            } else {
                delete node.value;
            }
            return node;
        });
    }

    function initNetwork() {
        if (network) network.destroy();

        const pNodes = model.get("nodes") || [];
        const pEdges = model.get("edges") || [];
        const sizeByDegree = model.get("size_by_degree");
        const defaultShape = model.get("default_shape");

        nodesData.clear();
        edgesData.clear();
        nodesData.add(formatNodes(pNodes, pEdges, sizeByDegree, defaultShape));
        edgesData.add(formatEdges(pEdges));

        const isDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
        const groupColors = model.get("group_colors") || {};
        const groups = {};
        for (const [name, color] of Object.entries(groupColors)) {
            groups[name] = { color: color };
        }

        const options = {
            nodes: {
                scaling: { min: 10, max: 50 },
                font: { size: 14, color: isDark ? "#eee" : "#333", strokeWidth: isDark ? 0 : 2, strokeColor: isDark ? "transparent" : "#fff" }
            },
            edges: {
                arrows: "to",
                color: { inherit: false, color: isDark ? "#888" : "#aaa" },
                smooth: { type: "continuous" }
            },
            physics: model.get("physics_config") || { solver: "forceAtlas2Based" },
            interaction: {
                hover: true,
                tooltipDelay: 200,
                zoomView: true,
                dragView: true,
                dragNodes: true
            },
            groups: groups
        };

        network = new Network(networkDiv, { nodes: nodesData, edges: edgesData }, options);

        network.on("startStabilizing", () => {
            model.set("is_stabilizing", true);
            model.save_changes();
            loadingOverlay.style.display = "flex";
        });

        network.on("stabilized", () => {
            model.set("is_stabilizing", false);
            model.save_changes();
            loadingOverlay.style.display = "none";
        });

        network.on("selectNode", (params) => {
            if (params.nodes.length > 0) {
                model.set("selected_node", params.nodes[0]);
            } else {
                model.set("selected_node", "");
            }
            model.save_changes();
        });

        network.on("deselectNode", () => {
            model.set("selected_node", "");
            model.save_changes();
        });

        network.on("hoverNode", function (params) {
            const nodeId = params.node;
            const connectedEdges = network.getConnectedEdges(nodeId);
            const connectedNodes = network.getConnectedNodes(nodeId);
            
            nodesData.update(nodesData.get().map(n => ({
                id: n.id, 
                color: { opacity: (n.id === nodeId || connectedNodes.includes(n.id)) ? 1 : 0.15 }
            })));

            edgesData.update(edgesData.get().map(e => ({
                id: e.id, 
                color: { opacity: connectedEdges.includes(e.id) ? 1 : 0.15 }
            })));
            
            showTooltip(nodesData.get(nodeId), 'node');
        });

        network.on("blurNode", function () {
            nodesData.update(nodesData.get().map(n => ({ id: n.id, color: null })));
            edgesData.update(edgesData.get().map(e => ({ id: e.id, color: null })));
            hideTooltip();
        });

        network.on("hoverEdge", (params) => showTooltip(edgesData.get(params.edge), 'edge'));
        network.on("blurEdge", hideTooltip);
        network.on("dragStart", hideTooltip);
        network.on("zoom", hideTooltip);
    }

    function showTooltip(itemInfo, type) {
        if (!itemInfo) return;
        let html = '';
        if (type === 'node') {
            html += `<strong>ID:</strong> ${itemInfo.id}<br/>`;
            html += `<strong>Type:</strong> ${itemInfo.group || 'Default'}<br/>`;
            html += `<strong>Shape:</strong> ${itemInfo.shape || model.get("default_shape")}<br/>`;
        } else if (type === 'edge') {
            html += `<strong>Edge:</strong> ${itemInfo.label || 'unnamed'}<br/>`;
        }

        if (itemInfo.metadata && Object.keys(itemInfo.metadata).length > 0) {
            html += `<div class="metadata">`;
            for (const [key, value] of Object.entries(itemInfo.metadata)) {
                html += `<em>${key}:</em> ${value}<br/>`;
            }
            html += `</div>`;
        }

        tooltip.innerHTML = html;
        tooltip.style.display = 'block';
        updateTooltipPosition();
    }

    function updateTooltipPosition() {
        const rect = container.getBoundingClientRect();
        let left = mouseX + 15;
        let top = mouseY + 15;
        if (left + tooltip.offsetWidth > rect.width) left = mouseX - tooltip.offsetWidth - 15;
        if (top + tooltip.offsetHeight > rect.height) top = mouseY - tooltip.offsetHeight - 15;
        tooltip.style.left = `${left}px`;
        tooltip.style.top = `${top}px`;
    }

    function hideTooltip() { tooltip.style.display = 'none'; }

    initNetwork();

    const updateNodes = () => {
        const pNodes = model.get("nodes") || [];
        const pEdges = model.get("edges") || [];
        const sizeByDegree = model.get("size_by_degree");
        const defaultShape = model.get("default_shape");
        
        const formatted = formatNodes(pNodes, pEdges, sizeByDegree, defaultShape);
        const currentIds = new Set(formatted.map(n => n.id));
        const idsToRemove = nodesData.getIds().filter(id => !currentIds.has(id));
        
        nodesData.remove(idsToRemove);
        nodesData.update(formatted);
    };

    const updateEdges = () => {
        const pEdges = model.get("edges") || [];
        const formatted = formatEdges(pEdges);
        const currentIds = new Set(formatted.map(e => e.id));
        const idsToRemove = edgesData.getIds().filter(id => !currentIds.has(id));
        
        edgesData.remove(idsToRemove);
        edgesData.update(formatted);
        
        if (model.get("size_by_degree")) {
            updateNodes();
        }
    };

    model.on("change:nodes", updateNodes);
    model.on("change:edges", updateEdges);
    model.on("change:default_shape", updateNodes);
    model.on("change:size_by_degree", updateNodes);

    model.on("change:physics_config", () => {
        if (network) network.setOptions({ physics: model.get("physics_config") });
    });
    
    model.on("change:height", () => {
        container.style.height = `${model.get("height")}px`;
    });

    model.on("change:group_colors", () => {
        if (network) {
            const groupColors = model.get("group_colors") || {};
            const groups = {};
            for (const [name, color] of Object.entries(groupColors)) {
                groups[name] = { color: color };
            }
            network.setOptions({ groups: groups });
        }
    });

    return () => {
        if (network) {
            network.destroy();
            network = null;
        }
    };
}

export default { render };
