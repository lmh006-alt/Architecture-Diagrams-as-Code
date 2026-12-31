
from collections import Counter
from html import escape
from pathlib import Path
import shutil
import tempfile

import diagrams
from graphviz import Digraph

from ..core.models import Resource, ArchitectureGraph
from .hierarchy import HierarchyBuilder
from .layout import LayoutEngine
from .html_renderer import ICON_MAPPING
from .edge_projection import EDGE_STYLES


PANEL_WIDTH = 350
ROW_HEIGHT = 54
GAP = 18

LABELS = {
    "region": "Regions",
    "vpc": "Virtual Private Clouds",
    "az": "Availability Zones",
    "internet_gateway": "Internet Gateways",
    "route_table": "Route Tables",
    "s3": "S3 Buckets",
    "lambda": "Lambda Functions",
    "alb": "Application Load Balancers",
    "rds": "RDS Databases",
    "public_subnet": "Public Subnets",
    "private_subnet": "Private Subnets",
    "unknown_subnet": "Unclassified Subnets",
    "ec2": "EC2 Instances",
    "regional_lambda": "Regional Lambda",
    "regional_other": "Other regional resources",
    "vpc_other": "Other VPC resources",
    "subnet_other": "Other subnet resources",
    "unplaced_ec2": "EC2 without subnet",
}

# Each row keeps its position even when the count is zero.
PANELS = (
    ("REGION OVERVIEW", "All collected regions", "#2563EB", (
        ("region",),
        ("vpc",),
        ("s3",),
        ("regional_lambda",),
        ("regional_other",),
    )),
    ("VPC DETAIL", "Across all VPCs", "#7654B4", (
        ("internet_gateway", "route_table"),
        ("az",),
        ("alb", "rds"),
        ("lambda",),
        ("vpc_other",),
    )),
    ("AZ / SUBNET DETAIL", "Across all availability zones", "#16835E", (
        ("public_subnet", "private_subnet"),
        ("unknown_subnet",),
        ("ec2",),
        ("unplaced_ec2",),
        ("subnet_other",),
    )),
)

ICON_ALIASES = {
    "regional_lambda": "lambda",
    "unplaced_ec2": "ec2",
}


def get_resource_icon(resource: Resource, graph: ArchitectureGraph):
    # Retain the existing public helper for older callers and tests.
    if resource.type != "subnet":
        return ICON_MAPPING.get(resource.type, ICON_MAPPING["other"])
    hierarchy = HierarchyBuilder(graph).build()
    node = hierarchy.nodes.get(resource.id)
    kind = LayoutEngine(hierarchy).classify_subnet(node) if node else "unknown_subnet"
    # Legacy icon API uses the private icon as a fallback.
    if kind == "unknown_subnet":
        kind = "private_subnet"
    return ICON_MAPPING[kind]


