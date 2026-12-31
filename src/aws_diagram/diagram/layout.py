from __future__ import annotations

from dataclasses import dataclass, field
from collections import defaultdict

from .hierarchy import HierarchyBuilder, HierarchyNode


# ============================================================
# Layout configuration
# ============================================================

CANVAS_WIDTH = 1200
CANVAS_HEIGHT = 900

DISPLAY_LIMIT = 4

OUTER_PADDING = 30
HEADER_HEIGHT = 60

SECTION_GAP = 45
GROUP_GAP = 36

GROUP_PADDING = 20
GROUP_HEADER_HEIGHT = 36

NODE_WIDTH = 200
NODE_HEIGHT = 110

NODE_GAP_X = 64
NODE_GAP_Y = 36


# ============================================================
# Geometry
# ============================================================

@dataclass(frozen=True)
class Point:
    x: float
    y: float


@dataclass(frozen=True)
class Rectangle:
    x: float
    y: float
    width: float
    height: float

    @property
    def left(self) -> float:
        return self.x

    @property
    def right(self) -> float:
        return self.x + self.width

    @property
    def top(self) -> float:
        return self.y

    @property
    def bottom(self) -> float:
        return self.y + self.height

    @property
    def center_x(self) -> float:
        return self.x + self.width / 2

    @property
    def center_y(self) -> float:
        return self.y + self.height / 2

    @property
    def center(self) -> Point:
        return Point(self.center_x, self.center_y)

    def get_ports(self) -> dict[str, Point]:

        return {
            "top": Point(
                self.center_x,
                self.top,
            ),
            "bottom": Point(
                self.center_x,
                self.bottom,
            ),
            "left": Point(
                self.left,
                self.center_y,
            ),
            "right": Point(
                self.right,
                self.center_y,
            ),
        }

    def expand(self, margin: float) -> Rectangle:

        return Rectangle(
            x=self.x - margin,
            y=self.y - margin,
            width=self.width + margin * 2,
            height=self.height + margin * 2,
        )

    def intersects(self, other: Rectangle) -> bool:

        return not (
            self.right <= other.left
            or self.left >= other.right
            or self.bottom <= other.top
            or self.top >= other.bottom
        )

    def contains(self, other: Rectangle) -> bool:

        return (
            self.left <= other.left
            and self.right >= other.right
            and self.top <= other.top
            and self.bottom >= other.bottom
        )


# ============================================================
# Layout models
# ============================================================

@dataclass
class LayoutNode:

    id: str
    name: str
    type: str
    bounds: Rectangle

    member_ids: list[str] = field(default_factory=list)

    is_group: bool = False
    expandable: bool = False

    @property
    def count(self) -> int:
        return len(self.member_ids)

    @property
    def ports(self) -> dict[str, Point]:
        return self.bounds.get_ports()


@dataclass
class LayoutGroup:

    id: str
    title: str
    bounds: Rectangle

    nodes: list[LayoutNode] = field(default_factory=list)


@dataclass
class LayoutSection:

    id: str
    title: str
    bounds: Rectangle

    groups: list[LayoutGroup] = field(default_factory=list)


@dataclass
class LayoutResult:

    scope_id: str
    scope_type: str
    scope_name: str

    width: int
    height: int

    sections: list[LayoutSection] = field(
        default_factory=list
    )

    nodes: dict[str, LayoutNode] = field(
        default_factory=dict
    )

    resource_to_node: dict[str, str] = field(
        default_factory=dict
    )

    warnings: list[str] = field(default_factory=list)

    def get_node(
        self,
        node_id: str,
    ) -> LayoutNode | None:

        return self.nodes.get(node_id)

    def get_visible_node(
        self,
        resource_id: str,
    ) -> LayoutNode | None:

        node_id = self.resource_to_node.get(resource_id)

        if node_id is None:
            return None

        return self.nodes.get(node_id)

    def get_obstacles(self) -> list[Rectangle]:

        return [
            node.bounds
            for node in self.nodes.values()
        ]


# ============================================================
# Layout engine
# ============================================================

