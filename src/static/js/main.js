let cy;
let tooltip;
let tooltipSticky = false;
let tooltipNodeId = null;

document.addEventListener('DOMContentLoaded', async () => {
    const response = await fetch('/api/graph');
    const data = await response.json();

    createTooltipElement();

    cy = cytoscape({
        container: document.getElementById('cy'),
        elements: data.elements,
        style: [
            {
                selector: 'node',
                style: {
                    'shape': 'roundrectangle',
                    'background-color': '#555',
                    'label': 'data(label)',
                    'text-wrap': 'wrap',
                    'text-max-width': 140,
                    'text-valign': 'center',
                    'text-halign': 'center',
                    'font-size': 11,
                    'color': '#fff',
                    'text-outline-color': '#333',
                    'text-outline-width': 1,
                    'padding': '8px',
                    'border-width': 2,
                    'border-color': '#ccc',
                    'width': 'label',
                    'height': 'label'
                }
            },
            {
                selector: 'edge',
                style: {
                    'line-color': '#ccc',
                    'width': 2,
                    'opacity': 0.6
                }
            },
            { selector: 'node.distance-0', style: {'background-color': '#e74c3c','border-color': '#c0392b','z-index': 100} },
            { selector: 'node.distance-1', style: {'background-color': '#27ae60','border-color': '#229954'} },
            { selector: 'node.distance-2', style: {'background-color': '#f39c12','border-color': '#d68910'} },
            { selector: 'node.distance-3', style: {'background-color': '#3498db','border-color': '#2980b9'} },
            { selector: 'node.dimmed', style: {'background-color': '#bdc3c7','opacity': 0.25} },
            { selector: 'edge.dimmed', style: {'opacity': 0.1} }
        ],
        layout: {
            name: 'cose',
            animate: true,
            padding: 30,
            nodeRepulsion: 4500,
            idealEdgeLength: 120
        }
    });

    cy.on('mouseover', 'node', (evt) => {
        if (tooltipSticky) return;
        showTooltipForNode(evt.target, evt);
    });

    cy.on('mouseout', 'node', (evt) => {
        if (tooltipSticky) return;
        hideTooltip();
    });

    cy.on('tap', 'node', async (evt) => {
        const node = evt.target;
        tooltipSticky = true;
        tooltipNodeId = node.id();
        showTooltipForNode(node, evt, true);
        await highlightNeighborhood(node.id());
    });

    cy.on('tap', (evt) => {
        if (evt.target === cy) {
            tooltipSticky = false;
            tooltipNodeId = null;
            hideTooltip();
            resetHighlight();
        }
    });

    document.getElementById('reset-btn').addEventListener('click', () => {
        tooltipSticky = false;
        tooltipNodeId = null;
        hideTooltip();
        resetHighlight();
    });

    window.addEventListener('resize', () => {
        if (tooltipSticky && tooltipNodeId) {
            const node = cy.getElementById(tooltipNodeId);
            if (node && node.length) positionTooltipAtNode(node);
        }
    });
});

function createTooltipElement() {
    tooltip = document.createElement('div');
    tooltip.id = 'node-tooltip';
    tooltip.style.position = 'absolute';
    tooltip.style.pointerEvents = 'auto';
    tooltip.style.display = 'none';
    tooltip.style.zIndex = 9999;
    tooltip.style.minWidth = '120px';
    tooltip.style.maxWidth = '360px';
    tooltip.style.padding = '8px';
    tooltip.style.borderRadius = '6px';
    tooltip.style.background = 'rgba(0,0,0,0.85)';
    tooltip.style.color = 'white';
    tooltip.style.fontSize = '12px';
    tooltip.style.boxShadow = '0 2px 10px rgba(0,0,0,0.4)';
    tooltip.style.whiteSpace = 'normal';
    tooltip.style.lineHeight = '1.2';
    document.body.appendChild(tooltip);
}

function showTooltipForNode(node, evt = null, sticky = false) {
    const info = getNodeInfo(node);
    tooltip.innerHTML = info;
    tooltip.style.display = 'block';
    tooltip.style.opacity = '1';

    if (evt && evt.originalEvent) {
        const ex = evt.originalEvent.clientX;
        const ey = evt.originalEvent.clientY;
        const offset = 12;
        positionTooltipAt(ex + offset, ey + offset);
    } else {
        positionTooltipAtNode(node);
    }

    if (!sticky) tooltipSticky = false;
}