class DiagramGenerator:
    def __init__(self, graph: ArchitectureGraph,
                 output_dir: str = "output",
                 diagram_format: str = "png") -> None:
        self.graph = graph
        self.output_dir = Path(output_dir)
        self.diagram_format = diagram_format
        self.nodes = {}

    def _summarize(self):
        hierarchy = HierarchyBuilder(self.graph).build()
        layout = LayoutEngine(hierarchy)
        counts = Counter()
        groups = {}
        for node in hierarchy.nodes.values():
            kind = node.type
            if kind == "subnet":
                group = layout.classify_subnet(node)
            elif kind in ("region", "vpc", "az"):
                group = kind
            else:
                parent = hierarchy.get_parent(node.id)
                parent_type = parent.type if parent else "region"
                if kind == "ec2":
                    group = "ec2" if parent_type == "subnet" else "unplaced_ec2"
                elif parent_type == "region":
                    group = {"s3": "s3", "lambda": "regional_lambda"}.get(
                        kind, "regional_other")
                elif parent_type == "vpc":
                    group = kind if kind in (
                        "internet_gateway", "route_table", "alb", "rds", "lambda"
                    ) else "vpc_other"
                else:
                    group = "subnet_other"
            counts[group] += 1
            if node.resource is not None:
                groups[node.id] = group

        links = Counter()
        for rel in self.graph.relationships:
            source = groups.get(rel.source_id)
            target = groups.get(rel.target_id)
            if source is None or target is None:
                continue
            if rel.type == "contains":
                continue  # Containment is shown by the three hierarchy panels.
            links[(source, target, rel.type)] += 1

        # Preserve the existing resource ID index used by regression tests.
        self.nodes = {key: value for key, value in groups.items() if value != "vpc"}
        return counts, links, sorted(hierarchy.nodes[key].name for key in hierarchy.regions)

    @staticmethod
    def _icons(directory):
        paths = {}
        for key, icon in ICON_MAPPING.items():
            source = Path(diagrams.__file__).parent.parent / icon._icon_dir / icon._icon
            target = directory / f"{key}.png"
            shutil.copy2(source, target)
            paths[key] = escape(target.as_posix(), quote=True)
        return paths

    @staticmethod
    def _card(key, count, icons, accent, width):
        icon = icons.get(ICON_ALIASES.get(key, key), icons["other"])
        label = escape(LABELS[key])
        # Short labels for two-column cards.
        short = {"internet_gateway": "Internet Gateway", "route_table": "Route Table",
                 "alb": "ALB", "rds": "RDS"}
        if width < 200:
            label = escape(short.get(key, label))
        color = accent if count else "#94A3B8"
        fill = "#FFFFFF" if count else "#F8FAFC"
        return (
            f'<TD WIDTH="{width}" HEIGHT="{ROW_HEIGHT}" BGCOLOR="{fill}" '
            'COLOR="#CBD5E1" BORDER="1" CELLPADDING="5">'
            '<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="0" CELLPADDING="2">'
            f'<TR><TD WIDTH="33" HEIGHT="33" FIXEDSIZE="TRUE"><IMG SRC="{icon}" SCALE="TRUE"/></TD>'
            f'<TD ALIGN="LEFT"><FONT POINT-SIZE="10" COLOR="#334155">{label}</FONT>'
            f'<BR ALIGN="LEFT"/><FONT POINT-SIZE="17" COLOR="{color}"><B>&#215; {count:,}</B></FONT>'
            '</TD></TR></TABLE></TD>'
        )

    def _panel(self, title, subtitle, accent, rows, counts, icons):
        content = [
            f'<TR><TD COLSPAN="2" WIDTH="{PANEL_WIDTH}" HEIGHT="40" BGCOLOR="{accent}">'
            f'<FONT POINT-SIZE="16" COLOR="#FFFFFF"><B>{title}</B></FONT></TD></TR>',
            f'<TR><TD COLSPAN="2" HEIGHT="27"><FONT POINT-SIZE="11" COLOR="#64748B">'
            f'{subtitle}</FONT></TD></TR>',
        ]
        for row in rows:
            if len(row) == 1:
                card = self._card(row[0], counts[row[0]], icons, accent, PANEL_WIDTH - 14)
                content.append('<TR>' + card.replace('<TD ', '<TD COLSPAN="2" ', 1) + '</TR>')
            else:
                content.append('<TR>' + ''.join(
                    self._card(key, counts[key], icons, accent, (PANEL_WIDTH - 14) // 2)
                    for key in row
                ) + '</TR>')
        return (
            f'<TABLE BORDER="1" COLOR="#CBD5E1" CELLBORDER="0" CELLSPACING="5" '
            f'CELLPADDING="0" WIDTH="{PANEL_WIDTH}">' + ''.join(content) + '</TABLE>'
        )

    @staticmethod
    def _links_table(links):
        # One row per grouped relationship type and endpoint pair.
        # Textual arrows are used here to keep the overview uncluttered.
        by_type = sorted(links.items(), key=lambda item: (
            item[0][2], item[0][0], item[0][1]))
        cells = []
        for (source, target, kind), count in by_type:
            style = EDGE_STYLES.get(kind, {})
            name = escape(style.get("label", kind.replace("_", " ").title()))
            color = style.get("color", "#64748B")
            cells.append(
                '<TD WIDTH="350" HEIGHT="43" BGCOLOR="#FFFFFF" BORDER="1" COLOR="#E2E8F0">'
                f'<FONT POINT-SIZE="10">{escape(LABELS[source])} &#8594; {escape(LABELS[target])}</FONT>'
                f'<BR/><FONT POINT-SIZE="11" COLOR="{color}"><B>{name} &#215; {count:,}</B></FONT></TD>'
            )
        if not cells:
            cells = ['<TD COLSPAN="3" HEIGHT="43">No non-containment relationships</TD>']
        else:
            while len(cells) % 3:
                cells.append('<TD WIDTH="350" HEIGHT="43"></TD>')
        rows = ''.join('<TR>' + ''.join(cells[i:i+3]) + '</TR>'
                       for i in range(0, len(cells), 3))
        return (
            '<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="5" CELLPADDING="5">'
            '<TR><TD COLSPAN="3" ALIGN="LEFT"><FONT POINT-SIZE="14" COLOR="#334155">'
            '<B>Observed relationships</B></FONT></TD></TR>' + rows + '</TABLE>'
        )

    def generate(self) -> Path:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        counts, links, regions = self._summarize()
        with tempfile.TemporaryDirectory(prefix="aws_overview_") as temp:
            icons = self._icons(Path(temp))
            region_text = ", ".join(regions[:3]) or "No regions"
            if len(regions) > 3:
                region_text += f" +{len(regions) - 3} more"
            panels = [
                self._panel(title, escape(region_text) if i == 0 else subtitle,
                            accent, rows, counts, icons)
                for i, (title, subtitle, accent, rows) in enumerate(PANELS)
            ]
            gap = f'<TD WIDTH="{GAP}" VALIGN="MIDDLE"><FONT COLOR="#64748B" POINT-SIZE="18">&#8594;</FONT></TD>'
            body = gap.join(f'<TD VALIGN="TOP">{panel}</TD>' for panel in panels)
            title = (
                '<TD COLSPAN="5" ALIGN="LEFT" CELLPADDING="12" BGCOLOR="#172B45">'
                '<FONT POINT-SIZE="24" COLOR="white"><B>AWS Architecture Overview</B></FONT>'
                f'<BR ALIGN="LEFT"/><FONT POINT-SIZE="12" COLOR="#DBEAFE">'
                f'{len(self.graph.resources):,} resources  |  '
                f'{len(self.graph.relationships):,} relationships  |  '
                f'{counts["region"]:,} region(s)</FONT></TD>'
            )
            label = (
                '<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="10" CELLPADDING="0">'
                f'<TR>{title}</TR><TR>{body}</TR>'
                f'<TR><TD COLSPAN="5">{self._links_table(links)}</TD></TR>'
                '<TR><TD COLSPAN="5" ALIGN="LEFT"><FONT POINT-SIZE="10" COLOR="#64748B">'
                'Panel arrows show hierarchy. Counts cover the entire inventory. Regions and AZs are logical scopes. '
                'See architecture.html for detailed topology.</FONT></TD></TR>'
                '</TABLE>>'
            )
            dot = Digraph("overview", engine="dot", graph_attr={
                "bgcolor": "#F1F5F9", "pad": "0.2", "dpi": "180",
                "fontname": "Arial",
            }, node_attr={"shape": "plain", "fontname": "Arial"})
            dot.node("overview", label=label)
            output = self.output_dir / f"architecture.{self.diagram_format}"
            output.write_bytes(dot.pipe(format=self.diagram_format))
        return output
