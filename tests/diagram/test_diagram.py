from aws_diagram.core.models import (
    Resource,
    Relationship,
    ArchitectureGraph
)
from aws_diagram.diagram.graph_builder import GraphBuilder
from aws_diagram.diagram.generator import (
    DiagramGenerator,
    get_resource_icon
)

from diagrams.aws.compute import EC2, Lambda
from diagrams.aws.network import ALB, PublicSubnet, PrivateSubnet
from diagrams.aws.database import RDS
from diagrams.aws.general import General


def test_generate_diagram(tmp_path):
    resources = [
        Resource(
            id="vpc-001",
            name="diagram-test-vpc",
            type="vpc",
            region="us-east-1",
            properties={
                "CidrBlock": "10.0.0.0/16"
            }
        )
    ]

    for i in range(1, 5):
        subnet_type = "public" if i <= 2 else "private"
        subnet_number = i if i <= 2 else i - 2
        az = "us-east-1a" if i % 2 == 1 else "us-east-1b"

        resources.append(
            Resource(
                id=f"subnet-00{i}",
                name=f"diagram-{subnet_type}-{subnet_number}",
                type="subnet",
                region="us-east-1",
                properties={
                    "VpcId": "vpc-001",
                    "AvailabilityZone": az,
                    "CidrBlock": f"10.0.{i}.0/24"
                }
            )
        )

    resources.append(
        Resource(
            id="igw-001",
            name="diagram-test-igw",
            type="internet_gateway",
            region="us-east-1",
            properties={
                "Attachments": [
                    {"VpcId": "vpc-001"}
                ]
            }
        )
    )

    resources.append(
        Resource(
            id="rtb-001",
            name="diagram-public-rt",
            type="route_table",
            region="us-east-1",
            properties={
                "VpcId": "vpc-001",
                "Associations": [
                    {"SubnetId": "subnet-001"},
                    {"SubnetId": "subnet-002"}
                ],
                "Routes": [
                    {
                        "DestinationCidrBlock": "0.0.0.0/0",
                        "GatewayId": "igw-001",
                        "State": "active"
                    }
                ]
            }
        )
    )

    resources.append(
        Resource(
            id="rtb-002",
            name="diagram-private-rt",
            type="route_table",
            region="us-east-1",
            properties={
                "VpcId": "vpc-001",
                "Associations": [
                    {"Main": True},
                    {"SubnetId": "subnet-003"},
                    {"SubnetId": "subnet-004"}
                ]
            }
        )
    )

    resources.append(
        Resource(
            id="bucket-001",
            name="architecture-diagrams",
            type="s3",
            region="us-east-1",
            properties={"Versioning": "Enabled"}
        )
    )

    graph = GraphBuilder(resources).build()

    generator = DiagramGenerator(
        graph,
        output_dir=str(tmp_path)
    )
    output_path = generator.generate()

    assert len(graph.resources) == 9
    assert len(graph.relationships) == 12
    assert output_path.exists()
    assert output_path.stat().st_size > 0

    expected_nodes = {
        resource.id
        for resource in resources
        if resource.type != "vpc"
    }

    assert set(generator.nodes) == expected_nodes


def make_resource(resource_id, resource_type, **properties):
    return Resource(
        id=resource_id,
        name=resource_id,
        type=resource_type,
        region="us-east-1",
        properties=properties
    )


def test_new_resource_icons():
    graph = ArchitectureGraph()

    mappings = {
        "ec2": EC2,
        "alb": ALB,
        "rds": RDS,
        "lambda": Lambda
    }

    for resource_type, expected_icon in mappings.items():
        resource = make_resource(
            resource_type + "-001",
            resource_type
        )

        assert get_resource_icon(
            resource, graph
        ) == expected_icon


def test_unknown_resource_icon():
    resource = make_resource(
        "unknown-001",
        "unknown_service"
    )

    graph = ArchitectureGraph(
        resources=[resource]
    )

    assert get_resource_icon(
        resource, graph
    ) == General


def test_public_private_subnet_icons():
    public_subnet = make_resource(
        "subnet-public",
        "subnet"
    )

    private_subnet = make_resource(
        "subnet-private",
        "subnet"
    )

    graph = ArchitectureGraph(
        resources=[
            public_subnet,
            private_subnet,
            make_resource("rtb-public", "route_table"),
            make_resource("rtb-private", "route_table"),
            make_resource("igw-001", "internet_gateway")
        ],
        relationships=[
            Relationship(
                "subnet-public",
                "rtb-public",
                "associated_with"
            ),
            Relationship(
                "subnet-private",
                "rtb-private",
                "associated_with"
            ),
            Relationship(
                "rtb-public",
                "igw-001",
                "routes_to"
            )
        ]
    )

    assert get_resource_icon(
        public_subnet, graph
    ) == PublicSubnet

    assert get_resource_icon(
        private_subnet, graph
    ) == PrivateSubnet


def test_generate_extended_diagram(tmp_path):
    resources = [
        make_resource(
            "vpc-001", "vpc",
            CidrBlock="10.0.0.0/16"
        ),
        make_resource(
            "subnet-001", "subnet",
            VpcId="vpc-001",
            AvailabilityZone="us-east-1a",
            CidrBlock="10.0.1.0/24"
        ),
        make_resource(
            "i-001", "ec2",
            VpcId="vpc-001",
            SubnetId="subnet-001",
            InstanceType="t3.micro",
            State="running"
        ),
        make_resource(
            "alb-001", "alb",
            VpcId="vpc-001",
            Scheme="internet-facing"
        ),
        make_resource(
            "rds-001", "rds",
            VpcId="vpc-001",
            Engine="mysql",
            DBInstanceClass="db.t3.micro"
        ),
        make_resource(
            "lambda-001", "lambda",
            Runtime="python3.12",
            MemorySize=128
        ),
        make_resource(
            "bucket-001", "s3",
            Versioning="Enabled"
        ),
        make_resource(
            "unknown-001", "unknown_service"
        )
    ]

    relationships = [
        Relationship(
            "alb-001", "i-001", "targets"
        ),
        Relationship(
            "i-001", "rds-001", "connects_to"
        ),
        Relationship(
            "lambda-001", "bucket-001", "depends_on"
        )
    ]

    graph = ArchitectureGraph(
        resources=resources,
        relationships=relationships
    )

    generator = DiagramGenerator(
        graph,
        output_dir=str(tmp_path)
    )

    output_path = generator.generate()

    assert output_path.exists()
    assert output_path.stat().st_size > 0

    expected_nodes = {
        resource.id
        for resource in resources
        if resource.type != "vpc"
    }

    assert set(generator.nodes) == expected_nodes

    assert output_path.read_bytes().startswith(
        b"\x89PNG\r\n\x1a\n"
    )