function positionTooltipAt(x, y) {
    const margin = 8;
    const tw = tooltip.offsetWidth;
    const th = tooltip.offsetHeight;
    const vw = window.innerWidth;
    const vh = window.innerHeight;

    let left = x + margin;
    let top = y + margin;
    if (left + tw + margin > vw) left = x - tw - margin;
    if (top + th + margin > vh) top = y - th - margin;
    tooltip.style.left = `${Math.max(4, left)}px`;
    tooltip.style.top = `${Math.max(4, top)}px`;
}

function positionTooltipAtNode(node) {
    const pos = node.renderedPosition();
    const containerRect = cy.container().getBoundingClientRect();
    const x = containerRect.left + pos.x;
    const y = containerRect.top + pos.y;
    positionTooltipAt(x, y);
}

function hideTooltip() {
    if (!tooltip) return;
    tooltip.style.display = 'none';
    tooltip.innerHTML = '';
}

function getNodeInfo(node) {
    const id = node.id();
    const label = node.data('label') || id;
    const degree = node.degree();
    const neighbors = node.neighborhood('node').map(n => n.data('label') || n.id());
    const neighborList = neighbors.slice(0, 8).map(n => `<li>${escapeHtml(n)}</li>`).join('');
    const more = neighbors.length > 8 ? `<li>...and ${neighbors.length - 8} more</li>` : '';
    return `
        <div style="font-weight:600;margin-bottom:6px;">${escapeHtml(label)}</div>
        <div style="font-size:11px;color:#ddd;margin-bottom:6px;">ID: ${escapeHtml(id)}</div>
        <div style="font-size:11px;color:#ddd;margin-bottom:6px;">Degree: ${degree}</div>
        <div style="font-size:12px;color:#eee;"><strong>Neighbors:</strong></div>
        <ul style="margin:6px 0 0 16px;padding:0;color:#eee;">${neighborList}${more}</ul>
    `;
}

function escapeHtml(s) {
    if (!s) return '';
    return String(s).replace(/[&<>"']/g, function (m) {
        return ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[m];
    });
}



async function highlightNeighborhood(nodeId) {
    const response = await fetch(`/api/neighborhood/${encodeURIComponent(nodeId)}`);
    const data = await response.json();
    const neighborhood = data.neighborhood;

    cy.elements().removeClass('distance-0 distance-1 distance-2 distance-3 dimmed');

    const neighborhoodSet = new Set(Object.keys(neighborhood));

    cy.nodes().forEach((node) => {
        const id = node.id();
        if (neighborhoodSet.has(id)) {
            node.addClass(`distance-${neighborhood[id]}`);
        } else {
            node.addClass('dimmed');
        }
    });

    cy.edges().forEach((edge) => {
        const source = edge.source().id();
        const target = edge.target().id();
        if (!neighborhoodSet.has(source) || !neighborhoodSet.has(target)) {
            edge.addClass('dimmed');
        }
    });

    updateInfoPanel(nodeId, neighborhood);
}

function updateInfoPanel(nodeId, neighborhood) {
    const infoDiv = document.getElementById('selected-info');
    const distances = [0, 1, 2, 3];
    let html = `<h4>${nodeId}</h4>`;

    distances.forEach((d) => {
        const nodes = Object.entries(neighborhood)
            .filter(([_, dist]) => dist === d)
            .map(([node, _]) => node);

        if (nodes.length > 0) {
            const distLabel = d === 0 ? 'Selected' : `${d} hop${d > 1 ? 's' : ''} away`;
            html += `<p><strong>${distLabel}:</strong> ${nodes.length} node${nodes.length > 1 ? 's' : ''}</p>`;
            html += '<ul>';
            nodes.slice(0, 8).forEach((n) => {
                html += `<li>${n}</li>`;
            });
            if (nodes.length > 8) {
                html += `<li>... and ${nodes.length - 8} more</li>`;
            }
            html += '</ul>';
        }
    });

    infoDiv.innerHTML = html;
}

function resetHighlight() {
    cy.elements().removeClass('distance-0 distance-1 distance-2 distance-3 dimmed');
    document.getElementById('selected-info').innerHTML = '';
}