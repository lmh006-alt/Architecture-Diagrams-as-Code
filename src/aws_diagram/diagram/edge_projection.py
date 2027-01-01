from __future__ import annotations

from dataclasses import dataclass, field
from collections import defaultdict

from ..core.models import Relationship

from .hierarchy import HierarchyBuilder
from .layout import LayoutResult, DISPLAY_LIMIT


# ============================================================
# Relationship appearance
# ============================================================

EDGE_STYLES = {
    "routes_to": {
        "color": "#16A34A",
        "label": "Routes to",
    },
    "associated_with": {
        "color": "#64748B",
        "label": "Associated with",
    },
    "configured_in": {
        "color": "#9333EA",
        "label": "Configured in",
    },
    "targets": {
        "color": "#EA580C",
        "label": "Targets",
    },
    "subnet_group_member": {
        "color": "#2563EB",
        "label": "DB Subnet Group",
    },
    "attached_to": {
        "color": "#475569",
        "label": "Attached to",
    },
}

DEFAULT_EDGE_STYLE = {
    "color": "#64748B",
    "label": "Related to",
}


# ============================================================
# External reference
# ============================================================

@dataclass
class ExternalReference:

    id: str
    name: str
    type: str

    member_ids: list[str] = field(
        default_factory=list
    )

    is_group: bool = False

    @property
    def count(self) -> int:

        return len(self.member_ids)


# ============================================================
# Projected edge
# ============================================================

@dataclass
class ProjectedEdge:

    id: str

    source_id: str
    target_id: str

    relationship_type: str

    source_indirect: bool = False
    target_indirect: bool = False

    source_external: bool = False
    target_external: bool = False

    original_relationships: list[Relationship] = field(
        default_factory=list
    )

    @property
    def count(self) -> int:

        return len(self.original_relationships)

    @property
    def is_indirect(self) -> bool:

        return (
            self.source_indirect
            or self.target_indirect
        )

    @property
    def is_external(self) -> bool:

        return (
            self.source_external
            or self.target_external
        )

    @property
    def is_aggregated(self) -> bool:

        return self.count > 1

    @property
    def line_style(self) -> str:

        if self.is_indirect:
            return "dashed"

        return "solid"

    @property
    def color(self) -> str:

        style = EDGE_STYLES.get(
            self.relationship_type,
            DEFAULT_EDGE_STYLE,
        )

        return style["color"]

    @property
    def relationship_label(self) -> str:

        style = EDGE_STYLES.get(
            self.relationship_type
        )

        if style is not None:
            return style["label"]

        return self.relationship_type

    @property
    def count_label(self) -> str:

        if self.count > 1:
            return f"×{self.count}"

        return ""

    def get_original_pairs(
        self,
    ) -> list[tuple[str, str]]:

        return [
            (
                relationship.source_id,
                relationship.target_id,
            )
            for relationship in self.original_relationships
        ]


# ============================================================
# Projection result
# ============================================================

@dataclass
class ProjectionResult:

    scope_id: str
    scope_type: str

    edges: list[ProjectedEdge] = field(
        default_factory=list
    )

    external_references: dict[
        str, ExternalReference
    ] = field(default_factory=dict)

    hidden_relationships: list[Relationship] = field(
        default_factory=list
    )

    structural_relationships: list[Relationship] = field(
        default_factory=list
    )

    scope_relationships: list[Relationship] = field(
        default_factory=list
    )

    warnings: list[str] = field(default_factory=list)

    @property
    def visible_edge_count(self) -> int:

        return len(self.edges)

    @property
    def represented_relationship_count(self) -> int:

        return sum(
            edge.count
            for edge in self.edges
        )

    @property
    def direct_edge_count(self) -> int:

        return sum(
            not edge.is_indirect
            for edge in self.edges
        )

    @property
    def indirect_edge_count(self) -> int:

        return sum(
            edge.is_indirect
            for edge in self.edges
        )

    @property
    def aggregated_edge_count(self) -> int:

        return sum(
            edge.is_aggregated
            for edge in self.edges
        )

    def get_edges_for_node(
        self,
        node_id: str,
    ) -> list[ProjectedEdge]:

        return [
            edge
            for edge in self.edges
            if (
                edge.source_id == node_id
                or edge.target_id == node_id
            )
        ]

    def get_edges_by_type(
        self,
        relationship_type: str,
    ) -> list[ProjectedEdge]:

        return [
            edge
            for edge in self.edges
            if edge.relationship_type == relationship_type
        ]


