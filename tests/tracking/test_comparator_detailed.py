from aws_diagram.tracking.comparator import (
    compare_fields,
    compare_snapshots,
)


def test_modified_field():
    result = compare_fields("old", "new", "name")

    assert result == {
        "name": {
            "before": "old",
            "after": "new",
            "change_type": "modified"
        }
    }


def test_unchanged_field():
    assert compare_fields("same", "same", "name") == {}


def test_added_field():
    result = compare_fields({}, {"Name": "EC2"}, "tags")

    assert result == {
        "tags.Name": {
            "before": None,
            "after": "EC2",
            "change_type": "added"
        }
    }


def test_removed_field():
    result = compare_fields({"Name": "EC2"}, {}, "tags")

    assert result == {
        "tags.Name": {
            "before": "EC2",
            "after": None,
            "change_type": "removed"
        }
    }


def test_nested_field():
    old = {"Config": {"MemorySize": 128}}
    new = {"Config": {"MemorySize": 1024}}

    result = compare_fields(old, new, "properties")

    assert result == {
        "properties.Config.MemorySize": {
            "before": 128,
            "after": 1024,
            "change_type": "modified"
        }
    }


def test_list_field():
    result = compare_fields(
        ["a", "b"],
        ["a", "c"],
        "properties.Items"
    )

    assert result == {
        "properties.Items": {
            "before": ["a", "b"],
            "after": ["a", "c"],
            "change_type": "modified"
        }
    }


def test_detailed_snapshot_comparison():
    old_resource = {
        "id": "i-test",
        "name": "EC2",
        "type": "ec2",
        "region": "us-east-1",
        "tags": {"Name": "EC2"},
        "properties": {"InstanceType": "t3.micro"}
    }

    new_resource = {
        **old_resource,
        "properties": {"InstanceType": "t3.small"}
    }

    old_snapshot = {
        "resources": [old_resource],
        "relationships": []
    }

    new_snapshot = {
        "resources": [new_resource],
        "relationships": []
    }

    result = compare_snapshots(old_snapshot, new_snapshot)

    assert result["summary"]["modified"] == 1

    modified = result["resources"]["modified"][0]

    assert "changes" in modified

    assert modified["detailed_changes"] == {
        "properties.InstanceType": {
            "before": "t3.micro",
            "after": "t3.small",
            "change_type": "modified"
        }
    }
def test_detailed_changes_ignore_reordered_associations():
    old = {
        "resources": [
            {
                "id": "rtb-001",
                "name": "test-route-table",
                "type": "route_table",
                "region": "us-east-1",
                "tags": {},
                "properties": {
                    "Associations": [
                        {"SubnetId": "subnet-001"},
                        {"SubnetId": "subnet-002"}
                    ],
                    "VpcId": "vpc-001"
                }
            }
        ],
        "relationships": []
    }

    from copy import deepcopy

    new = deepcopy(old)

    properties = new["resources"][0]["properties"]
    properties["Associations"].reverse()
    properties["VpcId"] = "vpc-002"

    result = compare_snapshots(old, new)

    assert result["summary"]["modified"] == 1

    detailed = result["resources"]["modified"][0]["detailed_changes"]

    assert detailed == {
        "properties.VpcId": {
            "before": "vpc-001",
            "after": "vpc-002",
            "change_type": "modified"
        }
    }