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
from diagrams.aws.compute import EC2, Lambda
from diagrams.aws.network import ALB
from diagrams.aws.database import RDS
from diagrams.aws.general import General
from ..core.models import Resource, ArchitectureGraph


ICON_MAPPING = {
    "vpc": VPC,
    "internet_gateway": InternetGateway,
    "route_table": RouteTable,
    "s3": S3,
    "ec2": EC2,
    "alb": ALB,
    "rds": RDS,
    "lambda": Lambda
}


EDGE_MAPPING = {
    "contains": {
        "style": "dashed",
        "color": "#94A3B8"
    },
    "attached_to": {
        "style": "solid",
        "color": "#475569",
        "penwidth": "1.5"
    },
    "associated_with": {
        "style": "dashed",
        "color": "#64748B",
        "penwidth": "1.5"
    },
    "routes_to": {
        "style": "solid",
        "color": "#16A34A",
        "penwidth": "2.0"
    },
    "connects_to": {
        "style": "solid",
        "color": "#2563EB",
        "penwidth": "1.5"
    },
    "depends_on": {
        "style": "dashed",
        "color": "#9333EA",
        "penwidth": "1.5"
    },
    "targets": {
        "style": "solid",
        "color": "#EA580C",
        "penwidth": "1.5"
    }
}


def get_resource_icon(
    resource: Resource,
    graph: ArchitectureGraph
):
    if resource.type != "subnet":
        return ICON_MAPPING.get(resource.type, General)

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
        props = resource.properties

        if resource.type == "subnet":
            subnet_type = (
                "Public Subnet"
                if icon == PublicSubnet
                else "Private Subnet"
            )
            label += f"\n{subnet_type}"

            cidr = props.get("CidrBlock")
            if cidr:
                label += f"\n{cidr}"

        elif resource.type == "s3":
            versioning = props.get("Versioning")
            if versioning:
                label += f"\nVersioning: {versioning}"

        elif resource.type == "ec2":
            instance_type = props.get("InstanceType")
            state = props.get("State")

            if isinstance(state, dict):
                state = state.get("Name")

            if instance_type:
                label += f"\n{instance_type}"
            if state:
                label += f"\nState: {state}"

        elif resource.type == "alb":
            scheme = props.get("Scheme")
            if scheme:
                label += f"\n{scheme}"

        elif resource.type == "rds":
            engine = props.get("Engine")
            instance_class = props.get("DBInstanceClass")

            if engine:
                label += f"\nEngine: {engine}"
            if instance_class:
                label += f"\n{instance_class}"

        elif resource.type == "lambda":
            runtime = props.get("Runtime")
            memory = props.get("MemorySize")

            if runtime:
                label += f"\nRuntime: {runtime}"
            if memory:
                label += f"\nMemory: {memory} MB"

        self.nodes[resource.id] = Custom(
            label,
            new_path.as_posix()
        )

    def create_nodes(self) -> None:
        grouped_ids = set()

        resources = sorted(
            self.graph.resources,
            key=lambda r: (r.type, r.name, r.id)
        )

        def add_node(resource):
            if resource.id not in grouped_ids:
                self.create_node(resource)
                grouped_ids.add(resource.id)

        for vpc in resources:
            if vpc.type != "vpc":
                continue

            vpc_cidr = vpc.properties.get("CidrBlock", "")

            with Cluster(
                f"VPC: {vpc.name}\n{vpc_cidr}",
                graph_attr={
                    "labelloc": "t",
                    "bgcolor": "#EAF4FC",
                    "color": "#2563EB",
                    "style": "rounded",
                    "margin": "24",
                    "fontsize": "14"
                }
            ):
                grouped_ids.add(vpc.id)

                subnets_by_az = {}

                for resource in resources:
                    if resource.type != "subnet":
                        continue

                    if resource.properties.get("VpcId") != vpc.id:
                        continue

                    az = resource.properties.get(
                        "AvailabilityZone", "Unknown AZ"
                    )

                    subnets_by_az.setdefault(
                        az, []
                    ).append(resource)

                for az, subnets in sorted(subnets_by_az.items()):

                    with Cluster(
                        f"Availability Zone: {az}",
                        graph_attr={
                            "labelloc": "t",
                            "bgcolor": "#F8FAFC",
                            "color": "#94A3B8",
                            "style": "dashed",
                            "margin": "20"
                        }
                    ):
                        for subnet in subnets:

                            is_public = (
                                get_resource_icon(
                                    subnet, self.graph
                                ) == PublicSubnet
                            )

                            subnet_type = (
                                "Public Subnet"
                                if is_public
                                else "Private Subnet"
                            )

                            cidr = subnet.properties.get(
                                "CidrBlock", ""
                            )

                            with Cluster(
                                f"{subnet_type}: {subnet.name}\n{cidr}",
                                graph_attr={
                                    "labelloc": "t",
                                    "bgcolor": (
                                        "#ECFDF5"
                                        if is_public
                                        else "#EFF6FF"
                                    ),
                                    "color": (
                                        "#16A34A"
                                        if is_public
                                        else "#3B82F6"
                                    ),
                                    "style": "rounded",
                                    "margin": "16"
                                }
                            ):
                                add_node(subnet)

                                for child in resources:
                                    if child.type == "subnet":
                                        continue

                                    if child.properties.get(
                                        "SubnetId"
                                    ) == subnet.id:
                                        add_node(child)

                for child in resources:
                    if child.id in grouped_ids:
                        continue

                    if child.properties.get("VpcId") == vpc.id:
                        add_node(child)

                for relationship in self.graph.relationships:
                    if relationship.source_id != vpc.id:
                        continue

                    if relationship.type not in (
                        "contains", "attached_to"
                    ):
                        continue

                    for child in resources:
                        if child.id == relationship.target_id:
                            add_node(child)

        for resource in resources:
            if resource.id not in grouped_ids:
                add_node(resource)
                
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
            "nodesep": "0.8",
            "ranksep": "1.0",
            "pad": "0.6",
            "labelloc": "t",
            "fontsize": "24",
            "fontname": "Arial",
            "fontcolor": "#1E293B",
            "bgcolor": "white",
            "dpi": "180",
            "compound": "true",
            "newrank": "true"
        }

        node_attr = {
            "fontsize": "11",
            "fontname": "Arial",
            "fontcolor": "#334155",
            "width": "1.2",
            "height": "1.2"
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
