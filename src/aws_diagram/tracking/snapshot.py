import json
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from aws_diagram.utils import json_serializer
from aws_diagram.core.models import ArchitectureGraph


def create_snapshot(graph: ArchitectureGraph) -> dict:
    """Tạo snapshot từ đồ thị kiến trúc AWS."""

    resources = sorted(
        [asdict(resource) for resource in graph.resources],
        key=lambda item: (item["region"], item["type"], item["id"])
    )

    relationships = sorted(
        [asdict(relationship) for relationship in graph.relationships],
        key=lambda item: (
            item["source_id"],
            item["target_id"],
            item["type"]
        )
    )

    snapshot = {
        "schema_version": "1.0",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "summary": {
            "total_resources": len(resources),
            "total_relationships": len(relationships)
        },
        "resources": resources,
        "relationships": relationships
    }
    return json.loads(json.dumps(snapshot, default=json_serializer))


def save_snapshot(snapshot: dict, file_path) -> Path:
    """Lưu snapshot thành file JSON."""

    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(
            snapshot,
            file,
            ensure_ascii=False,
            indent=2,
            default=json_serializer
        )

    return path


def load_snapshot(file_path) -> dict:
    """Đọc snapshot từ file JSON."""

    path = Path(file_path)

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)