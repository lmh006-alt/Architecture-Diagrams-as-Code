from dataclasses import dataclass,field
from typing import Any

@dataclass
class Resource:
    id: str
    name: str
    type: str
    region: str
    tags: dict[str, str] = field(default_factory=dict)
    properties: dict[str, Any] = field(default_factory=dict)

@dataclass
class Relationship:
    source_id: str
    target_id: str
    type: str

@dataclass
class ArchitectureGraph:
    resources: list[Resource] = field(default_factory=list)
    relationships: list[Relationship] = field(default_factory=list)