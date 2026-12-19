"""Strict typed Graphify-compatible models for graphify-brain (any role, full agent memory)."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any

VALID_NODE_TYPES = frozenset(
    {
        "pattern",
        "antipattern",
        "decision",
        "fix",
        "preference",
        "component",
        "rule",
        "role",
        "project",
    }
)
VALID_PROVENANCES = frozenset({"EXTRACTED", "INFERRED"})


def utc_now_iso() -> str:
    """Return an ISO-8601 UTC timestamp string."""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


@dataclass(slots=True)
class KnowledgeNode:
    """Role-agnostic node storing patterns, decisions, fixes, preferences, or components."""

    id: str
    node_type: str
    role: str
    category: str
    title: str
    summary: str
    raw_prompt: str = ""
    refined_prompt: str = ""
    source_url: str = ""
    output_preview: str = ""
    project_name: str = ""
    project_url: str = ""
    tags: list[str] = field(default_factory=list)
    lesson_learned: str = ""
    created_at: str = field(default_factory=utc_now_iso)

    def validate(self) -> None:
        """Validate required node invariants."""
        if not self.id.strip():
            raise ValueError("KnowledgeNode.id must be non-empty")
        if self.node_type not in VALID_NODE_TYPES:
            raise ValueError(f"Invalid node_type: {self.node_type}")
        if not self.role.strip() or not self.category.strip():
            raise ValueError("KnowledgeNode role and category must be non-empty")
        if not self.title.strip():
            raise ValueError("KnowledgeNode.title must be non-empty")

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a JSON-compatible dictionary."""
        self.validate()
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> KnowledgeNode:
        """Deserialize and validate a KnowledgeNode from JSON."""
        node = cls(
            id=str(data["id"]),
            node_type=str(data["node_type"]),
            role=str(data["role"]),
            category=str(data["category"]),
            title=str(data["title"]),
            summary=str(data.get("summary", "")),
            raw_prompt=str(data.get("raw_prompt", "")),
            refined_prompt=str(data.get("refined_prompt", "")),
            source_url=str(data.get("source_url", "")),
            output_preview=str(data.get("output_preview", "")),
            project_name=str(data.get("project_name", "")),
            project_url=str(data.get("project_url", "")),
            tags=[str(t) for t in data.get("tags", [])],
            lesson_learned=str(data.get("lesson_learned", "")),
            created_at=str(data.get("created_at", utc_now_iso())),
        )
        node.validate()
        return node


@dataclass(slots=True)
class KnowledgeEdge:
    """Directed edge with EXTRACTED/INFERRED provenance and confidence."""

    source: str
    target: str
    relation: str
    provenance: str = "EXTRACTED"
    confidence: float = 1.0

    def validate(self) -> None:
        """Validate edge invariants."""
        if not self.source.strip() or not self.target.strip():
            raise ValueError("Edge source and target must be non-empty")
        if self.provenance not in VALID_PROVENANCES:
            raise ValueError(f"Invalid provenance: {self.provenance}")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError(f"Confidence must be in [0.0, 1.0], got {self.confidence}")

    def to_dict(self) -> dict[str, Any]:
        """Serialize to a JSON-compatible dictionary."""
        self.validate()
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> KnowledgeEdge:
        """Deserialize and validate a KnowledgeEdge from JSON."""
        edge = cls(
            source=str(data["source"]),
            target=str(data["target"]),
            relation=str(data["relation"]),
            provenance=str(data.get("provenance", "EXTRACTED")),
            confidence=float(data.get("confidence", 1.0)),
        )
        edge.validate()
        return edge


@dataclass(slots=True)
class BrainGraph:
    """Top-level Graphify-compatible knowledge graph."""

    schema_version: str = "1.1.0"
    updated_at: str = field(default_factory=utc_now_iso)
    nodes: list[KnowledgeNode] = field(default_factory=list)
    edges: list[KnowledgeEdge] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Serialize entire graph to JSON-compatible dictionary."""
        return {
            "schema_version": self.schema_version,
            "updated_at": self.updated_at,
            "nodes": [n.to_dict() for n in self.nodes],
            "edges": [e.to_dict() for e in self.edges],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> BrainGraph:
        """Deserialize and validate a BrainGraph from JSON."""
        return cls(
            schema_version=str(data.get("schema_version", "1.1.0")),
            updated_at=str(data.get("updated_at", utc_now_iso())),
            nodes=[KnowledgeNode.from_dict(n) for n in data.get("nodes", [])],
            edges=[KnowledgeEdge.from_dict(e) for e in data.get("edges", [])],
        )


@dataclass(slots=True)
class PortableManifest:
    """Integrity manifest packaged in every laptop-reset bundle."""

    bundle_version: str
    created_at: str
    node_count: int
    edge_count: int
    files: dict[str, str]

    def to_dict(self) -> dict[str, Any]:
        """Serialize manifest to a JSON-compatible dictionary."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PortableManifest:
        """Deserialize PortableManifest from JSON."""
        return cls(
            bundle_version=str(data["bundle_version"]),
            created_at=str(data["created_at"]),
            node_count=int(data["node_count"]),
            edge_count=int(data["edge_count"]),
            files={str(k): str(v) for k, v in data["files"].items()},
        )
