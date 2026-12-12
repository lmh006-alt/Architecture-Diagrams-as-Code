from aws_diagram.models import Resource, Relationship
from aws_diagram.graph_builder import GraphBuilder


def test_build_relationships():
    resources = [
        Resource(
            id="vpc-001",
            name="test-vpc",
            type="vpc",
            region="us-east-1"
        ),
        Resource(
            id="subnet-001",
            name="public-subnet",
            type="subnet",
            region="us-east-1",
            properties={"VpcId": "vpc-001"}
        ),
        Resource(
            id="subnet-002",
            name="private-subnet",
            type="subnet",
            region="us-east-1",
            properties={"VpcId": "vpc-001"}
        ),
        Resource(
            id="igw-001",
            name="test-igw",
            type="internet_gateway",
            region="us-east-1",
            properties={
                "Attachments": [
                    {"VpcId": "vpc-001"}
                ]
            }
        ),
        Resource(
            id="rtb-001",
            name="public-rt",
            type="route_table",
            region="us-east-1",
            properties={
                "VpcId": "vpc-001",
                "Associations": [
                    {"SubnetId": "subnet-001"}
                ],
                "Routes": [
                    {
                        "DestinationCidrBlock": "0.0.0.0/0",
                        "GatewayId": "igw-001",
                        "State": "active"
                    }
                ]
            }
        ),
        Resource(
            id="rtb-002",
            name="private-rt",
            type="route_table",
            region="us-east-1",
            properties={
                "VpcId": "vpc-001",
                "Associations": [
                    {"Main": True}
                ],
                "Routes": [
                    {
                        "GatewayId": "local",
                        "State": "active"
                    }
                ]
            }
        )
    ]

    graph = GraphBuilder(resources).build()

    expected = [
        Relationship("vpc-001", "subnet-001", "contains"),
        Relationship("vpc-001", "subnet-002", "contains"),
        Relationship("vpc-001", "igw-001", "attached_to"),
        Relationship("vpc-001", "rtb-001", "contains"),
        Relationship("vpc-001", "rtb-002", "contains"),
        Relationship("subnet-001", "rtb-001", "associated_with"),
        Relationship("subnet-002", "rtb-002", "associated_with"),
        Relationship("rtb-001", "igw-001", "routes_to")
    ]

    assert len(graph.resources) == 6
    assert len(graph.relationships) == 8

    for relationship in expected:
        assert relationship in graph.relationships
def test_empty_graph():
    graph = GraphBuilder([]).build()

    assert graph.resources == []
    assert graph.relationships == []

def test_missing_resource():
    resources = [
        Resource(
            id="subnet-001",
            name="test-subnet",
            type="subnet",
            region="us-east-1",
            properties={"VpcId": "vpc-999"}
        )
    ]

    graph = GraphBuilder(resources).build()

    assert len(graph.resources) == 1
    assert graph.relationships == []