import json

from pathlib import Path
from datetime import datetime, date
from dataclasses import asdict, is_dataclass
from typing import Any


def matches_tags(tags: dict[str, str], expected: dict[str, str]) -> bool:
    return all(tags.get(key) == value for key, value in expected.items())


def select_fields(resource: dict, fields) -> dict:
    return {key: resource[key] for key in fields if key in resource}


def json_serializer(obj: Any) -> Any:

    if is_dataclass(obj):
        return asdict(obj)

    if isinstance(obj, (datetime, date)):
        return obj.isoformat()

    if isinstance(obj, Path):
        return str(obj)

    raise TypeError(
        f"Object of type {type(obj).__name__} "
        "is not JSON serializable"
    )


def save_json(
    data: Any,
    file_path: str | Path,
    *,
    indent: int = 4
) -> Path:

    path = Path(file_path)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with path.open("w", encoding="utf-8") as file:
        json.dump(
            data,
            file,
            indent=indent,
            ensure_ascii=False,
            default=json_serializer
        )

    return path


def load_json(file_path: str | Path) -> Any:

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"JSON file not found: {path}"
        )

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)