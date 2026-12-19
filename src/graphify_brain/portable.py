"""SHA-256 verified portable export/import for zero-retraining 6-month laptop resets."""

from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

from graphify_brain.models import BrainGraph, PortableManifest, utc_now_iso
from graphify_brain.vault import GraphBrain

PORTABLE_ITEMS: tuple[str, ...] = (
    "GEMINI.md",
    "rules.md",
    "AGENTS.md",
    "MEMORY.md",
    "SKILL.md",
    "SKILLS_CATALOG.md",
    "graphify-out",
)


def sha256_bytes(data: bytes) -> str:
    """Compute hex-encoded SHA-256 digest."""
    return hashlib.sha256(data).hexdigest()


def export_bundle(root_dir: Path, output_zip: Path) -> PortableManifest:
    """Package brain, agent context, project recaps, rules, and skill into a SHA-256 ZIP."""
    # Ensure AGENT_CONTEXT.md is fresh before exporting if a graph exists.
    graph_dir = root_dir / "graphify-out"
    if (graph_dir / "graph.json").exists():
        GraphBrain(graph_dir).generate_agent_context()

    files_to_pack: list[tuple[str, bytes]] = []
    hashes: dict[str, str] = {}

    for item in PORTABLE_ITEMS:
        path = root_dir / item
        if not path.exists():
            continue
        if path.is_file():
            rel = path.relative_to(root_dir).as_posix()
            data = path.read_bytes()
            files_to_pack.append((rel, data))
            hashes[rel] = sha256_bytes(data)
        elif path.is_dir():
            for child in sorted(path.rglob("*")):
                if child.is_file():
                    rel = child.relative_to(root_dir).as_posix()
                    data = child.read_bytes()
                    files_to_pack.append((rel, data))
                    hashes[rel] = sha256_bytes(data)

    node_count = 0
    edge_count = 0
    graph_file = graph_dir / "graph.json"
    if graph_file.exists():
        graph = BrainGraph.from_dict(json.loads(graph_file.read_text(encoding="utf-8")))
        node_count = len(graph.nodes)
        edge_count = len(graph.edges)

    manifest = PortableManifest(
        bundle_version="1.1.0",
        created_at=utc_now_iso(),
        node_count=node_count,
        edge_count=edge_count,
        files=hashes,
    )

    output_zip.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for rel, data in files_to_pack:
            zf.writestr(rel, data)
        zf.writestr("bundle_manifest.json", json.dumps(manifest.to_dict(), indent=2) + "\n")

    return manifest


def import_bundle(bundle_zip: Path, target_dir: Path) -> PortableManifest:
    """Verify SHA-256 digests, restore full setup, and refresh AGENT_CONTEXT.md automatically."""
    if not bundle_zip.exists():
        raise FileNotFoundError(f"Bundle not found: {bundle_zip}")

    target_root = target_dir.resolve()
    target_root.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(bundle_zip, "r") as zf:
        if "bundle_manifest.json" not in zf.namelist():
            raise ValueError("Invalid bundle: missing bundle_manifest.json")

        manifest = PortableManifest.from_dict(json.loads(zf.read("bundle_manifest.json").decode("utf-8")))
        verified_payloads: list[tuple[Path, bytes]] = []
        for rel_path, expected_hash in manifest.files.items():
            if rel_path.startswith("/") or ".." in Path(rel_path).parts:
                raise ValueError(f"Unsafe path in bundle: {rel_path}")
            data = zf.read(rel_path)
            if sha256_bytes(data) != expected_hash:
                raise ValueError(f"Checksum mismatch for {rel_path}")
            dest = (target_root / rel_path).resolve()
            if target_root not in dest.parents and dest != target_root:
                raise ValueError(f"Path escapes target directory: {rel_path}")
            verified_payloads.append((dest, data))

    for dest, data in verified_payloads:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)

    restored_graph = target_root / "graphify-out" / "graph.json"
    if restored_graph.exists():
        brain = GraphBrain(target_root / "graphify-out")
        if len(brain.graph.nodes) != manifest.node_count or len(brain.graph.edges) != manifest.edge_count:
            raise ValueError("Restored graph counts do not match manifest")
        brain.generate_agent_context()

    return manifest
