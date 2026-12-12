from pathlib import Path
import shutil
import diagrams
import tempfile
from diagrams import Diagram, Cluster, Edge
from diagrams.custom import Custom
from diagrams.aws.network import (
    VPC,
    PublicSubnet,
    PrivateSubnet,
    InternetGateway,
    RouteTable
)
from diagrams.aws.storage import S3

from .models import Resource, ArchitectureGraph


ICON_MAPPING = {
    "vpc": VPC,
    "internet_gateway": InternetGateway,
    "route_table": RouteTable,
    "s3": S3
}


EDGE_MAPPING = {
    "contains": {"style": "dashed", "color": "gray"},
    "attached_to": {"style": "solid", "color": "black"},
    "associated_with": {"style": "dashed", "color": "#64748B", "penwidth": "1.5"},
    "routes_to": {        "style": "solid", "color": "#16A34A", "penwidth": "1.5"}
}


def get_resource_icon(
    resource: Resource,
    graph: ArchitectureGraph
):
    if resource.type != "subnet":
        return ICON_MAPPING[resource.type]

    route_table_ids = {
        relationship.target_id
        for relationship in graph.relationships
        if relationship.source_id == resource.id
        and relationship.type == "associated_with"
    }

    for relationship in graph.relationships:
        if (
            relationship.source_id in route_table_ids
            and relationship.type == "routes_to"
        ):
            return PublicSubnet

    return PrivateSubnet


class DiagramGenerator:

    def __init__(
        self,
        graph: ArchitectureGraph,
        output_dir: str = "output",
        diagram_format: str = "png"
    ) -> None:

        self.graph = graph
        self.output_dir = Path(output_dir)
        self.diagram_format = diagram_format
        self.nodes = {}

    def create_node(self, resource: Resource) -> None:
        icon = get_resource_icon(resource, self.graph)

        icon_path = (
            Path(diagrams.__file__).parent.parent
            / icon._icon_dir
            / icon._icon
        )

        if not icon_path.exists():
            raise FileNotFoundError(
                f"Icon not found: {icon_path}"
            )

        cache_dir = Path(tempfile.gettempdir()) / "aws_diagram_icons"
        cache_dir.mkdir(parents=True, exist_ok=True)

        new_path = cache_dir / icon_path.name

        shutil.copy2(icon_path, new_path)

        label = resource.name

        if resource.type == "subnet":
            cidr = resource.properties.get("CidrBlock")
            if cidr:
                label += f"\n{cidr}"

        elif resource.type == "s3":
            versioning = resource.properties.get("Versioning")
            if versioning:
                label += f"\nVersioning: {versioning}"

        self.nodes[resource.id] = Custom(
            label,
            new_path.as_posix()
        )

    def create_nodes(self) -> None:
        grouped_ids = set()

        for vpc in self.graph.resources:
            if vpc.type != "vpc":
                continue

            vpc_cidr = vpc.properties.get("CidrBlock", "")

            with Cluster(
                f"VPC: {vpc.name}\n{vpc_cidr}",
                graph_attr={
                    "labelloc": "t",
                    "bgcolor": "#EAF4FC",
                    "margin": "20"
                }
            ):
                grouped_ids.add(vpc.id)

                subnets_by_az = {}

                for resource in self.graph.resources:
                    if resource.type != "subnet":
                        continue

                    if resource.properties.get("VpcId") != vpc.id:
                        continue

                    az = resource.properties.get(
                        "AvailabilityZone", "Unknown AZ"
                    )

                    subnets_by_az.setdefault(az, []).append(resource)

                for az, subnets in sorted(subnets_by_az.items()):
                    with Cluster(
                        f"Availability Zone: {az}",
                        graph_attr={
                            "labelloc": "t",
                            "bgcolor": "#F5F5F5",
                            "style": "dashed",
                            "margin": "20"
                        }
                    ):
                        for subnet in subnets:
                            self.create_node(subnet)
                            grouped_ids.add(subnet.id)

                for relationship in self.graph.relationships:
                    if relationship.source_id != vpc.id:
                        continue

                    if relationship.type not in (
                        "contains", "attached_to"
                    ):
                        continue

                    for child in self.graph.resources:
                        if child.id != relationship.target_id:
                            continue

                        if child.id not in grouped_ids:
                            self.create_node(child)
                            grouped_ids.add(child.id)

        for resource in self.graph.resources:
            if resource.id not in grouped_ids:
                self.create_node(resource)
                
    def create_edges(self) -> None:
        for relationship in self.graph.relationships:
            if relationship.type == "contains":
                continue

            source = self.nodes.get(relationship.source_id)
            target = self.nodes.get(relationship.target_id)

            if source is None or target is None:
                continue

            attributes = EDGE_MAPPING.get(
                relationship.type, {}
            )

            source >> Edge(
                **attributes
            ) >> target

    def generate(self) -> Path:
        self.output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        filename = self.output_dir / "architecture"
        self.nodes = {}

        graph_attr = {
            "splines": "polyline",
            "nodesep": "0.9",
            "ranksep": "0.8",
            "pad": "0.5",
            "labelloc": "t",
            "fontsize": "20",
            "bgcolor": "white"
        }

        node_attr = {
            "fontsize": "11",
            "width": "1.1",
            "height": "1.1"
        }

        with Diagram(
            "AWS Architecture",
            filename=str(filename),
            outformat=self.diagram_format,
            show=False,
            direction="BT",
            graph_attr=graph_attr,
            node_attr=node_attr
        ):
            self.create_nodes()
            self.create_edges()

        return filename.with_suffix(
            f".{self.diagram_format}"
        )