class LayoutEngine:

    GROUP_TITLES = {
        "vpc": "Virtual Private Clouds",
        "s3": "S3 Buckets",
        "lambda": "Lambda Functions",
        "internet_gateway": "Internet Gateways",
        "route_table": "Route Tables",
        "alb": "Application Load Balancers",
        "rds": "RDS Databases",
        "az": "Availability Zones",
        "public_subnet": "Public Subnets",
        "private_subnet": "Private Subnets",
        "unknown_subnet": "Unclassified Subnets",
        "ec2": "EC2 Instances",
        "other": "Other Resources",
    }

    def __init__(
        self,
        hierarchy: HierarchyBuilder,
    ) -> None:

        self.hierarchy = hierarchy
        self.graph = hierarchy.graph

        self.subnet_route_tables = {}
        self.public_route_tables = set()

        self._index_relationships()

    # ========================================================
    # Relationship indexing
    # ========================================================

    def _index_relationships(self) -> None:

        for relationship in self.graph.relationships:

            if relationship.type == "associated_with":

                self.subnet_route_tables[
                    relationship.source_id
                ] = relationship.target_id

            elif relationship.type == "routes_to":

                target = self.hierarchy.resources.get(
                    relationship.target_id
                )

                if (
                    target is not None
                    and target.type == "internet_gateway"
                ):

                    self.public_route_tables.add(
                        relationship.source_id
                    )

    # ========================================================
    # Subnet classification
    # ========================================================

    def classify_subnet(
        self,
        subnet: HierarchyNode,
    ) -> str:

        route_table_id = self.subnet_route_tables.get(
            subnet.id
        )

        if route_table_id is None:
            return "unknown_subnet"

        route_table = self.hierarchy.resources.get(
            route_table_id
        )

        if route_table is None:
            return "unknown_subnet"

        if route_table_id in self.public_route_tables:
            return "public_subnet"

        routes = route_table.properties.get("Routes")

        if not isinstance(routes, list):
            return "unknown_subnet"

        # Check raw route data even when the Internet Gateway
        # is missing from the collected resource inventory.
        for route in routes:

            gateway_id = route.get("GatewayId") or ""

            if (
                gateway_id.startswith("igw-")
                and route.get("State") == "active"
            ):
                return "public_subnet"

        if not routes:
            return "unknown_subnet"

        return "private_subnet"

    # ========================================================
    # Group resources by type
    # ========================================================

    def _group_children(
        self,
        scope: HierarchyNode,
    ) -> dict[str, list[HierarchyNode]]:

        groups = defaultdict(list)

        children = self.hierarchy.get_children(
            scope.id
        )

        for child in children:

            if child.type == "subnet":

                group_type = self.classify_subnet(
                    child
                )

            else:
                group_type = child.type

            groups[group_type].append(child)

        for members in groups.values():

            members.sort(
                key=lambda node: (
                    node.name.lower(),
                    node.id,
                )
            )

        return dict(groups)

    # ========================================================
    # Fixed layout rules
    # ========================================================

    def _get_section_rules(
        self,
        scope_type: str,
    ) -> list[tuple[str, str, list[str], float]]:

        if scope_type == "region":

            return [
                (
                    "vpc_area",
                    "Virtual Private Clouds",
                    ["vpc"],
                    0.55,
                ),
                (
                    "regional_services",
                    "Regional Services",
                    ["s3", "lambda"],
                    0.45,
                ),
            ]

        if scope_type == "vpc":

            return [
                (
                    "network",
                    "Network",
                    [
                        "internet_gateway",
                        "route_table",
                    ],
                    0.33,
                ),
                (
                    "availability_zones",
                    "Availability Zones",
                    ["az"],
                    0.34,
                ),
                (
                    "shared_services",
                    "Shared Services",
                    [
                        "alb",
                        "rds",
                        "lambda",
                    ],
                    0.33,
                ),
            ]

        if scope_type == "az":

            return [
                (
                    "subnets",
                    "Subnets",
                    [
                        "public_subnet",
                        "private_subnet",
                    ],
                    0.65,
                ),
                (
                    "unclassified_subnets",
                    "Unclassified Subnets",
                    ["unknown_subnet"],
                    0.35,
                ),
            ]

        if scope_type == "subnet":

            return [
                (
                    "compute",
                    "Compute",
                    ["ec2"],
                    1.0,
                ),
            ]

        raise ValueError(
            f"Unsupported layout scope: {scope_type}"
        )

    # ========================================================
    # Section planning
    # ========================================================

    def _prepare_sections(
        self,
        scope: HierarchyNode,
        groups: dict[str, list[HierarchyNode]],
    ) -> list[tuple[str, str, list[str], float]]:

        rules = self._get_section_rules(
            scope.type
        )

        active_sections = []
        assigned_types = set()

        for section_id, title, types, weight in rules:

            active_types = [
                resource_type
                for resource_type in types
                if groups.get(resource_type)
            ]

            if not active_types:
                continue

            active_sections.append(
                (
                    section_id,
                    title,
                    active_types,
                    weight,
                )
            )

            assigned_types.update(active_types)

        # Preserve resources whose parent information is
        # missing or whose type is not part of the normal
        # layout for this scope.
        remaining_types = sorted(
            set(groups) - assigned_types
        )

        if remaining_types:

            other_resources = []

            for resource_type in remaining_types:

                other_resources.extend(
                    groups[resource_type]
                )

            groups["other"] = sorted(
                other_resources,
                key=lambda node: (
                    node.type,
                    node.name,
                    node.id,
                ),
            )

            active_sections.append(
                (
                    "other_resources",
                    "Other Resources",
                    ["other"],
                    0.25,
                )
            )

        return active_sections

    # ========================================================
    # Node positioning
    # ========================================================

    def _calculate_node_positions(
        self,
        bounds: Rectangle,
        count: int,
        scope_type: str = "",
    ) -> list[Rectangle]:

        if count == 0:
            return []

        if count > DISPLAY_LIMIT:
            raise ValueError(
                "Resources must be grouped before positioning"
            )

        available_width = (
            bounds.width - GROUP_PADDING * 2
        )

        available_height = (
            bounds.height
            - GROUP_HEADER_HEIGHT
            - GROUP_PADDING
        )

        if available_width <= 0 or available_height <= 0:
            raise ValueError(
                "Insufficient space for layout nodes"
            )

        columns = 1 if count == 1 else 2
        rows = 1 if count <= 2 else 2

        gap_x = min(
            NODE_GAP_X,
            available_width * 0.12,
        )

        gap_y = min(
            NODE_GAP_Y,
            available_height * 0.15,
        )

        large_nodes = scope_type in {"az", "subnet"}

        node_width = min(
            280 if large_nodes else NODE_WIDTH,
            (
                available_width
                - (columns - 1) * gap_x
            ) / columns,
        )

        node_height = min(
            150 if large_nodes else NODE_HEIGHT,
            (
                available_height
                - (rows - 1) * gap_y
            ) / rows,
        )

        center_x = bounds.center_x

        center_y = (
            bounds.y
            + GROUP_HEADER_HEIGHT
            + available_height / 2
        )

        offset_x = (node_width + gap_x) / 2
        offset_y = (node_height + gap_y) / 2

        if count == 1:

            centers = [
                (center_x, center_y),
            ]

        elif count == 2:

            centers = [
                (center_x - offset_x, center_y),
                (center_x + offset_x, center_y),
            ]

        elif count == 3:

            centers = [
                (
                    center_x - offset_x,
                    center_y - offset_y,
                ),
                (
                    center_x + offset_x,
                    center_y - offset_y,
                ),
                (
                    center_x,
                    center_y + offset_y,
                ),
            ]

        else:

            centers = [
                (
                    center_x - offset_x,
                    center_y - offset_y,
                ),
                (
                    center_x + offset_x,
                    center_y - offset_y,
                ),
                (
                    center_x - offset_x,
                    center_y + offset_y,
                ),
                (
                    center_x + offset_x,
                    center_y + offset_y,
                ),
            ]

        return [
            Rectangle(
                x=x - node_width / 2,
                y=y - node_height / 2,
                width=node_width,
                height=node_height,
            )
            for x, y in centers
        ]

    # ========================================================
    # Create individual nodes or aggregated groups
    # ========================================================

    def _create_group_nodes(
        self,
        group: LayoutGroup,
        group_type: str,
        members: list[HierarchyNode],
        result: LayoutResult,
    ) -> None:

        if not members:
            return

        if len(members) > DISPLAY_LIMIT:

            positions = self._calculate_node_positions(
                group.bounds,
                1,
                result.scope_type,
            )

            node_id = (
                f"group:{result.scope_id}:{group_type}"
            )

            node = LayoutNode(
                id=node_id,
                name=self.GROUP_TITLES.get(
                    group_type,
                    group_type,
                ),
                type=group_type,
                bounds=positions[0],
                member_ids=[
                    member.id
                    for member in members
                ],
                is_group=True,
                expandable=True,
            )

            group.nodes.append(node)

            result.nodes[node.id] = node

            for member in members:

                self._register_visible_resources(
                    member,
                    node.id,
                    result,
                )

            return

        positions = self._calculate_node_positions(
            group.bounds,
            len(members),
            result.scope_type,
        )

        for member, position in zip(
            members,
            positions,
        ):

            node = LayoutNode(
                id=member.id,
                name=member.name,
                type=member.type,
                bounds=position,
                member_ids=[member.id],
                is_group=False,
                expandable=member.expandable,
            )

            group.nodes.append(node)

            result.nodes[node.id] = node

            self._register_visible_resources(
                member,
                node.id,
                result,
            )

    # ========================================================
    # Map hidden resources to their visible representative
    # ========================================================

    def _register_visible_resources(
        self,
        member: HierarchyNode,
        visible_node_id: str,
        result: LayoutResult,
    ) -> None:

        result.resource_to_node[
            member.id
        ] = visible_node_id

        descendants = self.hierarchy.get_descendants(
            member.id
        )

        for descendant in descendants:

            result.resource_to_node[
                descendant.id
            ] = visible_node_id

    # ========================================================
    # Build a section
    # ========================================================

    def _build_section(
        self,
        section: LayoutSection,
        group_types: list[str],
        groups: dict[str, list[HierarchyNode]],
        result: LayoutResult,
    ) -> None:

        count = len(group_types)

        if count == 0:
            return

        available_width = (
            section.bounds.width
            - GROUP_GAP * (count - 1)
        )

        group_width = available_width / count

        for index, group_type in enumerate(group_types):

            x = (
                section.bounds.x
                + index * (group_width + GROUP_GAP)
            )

            bounds = Rectangle(
                x=x,
                y=section.bounds.y,
                width=group_width,
                height=section.bounds.height,
            )

            group = LayoutGroup(
                id=f"{section.id}:{group_type}",
                title=self.GROUP_TITLES.get(
                    group_type,
                    group_type,
                ),
                bounds=bounds,
            )

            self._create_group_nodes(
                group=group,
                group_type=group_type,
                members=groups[group_type],
                result=result,
            )

            section.groups.append(group)

    # ========================================================
    # Main layout generation
    # ========================================================

    def build(
        self,
        scope_id: str,
    ) -> LayoutResult:

        scope = self.hierarchy.nodes.get(scope_id)

        if scope is None:
            raise ValueError(
                f"Scope not found: {scope_id}"
            )

        if not scope.expandable:
            raise ValueError(
                f"Not an expandable scope: {scope_id}"
            )

        result = LayoutResult(
            scope_id=scope.id,
            scope_type=scope.type,
            scope_name=scope.name,
            width=CANVAS_WIDTH,
            height=CANVAS_HEIGHT,
        )

        groups = self._group_children(scope)

        sections = self._prepare_sections(
            scope,
            groups,
        )

        if not sections:
            return result

        # Reserve space for external references.
        reference_top = 0
        reference_bottom = 0

        if scope.type in {"az", "subnet"}:
            reference_top = 140
            reference_bottom = 140

        available_height = (
            CANVAS_HEIGHT
            - HEADER_HEIGHT
            - OUTER_PADDING * 2
            - SECTION_GAP * (len(sections) - 1)
            - reference_top
            - reference_bottom
        )

        available_width = (
            CANVAS_WIDTH
            - OUTER_PADDING * 2
        )

        total_weight = sum(
            section[3]
            for section in sections
        )

        current_y = (
            HEADER_HEIGHT
            + OUTER_PADDING
            + reference_top
        )

        for section_id, title, types, weight in sections:

            section_height = (
                available_height * weight / total_weight
            )

            section = LayoutSection(
                id=section_id,
                title=title,
                bounds=Rectangle(
                    x=OUTER_PADDING,
                    y=current_y,
                    width=available_width,
                    height=section_height,
                ),
            )

            self._build_section(
                section=section,
                group_types=types,
                groups=groups,
                result=result,
            )

            result.sections.append(section)

            current_y += section_height + SECTION_GAP

        self.validate(result)

        return result

    # ========================================================
    # Generate layouts for every expandable scope
    # ========================================================

    def build_all(self) -> dict[str, LayoutResult]:

        layouts = {}

        for node in self.hierarchy.nodes.values():

            if node.expandable:

                layouts[node.id] = self.build(
                    node.id
                )

        return layouts

    # ========================================================
    # Layout validation
    # ========================================================

    def validate(
        self,
        result: LayoutResult,
    ) -> None:

        canvas = Rectangle(
            x=0,
            y=0,
            width=result.width,
            height=result.height,
        )

        nodes = list(result.nodes.values())

        for section in result.sections:

            if not canvas.contains(section.bounds):
                raise ValueError(
                    f"Section outside canvas: {section.id}"
                )

            for group in section.groups:

                if len(group.nodes) > DISPLAY_LIMIT:
                    raise ValueError(
                        f"Display limit exceeded: {group.id}"
                    )

                for node in group.nodes:

                    if not group.bounds.contains(
                        node.bounds
                    ):
                        raise ValueError(
                            f"Node outside group: {node.id}"
                        )

        for index, node in enumerate(nodes):

            if not canvas.contains(node.bounds):
                raise ValueError(
                    f"Node outside canvas: {node.id}"
                )

            for other in nodes[index + 1:]:

                if node.bounds.intersects(
                    other.bounds
                ):
                    raise ValueError(
                        f"Overlapping nodes: "
                        f"{node.id} and {other.id}"
                    )

        descendants = self.hierarchy.get_descendants(
            result.scope_id
        )

        for descendant in descendants:

            if descendant.id not in result.resource_to_node:
                raise ValueError(
                    f"Unrepresented resource: "
                    f"{descendant.id}"
                )