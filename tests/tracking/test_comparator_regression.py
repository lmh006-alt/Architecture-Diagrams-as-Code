from copy import deepcopy

import pytest

from aws_diagram.tracking.comparator import compare_snapshots


@pytest.fixture
def route_table_snapshot():
    return {
        "created_at": "2026-12-23T07:59:02+00:00",
        "resources": [
            {
                "id": "rtb-001",
                "name": "diagram-private-rt",
                "type": "route_table",
                "region": "us-east-1",
                "tags": {
                    "Project": "ArchitectureDiagramsAsCode"
                },
                "properties": {
                    "Associations": [
                        {
                            "Main": True,
                            "RouteTableAssociationId": "assoc-001",
                        },
                        {
                            "Main": False,
                            "RouteTableAssociationId": "assoc-002",
                            "SubnetId": "subnet-001",
                        },
                        {
                            "Main": False,
                            "RouteTableAssociationId": "assoc-003",
                            "SubnetId": "subnet-002",
                        },
                    ],
                    "Routes": [
                        {
                            "DestinationCidrBlock": "10.0.0.0/16",
                            "GatewayId": "local",
                        }
                    ],
                    "VpcId": "vpc-001",
                },
            }
        ],
        "relationships": [],
    }


def test_reordered_route_table_associations(
    route_table_snapshot,
):
    old = route_table_snapshot
    new = deepcopy(old)

    associations = new["resources"][0]["properties"]["Associations"]
    associations.reverse()

    result = compare_snapshots(old, new)

    assert result["summary"]["modified"] == 0
    assert result["summary"]["unchanged"] == 1
    assert result["resources"]["modified"] == []


def test_real_association_change(route_table_snapshot):
    old = route_table_snapshot
    new = deepcopy(old)

    associations = new["resources"][0]["properties"]["Associations"]
    associations[1]["SubnetId"] = "subnet-999"

    result = compare_snapshots(old, new)

    assert result["summary"]["modified"] == 1


def test_added_association(route_table_snapshot):
    old = route_table_snapshot
    new = deepcopy(old)

    new["resources"][0]["properties"]["Associations"].append({
        "Main": False,
        "RouteTableAssociationId": "assoc-004",
        "SubnetId": "subnet-003",
    })

    result = compare_snapshots(old, new)

    assert result["summary"]["modified"] == 1


def test_removed_association(route_table_snapshot):
    old = route_table_snapshot
    new = deepcopy(old)

    new["resources"][0]["properties"]["Associations"].pop()

    result = compare_snapshots(old, new)

    assert result["summary"]["modified"] == 1


def test_real_route_change(route_table_snapshot):
    old = route_table_snapshot
    new = deepcopy(old)

    new["resources"][0]["properties"]["Routes"].append({
        "DestinationCidrBlock": "0.0.0.0/0",
        "GatewayId": "igw-001",
    })

    result = compare_snapshots(old, new)

    assert result["summary"]["modified"] == 1


def test_reordered_associations_with_real_change(
    route_table_snapshot,
):
    old = route_table_snapshot
    new = deepcopy(old)

    associations = new["resources"][0]["properties"]["Associations"]
    associations.reverse()

    new["resources"][0]["properties"]["VpcId"] = "vpc-002"

    result = compare_snapshots(old, new)

    assert result["summary"]["modified"] == 1


def test_order_sensitive_property():
    old = {
        "resources": [
            {
                "id": "resource-001",
                "name": "test-resource",
                "type": "ec2",
                "region": "us-east-1",
                "tags": {},
                "properties": {
                    "OrderedValues": ["A", "B", "C"]
                },
            }
        ],
        "relationships": [],
    }

    new = deepcopy(old)
    new["resources"][0]["properties"]["OrderedValues"].reverse()

    result = compare_snapshots(old, new)

    assert result["summary"]["modified"] == 1
