from aws_diagram.core.models import Resource, Relationship
from aws_diagram.diagram.graph_builder import GraphBuilder


# ==================== WEEK 1 ====================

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


# ==================== WEEK 2 ====================

def test_ec2_relationships():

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
            id="i-001",
            name="test-ec2",
            type="ec2",
            region="us-east-1",
            properties={
                "VpcId": "vpc-001",
                "SubnetId": "subnet-001"
            }
        )
    ]

    graph = GraphBuilder(resources).build()

    expected = [
        Relationship("vpc-001", "subnet-001", "contains"),
        Relationship("vpc-001", "i-001", "contains"),
        Relationship("subnet-001", "i-001", "contains")
    ]

    assert len(graph.relationships) == 3

    for relationship in expected:
        assert relationship in graph.relationships


def test_lambda_relationships():

    resources = [
        Resource(
            id="vpc-001",
            name="test-vpc",
            type="vpc",
            region="us-east-1"
        ),
        Resource(
            id="subnet-003",
            name="private-subnet-1",
            type="subnet",
            region="us-east-1"
        ),
        Resource(
            id="subnet-004",
            name="private-subnet-2",
            type="subnet",
            region="us-east-1"
        ),
        Resource(
            id="arn:lambda:001",
            name="test-lambda",
            type="lambda",
            region="us-east-1",
            properties={
                "VpcConfig": {
                    "VpcId": "vpc-001",
                    "SubnetIds": [
                        "subnet-003",
                        "subnet-004"
                    ]
                }
            }
        )
    ]

    graph = GraphBuilder(resources).build()

    expected = [
        Relationship(
            "vpc-001",
            "arn:lambda:001",
            "contains"
        ),
        Relationship(
            "arn:lambda:001",
            "subnet-003",
            "configured_in"
        ),
        Relationship(
            "arn:lambda:001",
            "subnet-004",
            "configured_in"
        )
    ]

    assert len(graph.relationships) == 3

    for relationship in expected:
        assert relationship in graph.relationships


def test_lambda_without_vpc():

    resources = [
        Resource(
            id="arn:lambda:001",
            name="standalone-lambda",
            type="lambda",
            region="us-east-1",
            properties={
                "Runtime": "python3.12"
            }
        )
    ]

    graph = GraphBuilder(resources).build()

    assert len(graph.resources) == 1
    assert graph.relationships == []


def test_alb_relationships():

    resources = [
        Resource(
            id="vpc-001",
            name="test-vpc",
            type="vpc",
            region="us-east-1"
        ),
        Resource(
            id="subnet-001",
            name="public-subnet-1",
            type="subnet",
            region="us-east-1"
        ),
        Resource(
            id="subnet-002",
            name="public-subnet-2",
            type="subnet",
            region="us-east-1"
        ),
        Resource(
            id="i-001",
            name="test-ec2-1",
            type="ec2",
            region="us-east-1"
        ),
        Resource(
            id="i-002",
            name="test-ec2-2",
            type="ec2",
            region="us-east-1"
        ),
        Resource(
            id="arn:alb:001",
            name="test-alb",
            type="alb",
            region="us-east-1",
            properties={
                "VpcId": "vpc-001",
                "AvailabilityZones": [
                    {"SubnetId": "subnet-001"},
                    {"SubnetId": "subnet-002"}
                ],
                "TargetGroups": [
                    {
                        "TargetType": "instance",
                        "TargetHealthDescriptions": [
                            {"Target": {"Id": "i-001"}},
                            {"Target": {"Id": "i-002"}}
                        ]
                    }
                ]
            }
        )
    ]

    graph = GraphBuilder(resources).build()

    expected = [
        Relationship(
            "vpc-001", "arn:alb:001", "contains"
        ),
        Relationship(
            "arn:alb:001", "subnet-001", "configured_in"
        ),
        Relationship(
            "arn:alb:001", "subnet-002", "configured_in"
        ),
        Relationship(
            "arn:alb:001", "i-001", "targets"
        ),
        Relationship(
            "arn:alb:001", "i-002", "targets"
        )
    ]

    assert len(graph.relationships) == 5

    for relationship in expected:
        assert relationship in graph.relationships


def test_alb_lambda_target():

    resources = [
        Resource(
            id="arn:lambda:001",
            name="test-lambda",
            type="lambda",
            region="us-east-1"
        ),
        Resource(
            id="arn:alb:001",
            name="test-alb",
            type="alb",
            region="us-east-1",
            properties={
                "TargetGroups": [
                    {
                        "TargetType": "lambda",
                        "TargetHealthDescriptions": [
                            {
                                "Target": {
                                    "Id": "arn:lambda:001"
                                }
                            }
                        ]
                    }
                ]
            }
        )
    ]

    graph = GraphBuilder(resources).build()

    assert graph.relationships == [
        Relationship(
            "arn:alb:001",
            "arn:lambda:001",
            "targets"
        )
    ]


def test_rds_relationships():

    resources = [
        Resource(
            id="vpc-001",
            name="test-vpc",
            type="vpc",
            region="us-east-1"
        ),
        Resource(
            id="subnet-003",
            name="private-subnet-1",
            type="subnet",
            region="us-east-1"
        ),
        Resource(
            id="subnet-004",
            name="private-subnet-2",
            type="subnet",
            region="us-east-1"
        ),
        Resource(
            id="arn:rds:001",
            name="test-rds",
            type="rds",
            region="us-east-1",
            properties={
                "DBSubnetGroup": {
                    "VpcId": "vpc-001",
                    "Subnets": [
                        {
                            "SubnetIdentifier": "subnet-003"
                        },
                        {
                            "SubnetIdentifier": "subnet-004"
                        }
                    ]
                }
            }
        )
    ]

    graph = GraphBuilder(resources).build()

    expected = [
        Relationship(
            "vpc-001",
            "arn:rds:001",
            "contains"
        ),
        Relationship(
            "arn:rds:001",
            "subnet-003",
            "subnet_group_member"
        ),
        Relationship(
            "arn:rds:001",
            "subnet-004",
            "subnet_group_member"
        )
    ]

    assert len(graph.relationships) == 3

    for relationship in expected:
        assert relationship in graph.relationships


def test_duplicate_relationships():

    resources = [
        Resource(
            id="i-001",
            name="test-ec2",
            type="ec2",
            region="us-east-1"
        ),
        Resource(
            id="arn:alb:001",
            name="test-alb",
            type="alb",
            region="us-east-1",
            properties={
                "TargetGroups": [
                    {
                        "TargetType": "instance",
                        "TargetHealthDescriptions": [
                            {"Target": {"Id": "i-001"}},
                            {"Target": {"Id": "i-001"}}
                        ]
                    }
                ]
            }
        )
    ]

    graph = GraphBuilder(resources).build()

    assert graph.relationships == [
        Relationship(
            "arn:alb:001",
            "i-001",
            "targets"
        )
    ]


def test_missing_alb_target():

    resources = [
        Resource(
            id="arn:alb:001",
            name="test-alb",
            type="alb",
            region="us-east-1",
            properties={
                "TargetGroups": [
                    {
                        "TargetType": "instance",
                        "TargetHealthDescriptions": [
                            {"Target": {"Id": "i-999"}}
                        ]
                    }
                ]
            }
        )
    ]

    graph = GraphBuilder(resources).build()

    assert len(graph.resources) == 1
    assert graph.relationships == []