from __future__ import annotations

import json
import statistics
import sys
import tempfile
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from graphify_brain.portable import export_bundle, import_bundle
from graphify_brain.vault import GraphBrain

DEMO_SAAS_URL = "https://example.com/demo-saas"
PORTFOLIO_URL = "https://example.com/portfolio"


def eval_b1_multi_role() -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as tmp:
        brain = GraphBrain(Path(tmp) / "graphify-out")
        brain.add_node(
            node_type="preference",
            role="general",
            category="workflow",
            title="Always verify with deterministic gates",
            raw_prompt="Run verify.py before reporting done",
            tags=["workflow", "verification"],
        )
        brain.add_node(
            node_type="decision",
            role="backend",
            category="auth",
            title="Use stateless JWT with short TTL",
            raw_prompt="Choose auth pattern for REST API",
            tags=["auth", "jwt"],
            project_name="Demo SaaS",
            project_url=DEMO_SAAS_URL,
        )
        brain.add_node(
            node_type="fix",
            role="devops",
            category="ci",
            title="Pin Python 3.13 in GitHub Actions",
            raw_prompt="Fix CI mismatch on local vs cloud runner",
            tags=["ci", "python"],
            project_name="Demo SaaS",
            project_url=DEMO_SAAS_URL,
        )
        brain.add_node(
            node_type="component",
            role="frontend",
            category="animations",
            title="Magnetic Hover CTA Button",
            raw_prompt="Smooth tactile CTA button with spring ease",
            tags=["cta", "spring", "animation"],
            project_name="Demo SaaS",
            project_url=DEMO_SAAS_URL,
        )
        brain.add_node(
            node_type="antipattern",
            role="ai-ml",
            category="prompting",
            title="Do not dump unverified claims without running tests",
            raw_prompt="Never skip local verification",
            tags=["reliability"],
        )
        grouped = brain.list_hierarchy()
        expected = {"general", "backend", "devops", "frontend", "ai-ml"}
        ok = expected.issubset(set(grouped.keys()))
        return ok, f"roles={sorted(grouped.keys())}"


def eval_b2_project_reverse_lookup() -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as tmp:
        brain = GraphBrain(Path(tmp) / "graphify-out")
        brain.add_node(
            node_type="component",
            role="frontend",
            category="hero",
            title="Bento Grid Hero",
            raw_prompt="Clean bento grid hero with subtle hover lift",
            tags=["bento", "hero"],
            project_name="Demo SaaS",
            project_url=DEMO_SAAS_URL,
        )
        brain.add_node(
            node_type="decision",
            role="backend",
            category="storage",
            title="JSON Graph Vault over external DB",
            raw_prompt="Keep local zero-dependency storage",
            tags=["storage", "local"],
            project_name="Demo SaaS",
            project_url=DEMO_SAAS_URL,
        )
        brain.add_node(
            node_type="fix",
            role="frontend",
            category="layout",
            title="Fix mobile sticky header overlap",
            raw_prompt="Add scroll-margin-top on anchored sections",
            tags=["css", "mobile"],
            project_name="Demo SaaS",
            project_url=DEMO_SAAS_URL,
        )
        brain.add_node(
            node_type="component",
            role="frontend",
            category="footer",
            title="Minimalist Portfolio Footer",
            raw_prompt="Single-row footer for personal site",
            tags=["footer"],
            project_name="Portfolio",
            project_url=PORTFOLIO_URL,
        )
        by_url = brain.find_by_project(DEMO_SAAS_URL)
        by_name = brain.find_by_project("Demo SaaS")
        titles = {n.title for n in by_url}
        ok = (
            len(by_url) == 3
            and len(by_name) == 3
            and "Bento Grid Hero" in titles
            and "JSON Graph Vault over external DB" in titles
            and "Fix mobile sticky header overlap" in titles
            and "Minimalist Portfolio Footer" not in titles
        )
        return ok, f"by_url={len(by_url)}, by_name={len(by_name)}"


