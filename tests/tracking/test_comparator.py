from aws_diagram.core.models import (
    Resource,
    Relationship,
    ArchitectureGraph
)

from aws_diagram.tracking.snapshot import create_snapshot

from aws_diagram.tracking.comparator import (
    compare_snapshots,
    compare_architecture
)


def make_resource(resource_id, resource_type, **properties):
    return Resource(
        id=resource_id,
        name=resource_id,
        type=resource_type,
        region="us-east-1",
        properties=properties
    )


def make_snapshot(resources=None, relationships=None):
    graph = ArchitectureGraph(
        resources=resources or [],
        relationships=relationships or []
    )

    return create_snapshot(graph)


def test_added_resource():
    old = make_snapshot()

    new = make_snapshot([
        make_resource("i-001", "ec2")
    ])

    result = compare_snapshots(old, new)

    assert result["summary"]["added"] == 1
    assert result["resources"]["added"][0]["id"] == "i-001"


def test_removed_resource():
    old = make_snapshot([
        make_resource("rds-001", "rds")
    ])

    new = make_snapshot()

    result = compare_snapshots(old, new)

    assert result["summary"]["removed"] == 1
    assert result["resources"]["removed"][0]["id"] == "rds-001"


def test_modified_resource():
    old = make_snapshot([
        make_resource(
            "i-001", "ec2",
            InstanceType="t3.micro"
        )
    ])

    new = make_snapshot([
        make_resource(
            "i-001", "ec2",
            InstanceType="t3.small"
        )
    ])

    result = compare_snapshots(old, new)

    assert result["summary"]["modified"] == 1

    changes = result["resources"]["modified"][0]["changes"]

    assert changes["properties"]["before"] == {
        "InstanceType": "t3.micro"
    }

    assert changes["properties"]["after"] == {
        "InstanceType": "t3.small"
    }


def test_unchanged_resource():
    resources = [
        make_resource("vpc-001", "vpc")
    ]

    old = make_snapshot(resources)
    new = make_snapshot(resources)

    result = compare_snapshots(old, new)

    assert result["summary"]["added"] == 0
    assert result["summary"]["removed"] == 0
    assert result["summary"]["modified"] == 0
    assert result["summary"]["unchanged"] == 1


def test_relationship_changes():
    resources = [
        make_resource("alb-001", "alb"),
        make_resource("i-001", "ec2"),
        make_resource("rds-001", "rds")
    ]

    old = make_snapshot(
        resources,
        [
            Relationship(
                "i-001", "rds-001", "connects_to"
            )
        ]
    )

    new = make_snapshot(
        resources,
        [
            Relationship(
                "alb-001", "i-001", "targets"
            )
        ]
    )

    result = compare_snapshots(old, new)

    assert result["summary"]["added_relationships"] == 1
    assert result["summary"]["removed_relationships"] == 1

    assert result["relationships"]["added"][0]["type"] == "targets"

    assert result["relationships"]["removed"][0]["type"] == "connects_to"


def test_compare_architecture():
    vpc = make_resource("vpc-001", "vpc")
    ec2 = make_resource("i-001", "ec2")
    alb = make_resource("alb-001", "alb")

    baseline = make_snapshot([vpc])

    previous = make_snapshot([vpc, ec2])

    current = make_snapshot([vpc, ec2, alb])

    result = compare_architecture(
        baseline,
        previous,
        current
    )

    assert result["baseline_comparison"]["summary"]["added"] == 2

    assert result["previous_comparison"]["summary"]["added"] == 1