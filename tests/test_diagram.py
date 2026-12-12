from aws_diagram.models import Resource
from aws_diagram.graph_builder import GraphBuilder
from aws_diagram.generator import DiagramGenerator


def test_generate_diagram():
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

    # Tạo 4 Subnet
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

    # Internet Gateway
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

    # Public Route Table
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

    # Private Route Table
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

    # S3 Bucket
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

    generator = DiagramGenerator(graph)
    output_path = generator.generate()

    assert len(graph.resources) == 9
    assert len(graph.relationships) == 12
    assert output_path.exists()
    assert output_path.stat().st_size > 0