def eval_b3_project_finalization() -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as tmp:
        brain = GraphBrain(Path(tmp) / "graphify-out")
        brain.add_node(
            node_type="component",
            role="frontend",
            category="animations",
            title="ScrollTrigger Stagger Reveal",
            raw_prompt="Stagger cards on scroll into view",
            tags=["scroll", "stagger"],
            project_name="Demo SaaS",
            project_url=DEMO_SAAS_URL,
        )
        brain.add_node(
            node_type="decision",
            role="backend",
            category="api",
            title="Use typed JSON contracts",
            raw_prompt="Standardize API payloads across services",
            tags=["api", "contracts"],
            project_name="Demo SaaS",
            project_url=DEMO_SAAS_URL,
        )
        brain.add_node(
            node_type="fix",
            role="devops",
            category="build",
            title="Fix UTF-8 encoding on Windows",
            raw_prompt="Explicitly pass encoding='utf-8' on file I/O",
            tags=["windows", "utf8"],
            project_name="Demo SaaS",
            project_url=DEMO_SAAS_URL,
        )
        recap_path = brain.finalize_project("Demo SaaS", project_url=DEMO_SAAS_URL)
        text = recap_path.read_text(encoding="utf-8")
        ok = (
            recap_path.exists()
            and "Demo SaaS" in text
            and DEMO_SAAS_URL in text
            and "ScrollTrigger Stagger Reveal" in text
            and "Use typed JSON contracts" in text
            and "Fix UTF-8 encoding on Windows" in text
        )
        return ok, f"recap={recap_path.name}, bytes={len(text)}"


def eval_b4_agent_context() -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as tmp:
        brain = GraphBrain(Path(tmp) / "graphify-out")
        brain.add_node(
            node_type="preference",
            role="general",
            category="style",
            title="Keep code modular and zero-dependency",
            raw_prompt="Prefer Python stdlib over heavy packages",
            tags=["python", "minimal"],
        )
        brain.add_node(
            node_type="antipattern",
            role="general",
            category="safety",
            title="Never store raw API keys in graph.json",
            raw_prompt="Reject secrets before committing",
            tags=["security"],
        )
        brain.add_node(
            node_type="decision",
            role="backend",
            category="architecture",
            title="Separate independent repos per project",
            raw_prompt="Keep each project GitHub-ready",
            tags=["git", "architecture"],
            project_name="Demo SaaS",
            project_url=DEMO_SAAS_URL,
        )
        ctx_path = brain.generate_agent_context()
        text = ctx_path.read_text(encoding="utf-8")
        ok = (
            ctx_path.exists()
            and "What to Do" in text
            and "What NOT to Do" in text
            and "Decisions" in text
            and "Projects" in text
            and "Keep code modular and zero-dependency" in text
            and "Never store raw API keys in graph.json" in text
        )
        return ok, f"context_bytes={len(text)}"