# ============================================================
# Edge projection engine
# ============================================================

class EdgeProjection:

    STRUCTURAL_TYPES = {
        "contains",
        "attached_to",
    }

    REFERENCE_NAMES = {
        "vpc": "VPC",
        "subnet": "Subnet",
        "internet_gateway": "Internet Gateway",
        "route_table": "Route Table",
        "ec2": "EC2",
        "alb": "ALB",
        "rds": "RDS",
        "lambda": "Lambda",
        "s3": "S3",
    }

    def __init__(
        self,
        hierarchy: HierarchyBuilder,
    ) -> None:

        self.hierarchy = hierarchy
        self.graph = hierarchy.graph

    # ========================================================
    # Collect relationships relevant to the current scope
    # ========================================================

    def _collect_relationships(
        self,
        layout: LayoutResult,
        result: ProjectionResult,
    ) -> list[Relationship]:

        relevant = []

        visible_resources = set(
            layout.resource_to_node
        )

        for relationship in self.graph.relationships:

            source_id = relationship.source_id
            target_id = relationship.target_id

            if (
                source_id not in self.hierarchy.resources
                or target_id not in self.hierarchy.resources
            ):

                result.warnings.append(
                    f"Unknown relationship endpoint: "
                    f"{source_id} -> {target_id}"
                )

                continue

            source_inside = (
                source_id in visible_resources
            )

            target_inside = (
                target_id in visible_resources
            )

            source_is_scope = (
                source_id == layout.scope_id
            )

            target_is_scope = (
                target_id == layout.scope_id
            )

            if not (
                source_inside
                or target_inside
                or source_is_scope
                or target_is_scope
            ):
                continue

            # Containment and VPC attachment are represented
            # through hierarchy and resource information.
            if (
                relationship.type
                in self.STRUCTURAL_TYPES
            ):

                result.structural_relationships.append(
                    relationship
                )

                continue

            # Relationships involving the current container
            # itself remain available in its information tab.
            if source_is_scope or target_is_scope:

                result.scope_relationships.append(
                    relationship
                )

                continue

            # Both endpoints may be hidden under the same
            # visible node, for example two resources in
            # the same collapsed AZ.
            if source_inside and target_inside:

                visible_source = (
                    layout.resource_to_node[source_id]
                )

                visible_target = (
                    layout.resource_to_node[target_id]
                )

                if visible_source == visible_target:

                    result.hidden_relationships.append(
                        relationship
                    )

                    continue

            relevant.append(relationship)

        return relevant

    # ========================================================
    # External reference construction
    # ========================================================

    def _build_external_references(
        self,
        layout: LayoutResult,
        relationships: list[Relationship],
        result: ProjectionResult,
    ) -> dict[str, str]:

        external_by_type = defaultdict(set)

        for relationship in relationships:
            for resource_id in (
                relationship.source_id,
                relationship.target_id,
            ):
                if resource_id in layout.resource_to_node:
                    continue

                resource = self.hierarchy.resources.get(resource_id)

                if resource is not None:
                    external_by_type[resource.type].add(resource_id)

        reference_width = (
            280 if layout.scope_type in {"az", "subnet"}
            else 200
        )

        row_capacity = max(
            1,
            int((layout.width - 40 + 30) / (reference_width + 30)),
        )

        capacity = row_capacity * 2

        members_by_type = {
            resource_type: sorted(
                members,
                key=lambda rid: (
                    self.hierarchy.resources[rid].name or rid,
                    rid,
                ),
            )
            for resource_type, members
            in sorted(external_by_type.items())
        }

        grouped_types = {
            resource_type
            for resource_type, members in members_by_type.items()
            if len(members) > DISPLAY_LIMIT
        }

        def visible_count():
            return sum(
                1 if resource_type in grouped_types else len(members)
                for resource_type, members in members_by_type.items()
            )

        candidates = sorted(
            (
                resource_type
                for resource_type, members in members_by_type.items()
                if len(members) > 1
                and resource_type not in grouped_types
            ),
            key=lambda resource_type: (
                -len(members_by_type[resource_type]),
                resource_type,
            ),
        )

        for resource_type in candidates:
            if visible_count() <= capacity:
                break

            grouped_types.add(resource_type)

        references = []

        for resource_type, members in members_by_type.items():

            if resource_type in grouped_types:

                references.append(
                    ExternalReference(
                        id=(
                            f"external-group:{layout.scope_id}:"
                            f"{resource_type}"
                        ),
                        name=self.REFERENCE_NAMES.get(
                            resource_type,
                            resource_type,
                        ),
                        type=resource_type,
                        member_ids=members,
                        is_group=True,
                    )
                )

            else:

                for resource_id in members:

                    resource = self.hierarchy.resources[resource_id]

                    references.append(
                        ExternalReference(
                            id=f"external:{resource_id}",
                            name=resource.name or resource.id,
                            type=resource.type,
                            member_ids=[resource_id],
                            is_group=False,
                        )
                    )

        if len(references) > capacity:

            references.sort(
                key=lambda reference: (
                    -reference.count,
                    reference.type,
                    reference.name,
                    reference.id,
                )
            )

            retained = references[:capacity - 1]
            overflow = references[capacity - 1:]

            overflow_members = sorted({
                member_id
                for reference in overflow
                for member_id in reference.member_ids
            })

            retained.append(
                ExternalReference(
                    id=f"external-mixed:{layout.scope_id}",
                    name="Other References",
                    type="other",
                    member_ids=overflow_members,
                    is_group=True,
                )
            )

            references = retained

        reference_map = {}
        result.external_references.clear()

        for reference in references:

            result.external_references[reference.id] = reference

            for resource_id in reference.member_ids:

                if resource_id in reference_map:
                    raise ValueError(
                        f"Duplicate external reference: {resource_id}"
                    )

                reference_map[resource_id] = reference.id

        expected_ids = {
            resource_id
            for members in members_by_type.values()
            for resource_id in members
        }

        if set(reference_map) != expected_ids:
            raise ValueError("External reference mapping mismatch")

        return reference_map

    # ========================================================
    # Resolve visible endpoints
    # ========================================================

    def _resolve_endpoint(
        self,
        resource_id: str,
        layout: LayoutResult,
        external_map: dict[str, str],
        result: ProjectionResult,
    ) -> tuple[str, bool, bool]:

        # Resource inside current scope.
        visible_id = layout.resource_to_node.get(
            resource_id
        )

        if visible_id is not None:

            visible_node = layout.nodes[visible_id]

            indirect = (
                visible_node.is_group
                or visible_id != resource_id
            )

            return (
                visible_id,
                indirect,
                False,
            )

        # Resource outside current scope.
        reference_id = external_map.get(
            resource_id
        )

        if reference_id is not None:

            reference = result.external_references[
                reference_id
            ]

            return (
                reference_id,
                reference.is_group,
                True,
            )

        raise ValueError(
            f"Unable to resolve endpoint: {resource_id}"
        )

    # ========================================================
    # Aggregate equivalent relationships
    # ========================================================

    def _aggregate_relationships(
        self,
        layout: LayoutResult,
        relationships: list[Relationship],
        external_map: dict[str, str],
        result: ProjectionResult,
    ) -> list[ProjectedEdge]:

        aggregated = {}

        ordered_relationships = sorted(
            relationships,
            key=lambda relationship: (
                relationship.type,
                relationship.source_id,
                relationship.target_id,
            ),
        )

        for relationship in ordered_relationships:

            (
                source_id,
                source_indirect,
                source_external,
            ) = self._resolve_endpoint(
                relationship.source_id,
                layout,
                external_map,
                result,
            )

            (
                target_id,
                target_indirect,
                target_external,
            ) = self._resolve_endpoint(
                relationship.target_id,
                layout,
                external_map,
                result,
            )

            # Preserve direction and relationship type.
            key = (
                source_id,
                target_id,
                relationship.type,
            )

            if key not in aggregated:

                edge_id = (
                    f"edge:{layout.scope_id}:"
                    f"{len(aggregated)}"
                )

                aggregated[key] = ProjectedEdge(
                    id=edge_id,
                    source_id=source_id,
                    target_id=target_id,
                    relationship_type=relationship.type,
                    source_indirect=source_indirect,
                    target_indirect=target_indirect,
                    source_external=source_external,
                    target_external=target_external,
                )

            edge = aggregated[key]

            edge.source_indirect = (
                edge.source_indirect
                or source_indirect
            )

            edge.target_indirect = (
                edge.target_indirect
                or target_indirect
            )

            edge.original_relationships.append(
                relationship
            )

        return list(aggregated.values())

    # ========================================================
    # Generate projection for a single layout
    # ========================================================

    def project(
        self,
        layout: LayoutResult,
    ) -> ProjectionResult:

        if layout.scope_id not in self.hierarchy.nodes:
            raise ValueError(
                f"Unknown scope: {layout.scope_id}"
            )

        result = ProjectionResult(
            scope_id=layout.scope_id,
            scope_type=layout.scope_type,
        )

        relationships = self._collect_relationships(
            layout,
            result,
        )

        external_map = self._build_external_references(
            layout,
            relationships,
            result,
        )

        result.edges = self._aggregate_relationships(
            layout,
            relationships,
            external_map,
            result,
        )

        self.validate(
            layout,
            result,
            relationships,
        )

        return result

    # ========================================================
    # Generate projections for all scopes
    # ========================================================

    def project_all(
        self,
        layouts: dict[str, LayoutResult],
    ) -> dict[str, ProjectionResult]:

        return {
            scope_id: self.project(layout)
            for scope_id, layout in layouts.items()
        }

    # ========================================================
    # Validate projected relationships
    # ========================================================

    def validate(
        self,
        layout: LayoutResult,
        result: ProjectionResult,
        expected_relationships: list[Relationship],
    ) -> None:

        valid_nodes = (
            set(layout.nodes)
            | set(result.external_references)
        )

        seen_keys = set()

        for edge in result.edges:

            if edge.source_id not in valid_nodes:

                raise ValueError(
                    f"Invalid edge source: "
                    f"{edge.source_id}"
                )

            if edge.target_id not in valid_nodes:

                raise ValueError(
                    f"Invalid edge target: "
                    f"{edge.target_id}"
                )

            if edge.source_id == edge.target_id:

                raise ValueError(
                    f"Unexpected self-loop: {edge.id}"
                )

            if edge.count == 0:

                raise ValueError(
                    f"Empty projected edge: {edge.id}"
                )

            if edge.source_external and edge.target_external:

                raise ValueError(
                    f"Both endpoints outside scope: "
                    f"{edge.id}"
                )

            key = (
                edge.source_id,
                edge.target_id,
                edge.relationship_type,
            )

            if key in seen_keys:

                raise ValueError(
                    f"Duplicate projected edge: {key}"
                )

            seen_keys.add(key)

            for relationship in edge.original_relationships:

                if (
                    relationship.type
                    != edge.relationship_type
                ):

                    raise ValueError(
                        f"Mixed relationship types: "
                        f"{edge.id}"
                    )

        expected = sorted(
            (
                relationship.source_id,
                relationship.target_id,
                relationship.type,
            )
            for relationship in expected_relationships
        )

        actual = sorted(
            (
                relationship.source_id,
                relationship.target_id,
                relationship.type,
            )
            for edge in result.edges
            for relationship in edge.original_relationships
        )

        if actual != expected:

            raise ValueError(
                "Relationship projection mismatch"
            )

        for reference in result.external_references.values():

            if not reference.member_ids:

                raise ValueError(
                    f"Empty external reference: "
                    f"{reference.id}"
                )

            for member_id in reference.member_ids:

                if member_id not in self.hierarchy.resources:

                    raise ValueError(
                        f"Unknown reference member: "
                        f"{member_id}"
                    )