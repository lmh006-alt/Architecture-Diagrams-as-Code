from __future__ import annotations

import base64
import json

from dataclasses import asdict
from pathlib import Path

import diagrams

from diagrams.aws.network import (
    VPC,
    PublicSubnet,
    PrivateSubnet,
    InternetGateway,
    RouteTable,
    ALB,
)

from diagrams.aws.compute import EC2, Lambda
from diagrams.aws.database import RDS
from diagrams.aws.storage import S3
from diagrams.aws.general import General

from ..core.models import ArchitectureGraph

from .hierarchy import HierarchyBuilder
from .layout import LayoutEngine
from .edge_projection import EdgeProjection, EDGE_STYLES
from .edge_router import EdgeRouter


# ============================================================
# AWS icon mapping
# ============================================================

ICON_MAPPING = {
    "vpc": VPC,
    "subnet": PrivateSubnet,
    "public_subnet": PublicSubnet,
    "private_subnet": PrivateSubnet,
    "unknown_subnet": General,
    "internet_gateway": InternetGateway,
    "route_table": RouteTable,
    "ec2": EC2,
    "alb": ALB,
    "rds": RDS,
    "lambda": Lambda,
    "s3": S3,
    "az": General,
    "region": General,
    "other": General,
}


# ============================================================
# HTML renderer
# ============================================================

class HTMLRenderer:

    def __init__(
        self,
        graph: ArchitectureGraph,
        output_dir: str = "output",
    ) -> None:

        self.graph = graph

        self.output_dir = Path(output_dir)

        self.output_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.hierarchy = HierarchyBuilder(
            graph
        ).build()

        self.layout_engine = LayoutEngine(
            self.hierarchy
        )

        self.projection_engine = EdgeProjection(
            self.hierarchy
        )

        self.router = EdgeRouter()

    # ========================================================
    # Embed AWS icons into HTML
    # ========================================================

    def _load_icons(self) -> dict[str, str]:

        icons = {}

        for resource_type, icon in ICON_MAPPING.items():

            icon_path = (
                Path(diagrams.__file__).parent.parent
                / icon._icon_dir
                / icon._icon
            )

            if not icon_path.is_file():
                continue

            encoded = base64.b64encode(
                icon_path.read_bytes()
            ).decode("ascii")

            icons[resource_type] = (
                f"data:image/png;base64,{encoded}"
            )

        return icons

    # ========================================================
    # Serialize hierarchy
    # ========================================================

    def _serialize_hierarchy(self) -> dict:

        result = {}

        for node_id, node in self.hierarchy.nodes.items():

            icon_type = node.type

            if node.type == "subnet":

                icon_type = (
                    self.layout_engine.classify_subnet(
                        node
                    )
                )

            result[node_id] = {
                "id": node.id,
                "name": node.name,
                "type": node.type,
                "icon_type": icon_type,
                "parent_id": node.parent_id,
                "children": node.children,
                "expandable": node.expandable,
                "resource_count": (
                    self.hierarchy.count_resources(
                        node_id
                    )
                ),
                "resource": (
                    asdict(node.resource)
                    if node.resource is not None
                    else None
                ),
            }

        return result

    # ========================================================
    # Serialize projected edges
    # ========================================================

    @staticmethod
    def _serialize_edge(edge) -> dict:

        return {
            "id": edge.id,
            "source_id": edge.source_id,
            "target_id": edge.target_id,
            "type": edge.relationship_type,
            "color": edge.color,
            "line_style": edge.line_style,
            "count": edge.count,
            "count_label": edge.count_label,
            "label": edge.relationship_label,
            "external": edge.is_external,
            "original_relationships": [
                asdict(relationship)
                for relationship
                in edge.original_relationships
            ],
        }

    # ========================================================
    # Prepare architecture data
    # ========================================================

    def _build_data(self) -> dict:

        layouts = self.layout_engine.build_all()

        projections = (
            self.projection_engine.project_all(
                layouts
            )
        )

        routing_results = self.router.route_all(
            layouts,
            projections,
        )

        scopes = {}

        warnings = list(
            self.hierarchy.warnings
        )

        for scope_id, layout in layouts.items():

            projection = projections[scope_id]

            routing = routing_results[scope_id]

            routes = []

            for route in routing.routes:

                route_data = self._serialize_edge(
                    route.edge
                )

                route_data.update({
                    "points": [
                        asdict(point)
                        for point in route.points
                    ],
                    "label_position": (
                        asdict(route.label_position)
                        if route.label_position
                        else None
                    ),
                    "bends": route.bend_count,
                    "length": route.length,
                    "cost": route.cost,
                })

                routes.append(route_data)

            references = {}

            for ref_id, reference in (
                projection.external_references.items()
            ):

                bounds = routing.reference_bounds.get(
                    ref_id
                )

                if bounds is None:
                    continue

                references[ref_id] = {
                    "id": reference.id,
                    "name": reference.name,
                    "type": reference.type,
                    "is_group": reference.is_group,
                    "member_ids": reference.member_ids,
                    "bounds": asdict(bounds),
                }

            scope_warnings = (
                projection.warnings
                + routing.warnings
            )

            warnings.extend(scope_warnings)

            scopes[scope_id] = {
                "id": scope_id,
                "name": layout.scope_name,
                "type": layout.scope_type,
                "width": layout.width,
                "height": layout.height,
                "sections": [
                    asdict(section)
                    for section in layout.sections
                ],
                "nodes": {
                    node_id: asdict(node)
                    for node_id, node
                    in layout.nodes.items()
                },
                "routes": routes,
                "references": references,
                "warnings": scope_warnings,
                "unrouted": [
                    self._serialize_edge(edge)
                    for edge in routing.unrouted_edges
                ],
                "scope_relationships": [
                    asdict(relationship)
                    for relationship
                    in projection.scope_relationships
                ],
            }

        return {
            "regions": self.hierarchy.regions,
            "nodes": self._serialize_hierarchy(),
            "scopes": scopes,
            "icons": self._load_icons(),
            "edge_styles": EDGE_STYLES,
            "relationships": [
                asdict(relationship)
                for relationship
                in self.graph.relationships
            ],
            "resource_count": len(
                self.graph.resources
            ),
            "relationship_count": len(
                self.graph.relationships
            ),
            "warnings": warnings,
        }

    # ========================================================
    # Generate standalone HTML
    # ========================================================

    def generate(self) -> Path:

        data = self._build_data()

        serialized = json.dumps(
            data,
            ensure_ascii=False,
            default=str,
            separators=(",", ":"),
        )

        # Prevent embedded resource values from prematurely
        # closing the HTML script element.
        serialized = (
            serialized
            .replace("&", "\\u0026")
            .replace("<", "\\u003c")
            .replace(">", "\\u003e")
            .replace("\u2028", "\\u2028")
            .replace("\u2029", "\\u2029")
        )

        html = HTML_TEMPLATE.replace(
            "__ARCHITECTURE_DATA__",
            serialized,
        )

        output_path = (
            self.output_dir / "architecture.html"
        )

        output_path.write_text(
            html,
            encoding="utf-8",
        )

        print(
            f"Interactive HTML: {output_path.resolve()}"
        )

        print(
            f"Architecture scopes: "
            f"{len(data['scopes'])}"
        )

        print(
            f"Routing warnings: "
            f"{len(data['warnings'])}"
        )

        return output_path