def eval_b5_zero_retraining_reset() -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        src = tmp_path / "old-laptop"
        dst = tmp_path / "fresh-laptop"
        bundle = tmp_path / "brain-backup.zip"
        src.mkdir()
        (src / "GEMINI.md").write_text("# GEMINI.md\nAlways act as Senior Architect.\n", encoding="utf-8")
        (src / "rules.md").write_text("# rules.md\nNever guess silently.\n", encoding="utf-8")
        (src / "AGENTS.md").write_text("# AGENTS.md\nRun verify.py.\n", encoding="utf-8")
        (src / "MEMORY.md").write_text("# MEMORY.md\nActive state.\n", encoding="utf-8")
        (src / "SKILL.md").write_text("# SKILL.md\nGraphify Brain.\n", encoding="utf-8")

        brain = GraphBrain(src / "graphify-out")
        brain.add_node(
            node_type="preference",
            role="general",
            category="habits",
            title="Use Grok 4-step verification loop",
            raw_prompt="Build, verify, fix, repeat",
            tags=["grok", "verify"],
            project_name="Demo SaaS",
            project_url=DEMO_SAAS_URL,
        )
        brain.add_node(
            node_type="antipattern",
            role="frontend",
            category="css",
            title="Avoid layout-thrashing top/left animations",
            raw_prompt="Animate transform and opacity only",
            tags=["perf", "css"],
            project_name="Demo SaaS",
            project_url=DEMO_SAAS_URL,
        )
        brain.finalize_project("Demo SaaS", project_url=DEMO_SAAS_URL)
        brain.generate_report()
        brain.render_html()

        manifest = export_bundle(src, bundle)
        restored = import_bundle(bundle, dst)
        ctx_file = dst / "graphify-out" / "AGENT_CONTEXT.md"
        recap_file = dst / "graphify-out" / "projects" / "demo-saas.md"
        ok = (
            manifest.bundle_version == "1.1.0"
            and (dst / "GEMINI.md").exists()
            and (dst / "rules.md").exists()
            and (dst / "AGENTS.md").exists()
            and (dst / "MEMORY.md").exists()
            and (dst / "SKILL.md").exists()
            and recap_file.exists()
            and ctx_file.exists()
            and "Use Grok 4-step verification loop" in ctx_file.read_text(encoding="utf-8")
            and len(restored.files) >= 7
        )
        return ok, f"restored_files={len(restored.files)}, bundle_version={manifest.bundle_version}"


def eval_b6_security() -> tuple[bool, str]:
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        src = tmp_path / "src"
        src.mkdir()
        brain = GraphBrain(src / "graphify-out")
        brain.add_node(
            node_type="decision",
            role="backend",
            category="security",
            title="SHA-256 verify all portable bundles",
            raw_prompt="Reject tampered ZIPs",
            tags=["security"],
        )
        bundle = tmp_path / "good.zip"
        export_bundle(src, bundle)

        # 1. Tamper test
        tampered = tmp_path / "tampered.zip"
        with zipfile.ZipFile(bundle, "r") as zin, zipfile.ZipFile(tampered, "w") as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename == "graphify-out/graph.json":
                    data = data + b"\n "
                zout.writestr(item, data)
        tamper_rejected = False
        try:
            import_bundle(tampered, tmp_path / "out-tampered")
        except ValueError:
            tamper_rejected = True

        # 2. Path traversal test
        evil = tmp_path / "evil.zip"
        with zipfile.ZipFile(evil, "w") as zout:
            zout.writestr("../escape.txt", "bad")
            zout.writestr(
                "bundle_manifest.json",
                json.dumps(
                    {
                        "bundle_version": "1.1.0",
                        "created_at": "2026-01-01T00:00:00Z",
                        "node_count": 0,
                        "edge_count": 0,
                        "files": {"../escape.txt": "00"},
                    }
                ),
            )
        traversal_rejected = False
        try:
            import_bundle(evil, tmp_path / "out-evil")
        except ValueError:
            traversal_rejected = True

        ok = tamper_rejected and traversal_rejected
        return ok, f"tamper_rejected={tamper_rejected}, traversal_rejected={traversal_rejected}"


