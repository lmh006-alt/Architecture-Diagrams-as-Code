import json
from dataclasses import dataclass
from datetime import date, datetime, timezone
from pathlib import Path

import pytest

from aws_diagram.utils import (
    json_serializer,
    save_json,
    load_json,
)


@dataclass
class SampleResource:
    id: str
    name: str


def test_serialize_dataclass():
    resource = SampleResource(
        id="vpc-001",
        name="test-vpc",
    )

    assert json_serializer(resource) == {
        "id": "vpc-001",
        "name": "test-vpc",
    }


def test_serialize_datetime():
    value = datetime(
        2026, 12, 23, 10, 30,
        tzinfo=timezone.utc,
    )

    assert json_serializer(value) == value.isoformat()


def test_serialize_date():
    value = date(2026, 12, 23)

    assert json_serializer(value) == "2026-12-23"


def test_serialize_path():
    path = Path("output") / "snapshot.json"

    assert json_serializer(path) == str(path)


def test_serialize_unsupported_object():
    with pytest.raises(
        TypeError, match="not JSON serializable"
    ):
        json_serializer(object())


def test_save_json_creates_directory(tmp_path):
    path = tmp_path / "nested" / "data.json"
    data = {"resource": "vpc-001"}

    result = save_json(data, path)

    assert result == path
    assert path.is_file()
    assert json.loads(
        path.read_text(encoding="utf-8")
    ) == data


def test_save_and_load_json(tmp_path):
    path = tmp_path / "snapshot.json"

    data = {
        "resources": [
            {"id": "vpc-001", "type": "vpc"}
        ],
        "relationships": [],
    }

    save_json(data, path)

    assert load_json(path) == data


def test_save_json_unicode(tmp_path):
    path = tmp_path / "unicode.json"
    data = {"name": "Tài nguyên AWS"}

    save_json(data, path)

    assert load_json(path) == data
    assert "Tài nguyên AWS" in path.read_text(
        encoding="utf-8"
    )


def test_save_json_custom_objects(tmp_path):
    path = tmp_path / "custom.json"

    resource = SampleResource(
        id="vpc-001",
        name="test-vpc",
    )

    data = {
        "resource": resource,
        "date": date(2026, 12, 23),
        "path": Path("output"),
    }

    save_json(data, path)

    assert load_json(path) == {
        "resource": {
            "id": "vpc-001",
            "name": "test-vpc",
        },
        "date": "2026-12-23",
        "path": str(Path("output")),
    }


def test_load_missing_json(tmp_path):
    path = tmp_path / "missing.json"

    with pytest.raises(
        FileNotFoundError, match="JSON file not found"
    ):
        load_json(path)


def test_load_invalid_json(tmp_path):
    path = tmp_path / "invalid.json"
    path.write_text("{invalid", encoding="utf-8")

    with pytest.raises(json.JSONDecodeError):
        load_json(path)


def test_save_unsupported_object(tmp_path):
    path = tmp_path / "invalid.json"

    with pytest.raises(
        TypeError, match="not JSON serializable"
    ):
        save_json({"value": object()}, path)
