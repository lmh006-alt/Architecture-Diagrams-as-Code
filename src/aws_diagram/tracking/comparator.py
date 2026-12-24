import json


def resource_key(resource: dict) -> tuple:
    """Xác định duy nhất một tài nguyên."""

    return (
        resource["region"],
        resource["type"],
        resource["id"]
    )


def relationship_key(relationship: dict) -> tuple:
    """Xác định duy nhất một mối quan hệ."""

    return (
        relationship["source_id"],
        relationship["target_id"],
        relationship["type"]
    )


def normalize_properties(resource_type, properties):
    """Chuẩn hóa thuộc tính không phụ thuộc thứ tự."""

    if resource_type != "route_table":
        return properties

    if not isinstance(properties, dict):
        return properties

    normalized = properties.copy()

    associations = normalized.get("Associations")

    if isinstance(associations, list):
        normalized["Associations"] = sorted(
            associations,
            key=lambda item: json.dumps(
                item,
                sort_keys=True,
                ensure_ascii=False
            )
        )

    return normalized

def compare_fields(old_value, new_value, path=""):
    """Xác định chi tiết các thuộc tính thay đổi."""

    changes = {}

    if isinstance(old_value, dict) and isinstance(new_value, dict):
        keys = set(old_value) | set(new_value)

        for key in sorted(keys):
            current_path = f"{path}.{key}" if path else key

            if key not in old_value:
                changes[current_path] = {
                    "before": None,
                    "after": new_value[key],
                    "change_type": "added"
                }

            elif key not in new_value:
                changes[current_path] = {
                    "before": old_value[key],
                    "after": None,
                    "change_type": "removed"
                }

            else:
                changes.update(
                    compare_fields(
                        old_value[key],
                        new_value[key],
                        current_path
                    )
                )

    elif old_value != new_value:
        changes[path] = {
            "before": old_value,
            "after": new_value,
            "change_type": "modified"
        }

    return changes

def compare_snapshots(old_snapshot: dict, new_snapshot: dict) -> dict:
    """So sánh hai snapshot và phát hiện thay đổi."""

    old_resources = {
        resource_key(resource): resource
        for resource in old_snapshot["resources"]
    }

    new_resources = {
        resource_key(resource): resource
        for resource in new_snapshot["resources"]
    }

    old_keys = set(old_resources)
    new_keys = set(new_resources)

    # Tài nguyên được thêm mới
    added = [
        new_resources[key]
        for key in sorted(new_keys - old_keys)
    ]

    # Tài nguyên bị xóa
    removed = [
        old_resources[key]
        for key in sorted(old_keys - new_keys)
    ]

    # Tài nguyên bị thay đổi
    modified = []

    for key in sorted(old_keys & new_keys):
        old_resource = old_resources[key]
        new_resource = new_resources[key]

        changes = {}
        detailed_changes = {}

        for field in ("name", "tags", "properties"):
            old_value = old_resource.get(field)
            new_value = new_resource.get(field)

            old_compare = old_value
            new_compare = new_value

            if field == "properties":
                old_compare = normalize_properties(
                    old_resource["type"],
                    old_value
                )

                new_compare = normalize_properties(
                    new_resource["type"],
                    new_value
                )

            if old_compare != new_compare:
                changes[field] = {
                    "before": old_value,
                    "after": new_value
                }

                detailed_changes.update(
                    compare_fields(
                        old_compare,
                        new_compare,
                        field
                    )
                )

        if changes:
            modified.append({
                "id": new_resource["id"],
                "name": new_resource["name"],
                "type": new_resource["type"],
                "region": new_resource["region"],
                "changes": changes,
                "detailed_changes": detailed_changes
            })

    # So sánh các mối quan hệ
    old_relationships = {
        relationship_key(relationship): relationship
        for relationship in old_snapshot["relationships"]
    }

    new_relationships = {
        relationship_key(relationship): relationship
        for relationship in new_snapshot["relationships"]
    }

    old_rel_keys = set(old_relationships)
    new_rel_keys = set(new_relationships)

    added_relationships = [
        new_relationships[key]
        for key in sorted(new_rel_keys - old_rel_keys)
    ]

    removed_relationships = [
        old_relationships[key]
        for key in sorted(old_rel_keys - new_rel_keys)
    ]

    return {
        "from_snapshot": old_snapshot.get("created_at"),
        "to_snapshot": new_snapshot.get("created_at"),
        "summary": {
            "added": len(added),
            "removed": len(removed),
            "modified": len(modified),
            "unchanged": len(old_keys & new_keys) - len(modified),
            "added_relationships": len(added_relationships),
            "removed_relationships": len(removed_relationships)
        },
        "resources": {
            "added": added,
            "removed": removed,
            "modified": modified
        },
        "relationships": {
            "added": added_relationships,
            "removed": removed_relationships
        }
    }


def compare_architecture(
    baseline: dict,
    previous: dict,
    current: dict
) -> dict:
    """So sánh hiện tại với Baseline và Previous Snapshot."""

    return {
        "baseline_comparison": compare_snapshots(
            baseline, current
        ),
        "previous_comparison": compare_snapshots(
            previous, current
        )
    }
