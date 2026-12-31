from __future__ import annotations

from dataclasses import dataclass, field

from ..core.models import ArchitectureGraph, Resource


@dataclass
class HierarchyNode:
    id: str
    name: str
    type: str
    resource: Resource | None = None
    parent_id: str | None = None
    children: list[str] = field(default_factory=list)

    @property
    def expandable(self) -> bool:
        return self.type in {
            "region",
            "vpc",
            "az",
            "subnet",
        }


class HierarchyBuilder:

    def __init__(self, graph: ArchitectureGraph):

        self.graph = graph

        self.nodes: dict[str, HierarchyNode] = {}

        self.resources = {
            resource.id: resource
            for resource in graph.resources
        }

        self.regions: list[str] = []

        self.warnings: list[str] = []

    def add_node(
        self,
        node_id: str,
        name: str,
        node_type: str,
        parent_id: str | None = None,
        resource: Resource | None = None,
    ) -> HierarchyNode:

        if node_id in self.nodes:
            raise ValueError(
                f"Duplicate hierarchy node: {node_id}"
            )

        if parent_id is not None and parent_id not in self.nodes:
            raise ValueError(
                f"Parent not found: {parent_id}"
            )

        node = HierarchyNode(
            id=node_id,
            name=name,
            type=node_type,
            resource=resource,
            parent_id=parent_id,
        )

        self.nodes[node_id] = node

        if parent_id is not None:
            self.nodes[parent_id].children.append(node_id)

        return node

    def get_region_id(self, resource: Resource) -> str:

        region = resource.region or "unknown"

        return f"region:{region}"

    def get_az_id(
        self,
        vpc_id: str,
        availability_zone: str,
    ) -> str:

        return f"az:{vpc_id}:{availability_zone}"

    def add_resource(
        self,
        resource: Resource,
        parent_id: str,
    ) -> None:

        self.add_node(
            node_id=resource.id,
            name=resource.name or resource.id,
            node_type=resource.type,
            parent_id=parent_id,
            resource=resource,
        )

    def build_regions(self) -> None:

        regions = sorted({
            resource.region or "unknown"
            for resource in self.graph.resources
        })

        for region in regions:

            region_id = f"region:{region}"

            self.add_node(
                node_id=region_id,
                name=region,
                node_type="region",
            )

            self.regions.append(region_id)

    def build_vpcs(self) -> None:

        for resource in self.graph.resources:

            if resource.type != "vpc":
                continue

            self.add_resource(
                resource,
                self.get_region_id(resource),
            )

    def build_subnets(self) -> None:

        for resource in self.graph.resources:

            if resource.type != "subnet":
                continue

            properties = resource.properties

            vpc_id = properties.get("VpcId")

            az = (
                properties.get("AvailabilityZone")
                or "Unknown AZ"
            )

            parent = self.nodes.get(vpc_id)

            if parent is None or parent.type != "vpc":

                self.warnings.append(
                    f"Subnet {resource.id}: VPC not found"
                )

                self.add_resource(
                    resource,
                    self.get_region_id(resource),
                )

                continue

            az_id = self.get_az_id(vpc_id, az)

            if az_id not in self.nodes:

                self.add_node(
                    node_id=az_id,
                    name=az,
                    node_type="az",
                    parent_id=vpc_id,
                )

            self.add_resource(resource, az_id)

    def get_vpc_id(
        self,
        resource: Resource,
    ) -> str | None:

        properties = resource.properties

        if resource.type == "internet_gateway":

            attachments = (
                properties.get("Attachments") or []
            )

            for attachment in attachments:

                vpc_id = attachment.get("VpcId")

                if vpc_id in self.nodes:
                    return vpc_id

        elif resource.type == "lambda":

            config = properties.get("VpcConfig") or {}

            return config.get("VpcId")

        elif resource.type == "rds":

            subnet_group = (
                properties.get("DBSubnetGroup") or {}
            )

            return subnet_group.get("VpcId")

        return properties.get("VpcId")

    def build_remaining_resources(self) -> None:

        for resource in self.graph.resources:

            if resource.id in self.nodes:
                continue

            region_id = self.get_region_id(resource)

            # S3 belongs to the regional view.
            if resource.type == "s3":

                self.add_resource(resource, region_id)
                continue

            # EC2 belongs to its subnet.
            if resource.type == "ec2":

                subnet_id = resource.properties.get(
                    "SubnetId"
                )

                subnet = self.nodes.get(subnet_id)

                if subnet and subnet.type == "subnet":

                    self.add_resource(
                        resource,
                        subnet_id,
                    )

                    continue

                self.warnings.append(
                    f"EC2 {resource.id}: subnet not found"
                )

            # VPC-scoped resources.
            vpc_id = self.get_vpc_id(resource)

            vpc = self.nodes.get(vpc_id)

            if vpc and vpc.type == "vpc":

                self.add_resource(
                    resource,
                    vpc_id,
                )

                continue

            if vpc_id:

                self.warnings.append(
                    f"{resource.type} {resource.id}: "
                    f"VPC {vpc_id} not found"
                )

            # Regional or unresolved resources.
            self.add_resource(
                resource,
                region_id,
            )

    def get_children(
        self,
        node_id: str,
    ) -> list[HierarchyNode]:

        node = self.nodes[node_id]

        return [
            self.nodes[child_id]
            for child_id in node.children
        ]

    def get_parent(
        self,
        node_id: str,
    ) -> HierarchyNode | None:

        parent_id = self.nodes[node_id].parent_id

        if parent_id is None:
            return None

        return self.nodes[parent_id]

    def get_ancestors(
        self,
        node_id: str,
    ) -> list[HierarchyNode]:

        ancestors = []

        current = self.get_parent(node_id)

        while current is not None:

            ancestors.append(current)

            current = self.get_parent(current.id)

        return ancestors

    def get_path(
        self,
        node_id: str,
    ) -> list[HierarchyNode]:

        ancestors = self.get_ancestors(node_id)

        return [
            *reversed(ancestors),
            self.nodes[node_id],
        ]

    def get_descendants(
        self,
        node_id: str,
    ) -> list[HierarchyNode]:

        descendants = []

        stack = list(
            reversed(self.nodes[node_id].children)
        )

        while stack:

            current_id = stack.pop()

            current = self.nodes[current_id]

            descendants.append(current)

            stack.extend(
                reversed(current.children)
            )

        return descendants

    def count_resources(
        self,
        node_id: str,
    ) -> int:

        return sum(
            node.resource is not None
            for node in self.get_descendants(node_id)
        )

    def get_visible_ancestor(
        self,
        resource_id: str,
        scope_id: str,
    ) -> HierarchyNode | None:

        if resource_id not in self.nodes:
            return None

        current = self.nodes[resource_id]

        while current.parent_id is not None:

            if current.parent_id == scope_id:
                return current

            current = self.nodes[current.parent_id]

        return None

    def sort_children(self) -> None:

        for node in self.nodes.values():

            node.children.sort(
                key=lambda child_id: (
                    self.nodes[child_id].type,
                    self.nodes[child_id].name,
                    child_id,
                )
            )

    def validate(self) -> None:

        resource_ids = {
            node.id
            for node in self.nodes.values()
            if node.resource is not None
        }

        expected_ids = set(self.resources)

        if resource_ids != expected_ids:

            missing = expected_ids - resource_ids

            raise ValueError(
                f"Missing resources: {missing}"
            )

        for node in self.nodes.values():

            if node.type == "region":
                continue

            if node.parent_id not in self.nodes:

                raise ValueError(
                    f"Invalid parent: {node.id}"
                )

    def build(self) -> HierarchyBuilder:

        self.nodes.clear()
        self.regions.clear()
        self.warnings.clear()

        if len(self.resources) != len(self.graph.resources):
            raise ValueError("Duplicate resource IDs")

        self.build_regions()

        self.build_vpcs()

        self.build_subnets()

        self.build_remaining_resources()

        self.sort_children()

        self.validate()

        return self