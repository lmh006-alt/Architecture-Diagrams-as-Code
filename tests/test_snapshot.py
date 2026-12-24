from datetime import datetime, timezone
from aws_diagram.core.models import (
    Resource,
    Relationship,
    ArchitectureGraph
)

from aws_diagram.tracking.snapshot import (
    create_snapshot,
    save_snapshot,
    load_snapshot
)


def make_graph():
    return ArchitectureGraph(
        resources=[
            Resource(
                id="vpc-001",
                name="test-vpc",
                type="vpc",
                region="us-east-1",
                properties={
                    "CidrBlock": "10.0.0.0/16"
                }
            ),
            Resource(
                id="subnet-001",
                name="test-subnet",
                type="subnet",
                region="us-east-1"
            )
        ],
        relationships=[
            Relationship(
                "vpc-001",
                "subnet-001",
                "contains"
            )
        ]
    )


def test_create_snapshot():
    snapshot = create_snapshot(make_graph())

    assert snapshot["schema_version"] == "1.0"
    assert snapshot["created_at"]
    assert snapshot["summary"]["total_resources"] == 2
    assert snapshot["summary"]["total_relationships"] == 1
    assert len(snapshot["resources"]) == 2
    assert len(snapshot["relationships"]) == 1


def test_save_and_load_snapshot(tmp_path):
    snapshot = create_snapshot(make_graph())

    file_path = tmp_path / "snapshot.json"

    saved_path = save_snapshot(snapshot, file_path)

    assert saved_path.exists()
    assert saved_path.stat().st_size > 0

    loaded_snapshot = load_snapshot(saved_path)

    assert loaded_snapshot == snapshot


def test_empty_snapshot():
    snapshot = create_snapshot(ArchitectureGraph())

    assert snapshot["summary"]["total_resources"] == 0
    assert snapshot["summary"]["total_relationships"] == 0
    assert snapshot["resources"] == []
    assert snapshot["relationships"] == []

def test_snapshot_with_datetime(tmp_path):
    creation_date = datetime(
        2026, 12, 18, 10, 30,
        tzinfo=timezone.utc
    )

    graph = ArchitectureGraph(
        resources=[
            Resource(
                id="bucket-001",
                name="test-bucket",
                type="s3",
                region="us-east-1",
                properties={
                    "CreationDate": creation_date
                }
            )
        ]
    )

    snapshot = create_snapshot(graph)

    assert snapshot["resources"][0]["properties"][
        "CreationDate"
    ] == creation_date.isoformat()

    file_path = tmp_path / "snapshot.json"

    save_snapshot(snapshot, file_path)

    assert load_snapshot(file_path) == snapshot