def run_scale_benchmark() -> dict[str, float | int]:
    roles = ["frontend", "backend", "mobile", "ai-ml", "devops", "product", "general"]
    node_types = ["pattern", "antipattern", "decision", "fix", "preference", "component"]
    projects = [
        ("Demo SaaS", DEMO_SAAS_URL),
        ("Portfolio", PORTFOLIO_URL),
    ]
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        vault_dir = tmp_path / "bench-vault"
        vault_dir.mkdir()
        (vault_dir / "GEMINI.md").write_text("# GEMINI.md\n", encoding="utf-8")
        (vault_dir / "rules.md").write_text("# rules.md\n", encoding="utf-8")
        brain = GraphBrain(vault_dir / "graphify-out")

        t0 = time.perf_counter()
        node_ids: list[str] = []
        for i in range(200):
            proj_name, proj_url = projects[i % 2]
            node = brain.add_node(
                node_type=node_types[i % len(node_types)],
                role=roles[i % len(roles)],
                category=f"cat-{i % 10}",
                title=f"Knowledge Item {i}",
                raw_prompt=f"Implement scalable pattern {i} for {roles[i % len(roles)]}",
                tags=[f"tag-{i % 8}", roles[i % len(roles)], f"group-{i % 5}"],
                project_name=proj_name,
                project_url=proj_url,
            )
            node_ids.append(node.id)
        ingest_ms = (time.perf_counter() - t0) * 1000.0

        # Query benchmark (100 runs)
        q_latencies: list[float] = []
        for i in range(100):
            s = time.perf_counter()
            _ = brain.query(f"scalable pattern {i % 20} {roles[i % len(roles)]}")
            q_latencies.append((time.perf_counter() - s) * 1000.0)
        q_latencies.sort()

        # Project reverse lookup benchmark (100 runs)
        p_latencies: list[float] = []
        for _ in range(100):
            s = time.perf_counter()
            _ = brain.find_by_project(DEMO_SAAS_URL)
            p_latencies.append((time.perf_counter() - s) * 1000.0)
        p_latencies.sort()

        # Shortest path benchmark
        s = time.perf_counter()
        _ = brain.shortest_path(node_ids[0], node_ids[-1])
        path_ms = (time.perf_counter() - s) * 1000.0

        # Finalize project + AGENT_CONTEXT + Report + HTML
        s = time.perf_counter()
        brain.finalize_project("Demo SaaS", project_url=DEMO_SAAS_URL)
        brain.generate_agent_context()
        brain.generate_report()
        brain.render_html()
        render_ms = (time.perf_counter() - s) * 1000.0

        # Export + Import roundtrip
        bundle = tmp_path / "bench.zip"
        restored = tmp_path / "restored"
        s = time.perf_counter()
        export_bundle(vault_dir, bundle)
        import_bundle(bundle, restored)
        roundtrip_ms = (time.perf_counter() - s) * 1000.0

        graph_kb = (vault_dir / "graphify-out" / "graph.json").stat().st_size / 1024.0
        zip_kb = bundle.stat().st_size / 1024.0

        return {
            "total_nodes": len(brain.graph.nodes),
            "total_edges": len(brain.graph.edges),
            "ingest_200_ms": round(ingest_ms, 2),
            "query_p50_ms": round(statistics.median(q_latencies), 4),
            "query_p95_ms": round(q_latencies[int(len(q_latencies) * 0.95) - 1], 4),
            "project_lookup_p50_ms": round(statistics.median(p_latencies), 4),
            "shortest_path_ms": round(path_ms, 4),
            "finalize_context_render_ms": round(render_ms, 2),
            "export_import_roundtrip_ms": round(roundtrip_ms, 2),
            "graph_json_kb": round(graph_kb, 2),
            "backup_zip_kb": round(zip_kb, 2),
        }


def main() -> int:
    tests = [
        ("B1_multi_role_memory", eval_b1_multi_role),
        ("B2_project_reverse_lookup", eval_b2_project_reverse_lookup),
        ("B3_project_finalization", eval_b3_project_finalization),
        ("B4_instant_agent_context", eval_b4_agent_context),
        ("B5_zero_retraining_reset", eval_b5_zero_retraining_reset),
        ("B6_security_tamper_traversal", eval_b6_security),
    ]
    passed = 0
    for name, fn in tests:
        ok, detail = fn()
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name}: {detail}")
        if ok:
            passed += 1

    bench = run_scale_benchmark()
    print("\n--- 200-Node Multi-Role Scale Benchmark (v1.1) ---")
    print(json.dumps(bench, indent=2))
    print(f"\nSUMMARY: {passed}/{len(tests)} golden evals passed")
    return 0 if passed == len(tests) else 1


if __name__ == "__main__":
    raise SystemExit(main())