# ============================================================
# Standalone HTML, CSS and JavaScript
# ============================================================

HTML_TEMPLATE = r"""
<!DOCTYPE html>
<html lang="vi">

<head>

<meta charset="UTF-8">

<meta name="viewport"
      content="width=device-width, initial-scale=1.0">

<title>AWS Architecture Explorer</title>

<style>

* {
    box-sizing: border-box;
}

:root {
    --background: #f1f5f9;
    --surface: #ffffff;
    --border: #dbe3ed;
    --text: #172033;
    --muted: #64748b;
    --primary: #2563eb;
}

body {
    margin: 0;
    background: var(--background);
    color: var(--text);
    font-family: "Segoe UI", Arial, sans-serif;
}

button,
select,
input {
    font: inherit;
}

button {
    cursor: pointer;
}

button:disabled {
    opacity: 0.4;
    cursor: default;
}

.header {
    background: #172436;
    color: white;
    padding: 20px 26px;
}

.header-content {
    max-width: 1400px;
    margin: auto;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
    flex-wrap: wrap;
}

.brand {
    display: flex;
    align-items: center;
    gap: 14px;
}

.brand-icon {
    width: 45px;
    height: 45px;
    background: #ff9900;
    border-radius: 10px;
    display: grid;
    place-items: center;
    color: #172436;
    font-size: 13px;
    font-weight: 800;
}

.header h1 {
    font-size: 21px;
    margin: 0 0 5px;
}

.header small {
    color: #b5c3d5;
}

.header-stats {
    display: flex;
    gap: 28px;
}

.header-stats b {
    font-size: 23px;
    display: block;
}

.header-stats span {
    color: #b5c3d5;
    font-size: 12px;
}

.container {
    max-width: 1400px;
    margin: auto;
    padding: 20px;
}

.toolbar {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
    margin-bottom: 14px;
}

.btn {
    background: white;
    border: 1px solid var(--border);
    padding: 9px 15px;
    border-radius: 7px;
    color: var(--text);
    font-size: 13px;
}

.btn:hover:not(:disabled) {
    border-color: var(--primary);
    color: var(--primary);
}

.btn.active {
    background: #eff6ff;
    color: #1d4ed8;
    border-color: #93c5fd;
}

.breadcrumb {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: wrap;
    flex: 1;
}

.breadcrumb button {
    border: none;
    background: transparent;
    color: var(--primary);
    font-size: 14px;
    padding: 5px;
}

.breadcrumb button:hover {
    text-decoration: underline;
}

.breadcrumb span {
    color: var(--muted);
}

.panel {
    background: white;
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 3px 12px #0f172a05;
}

.panel-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 12px;
    padding: 16px 20px;
    border-bottom: 1px solid var(--border);
}

.panel-header h2 {
    font-size: 18px;
    margin: 0 0 4px;
    overflow-wrap: anywhere;
}

.muted {
    font-size: 12px;
    color: var(--muted);
}

.tabs {
    display: flex;
    gap: 6px;
}

.controls {
    display: flex;
    gap: 8px;
    align-items: center;
    flex-wrap: wrap;
    padding: 12px 20px;
    border-bottom: 1px solid var(--border);
}

.controls select,
.controls input,
.search {
    border: 1px solid var(--border);
    background: white;
    padding: 9px 12px;
    border-radius: 7px;
    color: var(--text);
    outline: none;
}

.controls select {
    max-width: 100%;
}

.controls input:focus,
.search:focus {
    border-color: var(--primary);
}

.spacer {
    flex: 1;
}

.workspace {
    width: 100%;
    height: min(76vh, 900px);
    min-height: 450px;
    overflow: auto;
    background: #ffffff;
    position: relative;
}

.diagram-stage {
    display: flex;
    justify-content: center;
    align-items: flex-start;
    min-width: 100%;
    min-height: 100%;
    width: max-content;
}

.diagram-stage svg {
    display: block;
}

.diagram-node {
    cursor: pointer;
    outline: none;
}

.diagram-node:hover .node-card,
.diagram-node:focus .node-card {
    stroke-width: 2.6;
    filter: drop-shadow(
        0 3px 4px rgba(15, 23, 42, 0.12)
    );
}

.svg-edge {
    cursor: pointer;
    transition: opacity 0.15s;
}

.svg-edge:hover .edge-path {
    stroke-width: 3.6;
}

.legend {
    display: flex;
    gap: 16px;
    align-items: center;
    flex-wrap: wrap;
    padding: 14px 20px;
    border-top: 1px solid var(--border);
    background: #f8fafc;
    font-size: 12px;
    color: #475569;
}

.legend-item {
    display: flex;
    gap: 7px;
    align-items: center;
}

.legend-line {
    width: 27px;
    border-top: 2px solid;
}

.info-page {
    max-width: 1050px;
    margin: auto;
    padding: 26px;
}

.info-heading {
    display: flex;
    gap: 18px;
    align-items: center;
    padding-bottom: 22px;
}

.info-heading img {
    width: 70px;
    height: 70px;
    object-fit: contain;
}

.info-heading h2 {
    margin: 0 0 8px;
    overflow-wrap: anywhere;
}

.info-card {
    border: 1px solid var(--border);
    border-radius: 10px;
    overflow: hidden;
    margin-bottom: 20px;
}

.info-card h3 {
    background: #f8fafc;
    margin: 0;
    padding: 14px 18px;
    font-size: 15px;
}

.info-row {
    padding: 12px 18px;
    display: grid;
    grid-template-columns: minmax(130px, 30%) 1fr;
    gap: 16px;
    border-top: 1px solid #edf2f7;
    font-size: 13px;
}

.info-key {
    color: var(--muted);
    overflow-wrap: anywhere;
}

.info-value {
    overflow-wrap: anywhere;
    min-width: 0;
}

.info-value pre {
    margin: 0;
    font-family: Consolas, monospace;
    font-size: 12px;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
}

.resource-list {
    padding: 20px;
}

.search {
    width: 100%;
    margin-bottom: 12px;
}

.list-item {
    width: 100%;
    background: white;
    display: flex;
    align-items: center;
    gap: 16px;
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 14px;
    text-align: left;
    margin-bottom: 9px;
    color: var(--text);
}

.list-item:hover {
    border-color: var(--primary);
    background: #f8fbff;
}

.list-item img {
    width: 40px;
    height: 40px;
    object-fit: contain;
}

.list-item strong {
    overflow-wrap: anywhere;
}

.list-item small {
    display: block;
    margin-top: 5px;
    color: var(--muted);
    overflow-wrap: anywhere;
}

.list-content {
    flex: 1;
    min-width: 0;
}

.empty {
    text-align: center;
    margin: 70px auto;
    color: var(--muted);
}

.warning {
    padding: 12px 18px;
    background: #fffbeb;
    color: #92400e;
    font-size: 13px;
    border-bottom: 1px solid #fde68a;
}

.status {
    padding: 12px 20px;
    border-top: 1px solid var(--border);
    color: var(--muted);
    font-size: 12px;
}

dialog {
    width: min(650px, 94vw);
    max-height: 80vh;
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 22px;
    color: var(--text);
    overflow: auto;
}

dialog::backdrop {
    background: #0f172a66;
}

dialog h3 {
    margin-top: 0;
}

.relation-row {
    border: 1px solid var(--border);
    border-radius: 8px;
    margin: 10px 0;
    padding: 12px;
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
    font-size: 13px;
}

.link {
    border: none;
    background: transparent;
    color: var(--primary);
    padding: 4px;
    overflow-wrap: anywhere;
}

.link:hover {
    text-decoration: underline;
}

[hidden] {
    display: none !important;
}

@media (max-width: 650px) {

    .container {
        padding: 8px;
    }

    .header {
        padding: 16px;
    }

    .info-page {
        padding: 14px;
    }

    .info-row {
        grid-template-columns: 1fr;
        gap: 5px;
    }

    .workspace {
        min-height: 380px;
    }

}

</style>

</head>

<body>

<header class="header">

    <div class="header-content">

        <div class="brand">

            <div class="brand-icon">AWS</div>

            <div>
                <h1>Architecture Explorer</h1>

                <small>
                    Architecture Diagrams as Code
                </small>
            </div>

        </div>

        <div class="header-stats">

            <div>
                <b id="resource-count">0</b>
                <span>Tài nguyên</span>
            </div>

            <div>
                <b id="relationship-count">0</b>
                <span>Quan hệ</span>
            </div>

        </div>

    </div>

</header>


<main class="container">

    <div class="toolbar">

        <button class="btn" id="back-button">
            ← Quay lại
        </button>

        <button class="btn" id="home-button">
            Tổng quan
        </button>

        <div class="breadcrumb" id="breadcrumb"></div>

        <button class="btn" id="search-button">
            Tìm tài nguyên
        </button>

    </div>


    <section class="panel">

        <div class="panel-header">

            <div>
                <h2 id="scope-title"></h2>
                <div class="muted" id="scope-subtitle"></div>
            </div>

            <div class="tabs">

                <button class="btn" id="diagram-tab">
                    Sơ đồ
                </button>

                <button class="btn" id="info-tab">
                    Thông tin
                </button>

            </div>

        </div>


        <div class="controls" id="diagram-controls">

            <select id="edge-filter">

                <option value="all">
                    Tất cả liên kết
                </option>

                <option value="none">
                    Ẩn tất cả liên kết
                </option>

            </select>

            <button class="btn" id="focus-button">
                Lọc theo tài nguyên
            </button>

            <button class="btn" id="clear-focus">
                Bỏ chọn
            </button>

            <div class="spacer"></div>

            <button class="btn" id="zoom-out">−</button>

            <span class="muted" id="zoom-label">
                100%
            </span>

            <button class="btn" id="zoom-in">+</button>

            <button class="btn" id="zoom-fit">
                Vừa khung
            </button>

        </div>

        <div
            class="warning"
            id="warning"
            hidden
        ></div>

        <div class="workspace" id="workspace"></div>

        <div class="legend" id="legend"></div>

        <div class="status" id="status"></div>

    </section>

</main>


<dialog id="relationship-dialog">

    <h3 id="dialog-title"></h3>

    <div id="dialog-content"></div>

    <button class="btn" id="dialog-close">
        Đóng
    </button>

</dialog>


<script>

"use strict";

const DATA = __ARCHITECTURE_DATA__;

const SVG_NS = "http://www.w3.org/2000/svg";

const $ = id => document.getElementById(id);

const TYPE_NAMES = {

    region: "Region",
    vpc: "Virtual Private Cloud",
    az: "Availability Zone",
    subnet: "Subnet",
    public_subnet: "Public Subnet",
    private_subnet: "Private Subnet",
    unknown_subnet: "Unclassified Subnet",

    internet_gateway: "Internet Gateway",
    route_table: "Route Table",

    ec2: "EC2 Instance",
    alb: "Application Load Balancer",
    rds: "RDS Database",
    lambda: "Lambda Function",
    s3: "S3 Bucket",

    other: "Other Resources"

};

const COLORS = {

    region: "#475569",
    vpc: "#2563eb",
    az: "#64748b",

    public_subnet: "#16a34a",
    private_subnet: "#2563eb",
    unknown_subnet: "#64748b",
    subnet: "#2563eb",

    ec2: "#ea580c",
    lambda: "#ea580c",

    alb: "#9333ea",
    rds: "#2563eb",
    s3: "#16a34a",

    internet_gateway: "#9333ea",
    route_table: "#9333ea",

    other: "#64748b"

};


// ========================================================
// Application state
// ========================================================

let current = null;

let navigationHistory = [];

let zoom = 1;

let focusMode = false;
let focusedNode = null;


// ========================================================
// DOM helpers
// ========================================================

function element(tag, className, text) {

    const node = document.createElement(tag);

    if (className) {
        node.className = className;
    }

    if (text !== undefined) {
        node.textContent = text;
    }

    return node;
}


function svgElement(tag, attributes = {}, text = null) {

    const node = document.createElementNS(
        SVG_NS,
        tag
    );

    for (const [key, value] of Object.entries(attributes)) {

        node.setAttribute(
            key,
            String(value)
        );
    }

    if (text !== null) {
        node.textContent = text;
    }

    return node;
}


function truncate(value, limit = 22) {

    const text = String(value ?? "");

    if (text.length <= limit) {
        return text;
    }

    return text.slice(0, limit - 1) + "…";
}



function truncateGroupLabel(name, count, limit) {

    if (count === null) {
        return truncate(name, limit);
    }

    const suffix = ` × ${count}`;

    const nameLimit = limit - suffix.length;

    if (nameLimit <= 1) {
        return suffix.trim();
    }

    return truncate(name, nameLimit) + suffix;
}


function typeName(type) {


    return TYPE_NAMES[type] || type;
}


function getColor(type) {

    return COLORS[type] || "#64748b";
}


function getNode(id) {

    return Object.hasOwn(DATA.nodes, id)
        ? DATA.nodes[id]
        : null;
}


function getName(id) {

    return getNode(id)?.name || id;
}


function getPath(id) {

    const result = [];

    let node = getNode(id);

    while (node) {

        result.unshift(node);

        node = node.parent_id
            ? getNode(node.parent_id)
            : null;
    }

    return result;
}


// ========================================================
// Navigation
// ========================================================

function navigate(state, saveHistory = true) {

    if (current && saveHistory) {

        navigationHistory.push({
            ...current,
            scrollTop: $("workspace").scrollTop,
            scrollLeft: $("workspace").scrollLeft,
            zoom
        });
    }

    current = state;

    zoom = state.zoom || 1;

    focusedNode = null;

    focusMode = false;

    $("edge-filter").value = "all";

    render();
}


function openNode(id) {

    const node = getNode(id);

    if (!node) {
        return;
    }

    navigate({

        id,

        view: node.expandable
            ? "diagram"
            : "info"

    });
}


function openList(title, memberIds, parentId) {

    navigate({

        id: parentId,
        title,
        memberIds,
        view: "list",
        query: ""

    });
}


function goHome() {

    navigationHistory = [];

    if (DATA.regions.length === 1) {

        navigate({
            id: DATA.regions[0],
            view: "diagram"
        }, false);

    } else {

        navigate({
            id: null,
            title: "AWS Regions",
            view: "list",
            memberIds: DATA.regions,
            query: ""
        }, false);
    }
}


function goBack() {

    if (!navigationHistory.length) {
        return;
    }

    const state = navigationHistory.pop();

    navigate(state, false);
}


function openGlobalSearch() {

    const ids = Object.values(DATA.nodes)
        .filter(node => node.resource !== null)
        .map(node => node.id);

    openList(
        "Tất cả tài nguyên AWS",
        ids,
        null
    );
}


// ========================================================
// Breadcrumb
// ========================================================

function renderBreadcrumb() {

    const container = $("breadcrumb");

    container.replaceChildren();

    const path = current.id
        ? getPath(current.id)
        : [];

    path.forEach((node, index) => {

        if (index > 0) {

            container.append(
                element("span", "", "›")
            );
        }

        const button = element(
            "button",
            "",
            node.name
        );

        button.onclick = () => openNode(node.id);

        container.append(button);
    });

    if (current.view === "list") {

        if (path.length) {

            container.append(
                element("span", "", "›")
            );
        }

        container.append(
            element("span", "", current.title)
        );
    }
}


// ========================================================
// SVG arrow markers
// ========================================================

function createMarkers(svg, routes) {

    const defs = svgElement("defs");

    const colors = [
        ...new Set(
            routes.map(route => route.color)
        )
    ];

    colors.forEach(color => {

        const id = "arrow-" + color.slice(1);

        const marker = svgElement(
            "marker",
            {
                id,
                markerWidth: 6,
                markerHeight: 6,
                viewBox: "0 0 8 8",
                refX: 8,
                refY: 4,
                orient: "auto"
            }
        );

        marker.append(
            svgElement("path", {
                d: "M0 0 L8 4 L0 8 Z",
                fill: color
            })
        );

        defs.append(marker);
    });

    svg.append(defs);
}


// ========================================================
// Draw section and group containers
// ========================================================

function drawSections(svg, scope) {

    for (const section of scope.sections) {

        const bounds = section.bounds;

        svg.append(
            svgElement("text", {
                x: bounds.x,
                y: bounds.y - 11,
                fill: "#475569",
                "font-size": 19,
                "font-weight": 700
            }, section.title)
        );

        for (const group of section.groups) {

            const b = group.bounds;

            const groupType = group.id
                .split(":")
                .at(-1);

            const color = getColor(groupType);

            svg.append(
                svgElement("rect", {
                    x: b.x,
                    y: b.y,
                    width: b.width,
                    height: b.height,
                    rx: 10,
                    fill: color,
                    "fill-opacity": 0.035,
                    stroke: color,
                    "stroke-opacity": 0.55,
                    "stroke-width": 1.3
                })
            );

            svg.append(
                svgElement("text", {
                    x: b.x + 14,
                    y: b.y + 22,
                    fill: color,
                    "font-size": 16,
                    "font-weight": 600
                }, group.title)
            );
        }
    }
}


// ========================================================
// Edge filtering
// ========================================================

function getVisibleRoutes(scope) {

    const filter = $("edge-filter").value;

    return scope.routes.filter(route => {

        if (filter === "none") {
            return false;
        }

        if (
            filter !== "all"
            && route.type !== filter
        ) {
            return false;
        }

        if (
            focusMode
            && focusedNode
            && route.source_id !== focusedNode
            && route.target_id !== focusedNode
        ) {
            return false;
        }

        return true;
    });
}


// ========================================================
// Draw edges
// ========================================================

function drawEdge(svg, route) {

    if (route.points.length < 2) {
        return;
    }

    const group = svgElement(
        "g",
        {
            class: "svg-edge",
            tabindex: 0,
            role: "button",
            "aria-label": route.label
        }
    );

    const pathData = route.points
        .map((point, index) => {

            const action = index === 0
                ? "M"
                : "L";

            return `${action}${point.x} ${point.y}`;

        })
        .join(" ");

    group.append(
        svgElement(
            "title",
            {},
            `${route.label} · ${route.count} liên kết`
        )
    );

    // Invisible wider hit area for interaction.
    group.append(
        svgElement("path", {
            d: pathData,
            fill: "none",
            stroke: "transparent",
            "stroke-width": 12,
            "pointer-events": "stroke"
        })
    );

    group.append(
        svgElement("path", {

            class: "edge-path",

            d: pathData,

            fill: "none",

            stroke: route.color,

            "stroke-width": 1.8,

            "stroke-linejoin": "round",

            "stroke-dasharray":
                route.line_style === "dashed"
                    ? "8 5"
                    : "none",

            "marker-end":
                `url(#arrow-${route.color.slice(1)})`

        })
    );

    if (
        route.count > 1
        && route.label_position
    ) {

        const point = route.label_position;

        const labelWidth = Math.max(
            34,
            route.count_label.length * 9 + 12
        );

        group.append(
            svgElement("rect", {
                x: point.x - labelWidth / 2,
                y: point.y - 11,
                width: labelWidth,
                height: 22,
                rx: 5,
                fill: "#ffffff",
                stroke: route.color
            })
        );

        group.append(
            svgElement("text", {
                x: point.x,
                y: point.y + 4,

                "text-anchor": "middle",
                "font-size": 13,
                "font-weight": 700,

                fill: route.color

            }, route.count_label)
        );
    }

    group.addEventListener(
        "click",
        () => showRelationships(route)
    );

    group.addEventListener("keydown", event => {

        if (event.key === "Enter") {
            showRelationships(route);
        }
    });

    svg.append(group);
}


// ========================================================
// Resource interaction
// ========================================================

function activateNode(node) {

    if (focusMode) {

        focusedNode = (
            focusedNode === node.id
                ? null
                : node.id
        );

        renderDiagram(false);

        return;
    }

    if (node.is_group) {

        openList(
            node.name,
            node.member_ids,
            current.id
        );

        return;
    }

    openNode(node.member_ids[0]);
}


// ========================================================
// Draw actual resource nodes
// ========================================================

function drawNode(svg, node) {

    const b = node.bounds;

    const resource = getNode(
        node.member_ids[0]
    );

    const iconType = node.is_group
        ? node.type
        : resource?.icon_type || node.type;

    const color = getColor(iconType);

    const group = svgElement("g", {

        class: "diagram-node",

        tabindex: 0,

        role: "button",

        "aria-label": node.name

    });

    group.append(
        svgElement(
            "title",
            {},
            node.is_group
                ? `${typeName(node.type)} \u00d7 ${node.member_ids.length}`
                : node.name
        )
    );

    group.append(
        svgElement("rect", {

            class: "node-card",

            x: b.x,
            y: b.y,

            width: b.width,
            height: b.height,

            rx: 8,

            fill: focusedNode === node.id
                ? "#dbeafe"
                : "#ffffff",

            stroke: color,

            "stroke-width":
                focusedNode === node.id ? 3 : 1.4

        })
    );
    const icon = DATA.icons[iconType];

    const largeNode = ["az", "subnet"].includes(
        DATA.scopes[current.id]?.type
    );

    const iconSize = Math.max(
        12,
        Math.min(
            largeNode ? 90 : 64,
            b.height - 36,
            b.width - 20
        )
    );

    if (icon) {

        group.append(
            svgElement("image", {

                href: icon,

                x: b.x + (b.width - iconSize) / 2,

                y: b.y + 10,

                width: iconSize,

                height: iconSize,

                preserveAspectRatio: "xMidYMid meet"

            })
        );
    }

    const displayName = node.is_group

        ? `${typeName(node.type)} × ${node.member_ids.length}`

        : node.name;

    const fontSize = Math.min(
        largeNode ? 20 : 16,
        Math.max(10, b.height / 6)
    );
    const maxCharacters = Math.max(
        6,
        Math.floor(
            (b.width - 16) / (fontSize * 0.58)
        )
    );

    group.append(
        svgElement("text", {

            x: b.x + b.width / 2,

            y: b.y + b.height - 12,

            "text-anchor": "middle",

            "font-size": fontSize,

            "font-weight": 600,

            fill: "#1e293b"

        }, truncateGroupLabel(
            node.is_group ? typeName(node.type) : node.name,
            node.is_group ? node.member_ids.length : null,
            maxCharacters
        ))
    );

    if (node.expandable || node.is_group) {

        group.append(
            svgElement("text", {
                x: b.x + b.width - 12,
                y: b.y + 15,

                "text-anchor": "middle",

                "font-size": 14,

                fill: color

            }, "↗")
        );
    }

    group.addEventListener(
        "click",
        () => activateNode(node)
    );

    group.addEventListener("keydown", event => {

        if (event.key === "Enter") {
            activateNode(node);
        }
    });

    svg.append(group);
}


// ========================================================
// External references
// ========================================================

function drawReference(svg, reference) {

    const b = reference.bounds;

    const resource = getNode(reference.member_ids[0]);

    const iconType = reference.is_group
        ? reference.type
        : resource?.icon_type || reference.type;

    const color = getColor(iconType);

    const icon = DATA.icons[iconType]
        || DATA.icons["other"];

    const large = b.height >= 100;

    const group = svgElement("g", {
        class: "diagram-node",
        tabindex: 0,
        role: "button",
        "aria-label": reference.name
    });

    group.append(
        svgElement(
            "title",
            {},
            `Tham chiếu ngoài phạm vi: ${reference.name}${reference.is_group ? ` \u00d7 ${reference.member_ids.length}` : ""}`
        )
    );

    group.append(
        svgElement("rect", {
            class: "node-card",
            x: b.x,
            y: b.y,
            width: b.width,
            height: b.height,
            rx: 8,
            fill: focusedNode === reference.id
                ? "#dbeafe"
                : "#f8fafc",
            stroke: color,
            "stroke-width": 1.5,
            "stroke-dasharray": "6 4"
        })
    );

    const iconSize = large ? 60 : 42;
    const iconPadding = large ? 16 : 12;

    if (icon) {
        group.append(
            svgElement("image", {
                href: icon,
                x: b.x + iconPadding,
                y: b.y + (b.height - iconSize) / 2,
                width: iconSize,
                height: iconSize,
                preserveAspectRatio: "xMidYMid meet"
            })
        );
    }

    const label = reference.is_group
        ? `${reference.name} × ${reference.member_ids.length}`
        : reference.name;

    const textX = b.x + iconPadding + iconSize + 12;

    const nameFont = large ? 18 : 14;
    const typeFont = large ? 14 : 11;

    const textWidth = b.x + b.width - textX - 12;

    const nameLimit = Math.max(
        1,
        Math.floor(textWidth / (nameFont * 0.58))
    );

    const typeLimit = Math.max(
        1,
        Math.floor(textWidth / (typeFont * 0.58))
    );

    group.append(
        svgElement("text", {
            x: textX,
            y: b.y + b.height / 2 - 4,
            "font-size": nameFont,
            "font-weight": 600,
            fill: "#1e293b"
        }, truncateGroupLabel(
            reference.name,
            reference.is_group ? reference.member_ids.length : null,
            nameLimit
        ))
    );

    group.append(
        svgElement("text", {
            x: textX,
            y: b.y + b.height / 2 + (large ? 20 : 14),
            "font-size": typeFont,
            fill: "#64748b"
        }, truncate(typeName(iconType), typeLimit))
    );

    group.addEventListener(
        "click",
        () => activateNode(reference)
    );

    group.addEventListener("keydown", event => {
        if (event.key === "Enter") {
            activateNode(reference);
        }
    });

    svg.append(group);
}


// ========================================================
// Draw interactive diagram
// ========================================================

function renderDiagram(resetScroll = true) {

    const scope = DATA.scopes[current.id];

    if (!scope) {
        return;
    }

    const workspace = $("workspace");

    const previousTop = workspace.scrollTop;
    const previousLeft = workspace.scrollLeft;

    workspace.replaceChildren();

    const stage = element(
        "div",
        "diagram-stage"
    );

    const svg = svgElement("svg", {

        id: "architecture-svg",

        xmlns: SVG_NS,

        width: scope.width * zoom,

        height: scope.height * zoom,

        viewBox: `0 0 ${scope.width} ${scope.height}`

    });

    createMarkers(svg, scope.routes);

    svg.append(
        svgElement("rect", {

            x: 2,
            y: 2,

            width: scope.width - 4,

            height: scope.height - 4,

            rx: 12,

            fill: "#ffffff",

            stroke: getColor(scope.type),

            "stroke-width": 1.6

        })
    );

    svg.append(
        svgElement("text", {

            x: 26,
            y: 32,

            "font-size": 19,

            "font-weight": 700,

            fill: "#1e293b"

        }, truncate(scope.name, 75))
    );

    drawSections(svg, scope);

    const visibleRoutes = getVisibleRoutes(
        scope
    );

    const activeReferences = new Set();

    for (const route of visibleRoutes) {

        drawEdge(svg, route);

        activeReferences.add(route.source_id);

        activeReferences.add(route.target_id);
    }

    for (const node of Object.values(scope.nodes)) {

        drawNode(svg, node);
    }

    for (const reference of Object.values(
        scope.references
    )) {

        if (activeReferences.has(reference.id)) {

            drawReference(svg, reference);
        }
    }

    if (!Object.keys(scope.nodes).length) {

        svg.append(
            svgElement("text", {

                x: scope.width / 2,
                y: scope.height / 2,

                "text-anchor": "middle",

                "font-size": 18,

                fill: "#64748b"

            }, "Không có tài nguyên bên trong")
        );
    }

    stage.append(svg);

    workspace.append(stage);

    $("zoom-label").textContent =
        `${Math.round(zoom * 100)}%`;

    $("focus-button").classList.toggle(
        "active",
        focusMode
    );

    $("clear-focus").disabled = !focusedNode;

    const represented = visibleRoutes.reduce(
        (total, route) => total + route.count,
        0
    );

    $("status").textContent = [

        `${Object.keys(scope.nodes).length} khối hiển thị`,

        `${visibleRoutes.length} đường nối`,

        `${represented} quan hệ được biểu diễn`,

        `${scope.unrouted.length} đường chưa định tuyến`,

        focusMode
            ? "Chọn một tài nguyên để lọc liên kết"
            : ""

    ].filter(Boolean).join("  ·  ");

    if (!resetScroll) {

        workspace.scrollTop = previousTop;

        workspace.scrollLeft = previousLeft;
    }
}


// ========================================================
// Resource information
// ========================================================

function createInfoCard(title, values) {

    const card = element(
        "div",
        "info-card"
    );

    card.append(
        element("h3", "", title)
    );

    for (const [key, value] of Object.entries(values)) {

        const row = element(
            "div",
            "info-row"
        );

        row.append(
            element("div", "info-key", key)
        );

        const content = element(
            "div",
            "info-value"
        );

        if (
            value !== null
            && typeof value === "object"
        ) {

            content.append(
                element(
                    "pre",
                    "",
                    JSON.stringify(value, null, 2)
                )
            );

        } else {

            content.textContent =
                value === null || value === undefined
                    ? "—"
                    : String(value);
        }

        row.append(content);

        card.append(row);
    }

    return card;
}


function renderInfo() {

    const workspace = $("workspace");

    workspace.replaceChildren();

    const node = getNode(current.id);

    if (!node) {
        return;
    }

    const page = element(
        "div",
        "info-page"
    );

    const heading = element(
        "div",
        "info-heading"
    );

    const icon = DATA.icons[node.icon_type];

    if (icon) {

        const image = element("img");

        image.src = icon;

        image.alt = typeName(node.icon_type);

        heading.append(image);
    }

    const nameContainer = element("div");

    nameContainer.append(

        element("h2", "", node.name),

        element(
            "div",
            "muted",
            typeName(node.icon_type)
        )
    );

    heading.append(nameContainer);

    page.append(heading);

    const general = {

        "Tên": node.name,

        "Loại": typeName(node.icon_type),

        "ID": node.id,

        "Thuộc phạm vi": node.parent_id
            ? getName(node.parent_id)
            : "AWS",

    };

    if (node.resource) {

        general["Region"] = node.resource.region;
    }

    if (node.expandable) {

        general["Tài nguyên bên trong"] =
            node.resource_count;
    }

    page.append(
        createInfoCard(
            "Thông tin chung",
            general
        )
    );

    if (node.expandable) {

        const statistics = {};

        for (const id of node.children) {

            const child = getNode(id);

            const type = typeName(
                child.icon_type
            );

            statistics[type] =
                (statistics[type] || 0) + 1;
        }

        if (Object.keys(statistics).length) {

            page.append(
                createInfoCard(
                    "Thành phần trực tiếp",
                    statistics
                )
            );
        }
    }

    if (node.resource) {

        const properties =
            node.resource.properties || {};

        const tags =
            node.resource.tags || {};

        if (Object.keys(properties).length) {

            page.append(
                createInfoCard(
                    "Thuộc tính cấu hình",
                    properties
                )
            );
        }

        if (Object.keys(tags).length) {

            page.append(
                createInfoCard("Tags", tags)
            );
        }
    }

    const relationships = DATA.relationships.filter(
        relation => (
            relation.source_id === node.id
            || relation.target_id === node.id
        )
    );

    if (relationships.length) {

        const card = element(
            "div",
            "info-card"
        );

        card.append(
            element(
                "h3",
                "",
                `Quan hệ tài nguyên (${relationships.length})`
            )
        );

        for (const relation of relationships) {

            card.append(
                createRelationshipRow(relation)
            );
        }

        page.append(card);
    }

    workspace.append(page);

    $("status").textContent =
        `${relationships.length} quan hệ trực tiếp trong dữ liệu gốc`;
}


// ========================================================
// Resource list and searching
// ========================================================

function renderList() {

    const workspace = $("workspace");

    workspace.replaceChildren();

    const page = element(
        "div",
        "resource-list"
    );

    const input = element(
        "input",
        "search"
    );

    input.placeholder =
        "Tìm theo tên, ID hoặc loại tài nguyên...";

    input.value = current.query || "";

    const content = element("div");

    function updateList() {

        content.replaceChildren();

        const keyword =
            input.value.trim().toLowerCase();

        current.query = input.value;

        const members = current.memberIds
            .map(id => getNode(id))
            .filter(Boolean)
            .filter(node => {

                const text = [

                    node.name,
                    node.id,
                    node.type,
                    typeName(node.type)

                ].join(" ").toLowerCase();

                return text.includes(keyword);

            });

        for (const member of members) {

            const item = element(
                "button",
                "list-item"
            );

            const icon = DATA.icons[
                member.icon_type
            ];

            if (icon) {

                const image = element("img");

                image.src = icon;

                image.alt = typeName(
                    member.icon_type
                );

                item.append(image);
            }

            const info = element(
                "div",
                "list-content"
            );

            info.append(

                element("strong", "", member.name),

                element(
                    "small",
                    "",
                    `${typeName(member.icon_type)} · ${member.id}`
                )
            );

            if (member.expandable) {

                info.append(
                    element(
                        "small",
                        "",
                        `${member.resource_count} tài nguyên bên trong`
                    )
                );
            }

            item.append(info);

            item.append(
                element("span", "", "›")
            );

            item.onclick = () => openNode(
                member.id
            );

            content.append(item);
        }

        if (!members.length) {

            content.append(
                element(
                    "div",
                    "empty",
                    "Không tìm thấy tài nguyên"
                )
            );
        }

        $("status").textContent =
            `${members.length}/${current.memberIds.length} tài nguyên`;
    }

    input.addEventListener(
        "input",
        updateList
    );

    page.append(input, content);

    workspace.append(page);

    updateList();
}


// ========================================================
// Relationship information
// ========================================================

function createRelationshipRow(relation) {

    const row = element(
        "div",
        "relation-row"
    );

    const source = element(
        "button",
        "link",
        getName(relation.source_id)
    );

    const target = element(
        "button",
        "link",
        getName(relation.target_id)
    );

    source.onclick = () => {

        $("relationship-dialog").close();

        openNode(relation.source_id);
    };

    target.onclick = () => {

        $("relationship-dialog").close();

        openNode(relation.target_id);
    };

    row.append(

        source,

        element(
            "span",
            "muted",
            `— ${relation.type} →`
        ),

        target

    );

    return row;
}


function showRelationships(route) {

    $("dialog-title").textContent =
        `${route.label} · ${route.count} quan hệ`;

    const content = $("dialog-content");

    content.replaceChildren();

    for (const relationship of (
        route.original_relationships
    )) {

        content.append(
            createRelationshipRow(
                relationship
            )
        );
    }

    $("relationship-dialog").showModal();
}


// ========================================================
// Legend
// ========================================================

function renderLegend() {

    const legend = $("legend");

    legend.replaceChildren();

    for (const [type, style] of Object.entries(
        DATA.edge_styles
    )) {

        if (type === "attached_to") {
            continue;
        }

        const item = element(
            "div",
            "legend-item"
        );

        const line = element(
            "div",
            "legend-line"
        );

        line.style.borderColor = style.color;

        item.append(
            line,
            element("span", "", style.label)
        );

        legend.append(item);
    }

    const items = [

        ["Nét liền", "solid"],

        ["Liên kết đại diện", "dashed"]

    ];

    for (const [label, style] of items) {

        const item = element(
            "div",
            "legend-item"
        );

        const line = element(
            "div",
            "legend-line"
        );

        line.style.borderColor = "#475569";

        line.style.borderTopStyle = style;

        item.append(
            line,
            element("span", "", label)
        );

        legend.append(item);
    }

    legend.append(
        element(
            "span",
            "",
            "×N = số quan hệ được gom"
        )
    );
}


// ========================================================
// Main render
// ========================================================

function render() {

    const node = current.id
        ? getNode(current.id)
        : null;

    const isDiagram =
        current.view === "diagram";

    const isList =
        current.view === "list";

    $("scope-title").textContent = isList
        ? current.title
        : node?.name || "AWS Architecture";

    $("scope-subtitle").textContent = isList
        ? `${current.memberIds.length} thành phần`
        : typeName(node?.icon_type || "region");

    $("back-button").disabled =
        navigationHistory.length === 0;

    $("diagram-tab").hidden =
        isList || !node?.expandable;

    $("info-tab").hidden = isList;

    $("diagram-tab").classList.toggle(
        "active",
        isDiagram
    );

    $("info-tab").classList.toggle(
        "active",
        current.view === "info"
    );

    $("diagram-controls").hidden = !isDiagram;

    $("legend").hidden = !isDiagram;

    $("warning").hidden = true;

    renderBreadcrumb();

    if (isList) {

        renderList();

    } else if (isDiagram) {

        const scope = DATA.scopes[current.id];

        if (scope.warnings.length) {

            $("warning").hidden = false;

            $("warning").textContent =
                scope.warnings.join(" | ");
        }

        if (!current.zoom) {

            zoom = Math.min(
                1,
                ($("workspace").clientWidth - 16)
                    / scope.width,
                ($("workspace").clientHeight - 16)
                    / scope.height
            );
        }

        renderDiagram();

    } else {

        renderInfo();
    }

    $("workspace").scrollTop =
        current.scrollTop || 0;

    $("workspace").scrollLeft =
        current.scrollLeft || 0;
}


// ========================================================
// Event listeners
// ========================================================

$("home-button").onclick = goHome;

$("back-button").onclick = goBack;

$("search-button").onclick = openGlobalSearch;


$("diagram-tab").onclick = () => {

    if (!current.id) {
        return;
    }

    navigate({
        id: current.id,
        view: "diagram"
    }, false);
};


$("info-tab").onclick = () => {

    if (!current.id) {
        return;
    }

    navigate({
        id: current.id,
        view: "info"
    }, false);
};


$("edge-filter").onchange = () => {

    renderDiagram(false);
};


$("focus-button").onclick = () => {

    focusMode = !focusMode;

    focusedNode = null;

    renderDiagram(false);
};


$("clear-focus").onclick = () => {

    focusedNode = null;

    focusMode = false;

    renderDiagram(false);
};


$("zoom-in").onclick = () => {

    zoom = Math.min(
        3,
        zoom + 0.15
    );

    renderDiagram(false);
};


$("zoom-out").onclick = () => {

    zoom = Math.max(
        0.2,
        zoom - 0.15
    );

    renderDiagram(false);
};


$("zoom-fit").onclick = () => {

    const scope = DATA.scopes[current.id];

    zoom = Math.min(

        ($("workspace").clientWidth - 16)
            / scope.width,

        ($("workspace").clientHeight - 16)
            / scope.height

    );

    renderDiagram(false);
};


$("dialog-close").onclick = () => {

    $("relationship-dialog").close();
};


// ========================================================
// Initialize application
// ========================================================

$("resource-count").textContent =
    DATA.resource_count;

$("relationship-count").textContent =
    DATA.relationship_count;


for (const [type, style] of Object.entries(
    DATA.edge_styles
)) {

    if (type === "attached_to") {
        continue;
    }

    const option = element(
        "option",
        "",
        style.label
    );

    option.value = type;

    $("edge-filter").append(option);
}


renderLegend();

goHome();

</script>

</body>

</html>
"""