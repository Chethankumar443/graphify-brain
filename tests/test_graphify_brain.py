"""Standalone unit and 6-month laptop-reset E2E tests for graphify-brain v1.1."""

from __future__ import annotations

import shutil
import tempfile
import unittest
import zipfile
from pathlib import Path

from graphify_brain.portable import export_bundle, import_bundle
from graphify_brain.vault import GraphBrain


class TestGraphifyBrain(unittest.TestCase):
    def test_role_agnostic_memory_website_lookup_and_project_recap(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            brain = GraphBrain(Path(tmp) / "graphify-out")
            brain.add_node(
                node_type="preference",
                role="general",
                category="workflow",
                title="Local-First Zero-Cost Stack",
                summary="Always prefer local-first, zero-cost open-source tools before paid cloud APIs.",
                tags=["architecture", "cost"],
            )
            n1 = brain.add_node(
                node_type="component",
                role="frontend",
                category="animations",
                title="Lenis Scroll Stagger",
                raw_prompt="smooth scroll cards fading in",
                project_name="DemoSaaS",
                project_url="https://example.com/demo-saas",
                output_preview="Cards fade + slide up 24px on viewport entry",
                tags=["scroll", "saas"],
            )
            n2 = brain.add_node(
                node_type="decision",
                role="backend",
                category="architecture",
                title="SQLite WAL for Offline Storage",
                summary="Chose local SQLite WAL over hosted Postgres for zero-cost offline reliability.",
                project_name="DemoSaaS",
                project_url="https://example.com/demo-saas",
                tags=["saas", "storage"],
            )
            brain.add_node(
                node_type="fix",
                role="backend",
                category="reliability",
                title="Webhook Idempotency Key Fix",
                lesson_learned="Store event_id with UNIQUE constraint inside an atomic transaction.",
                project_name="DemoSaaS",
                project_url="https://example.com/demo-saas",
                tags=["reliability"],
            )
            brain.add_node(
                node_type="antipattern",
                role="frontend",
                category="animations",
                title="Animating layout properties",
                lesson_learned="Animate transform/opacity only to keep 60fps.",
                tags=["scroll"],
            )

            by_url = brain.find_by_project("https://example.com/demo-saas")
            self.assertEqual(len(by_url), 3)

            recap_path = brain.finalize_project("DemoSaaS", "https://example.com/demo-saas")
            recap_text = recap_path.read_text(encoding="utf-8")
            self.assertIn("Lenis Scroll Stagger", recap_text)
            self.assertIn("SQLite WAL for Offline Storage", recap_text)
            self.assertIn("Webhook Idempotency Key Fix", recap_text)

            ctx_text = brain.generate_agent_context().read_text(encoding="utf-8")
            self.assertIn("Local-First Zero-Cost Stack", ctx_text)
            self.assertIn("Avoid Animating layout properties", ctx_text)
            self.assertIn("DemoSaaS", ctx_text)

            path = brain.shortest_path(n1.id, n2.id)
            self.assertIsNotNone(path)
            self.assertIn("const GRAPH =", brain.render_html().read_text(encoding="utf-8"))

    def test_laptop_reset_export_wipe_import_and_tamper_rejection(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ws1 = root / "semester_1"
            ws1.mkdir()
            (ws1 / "GEMINI.md").write_text("# GEMINI RULES\n", encoding="utf-8")
            (ws1 / "rules.md").write_text("# RULES\n", encoding="utf-8")
            (ws1 / "AGENTS.md").write_text("# AGENTS\n", encoding="utf-8")
            (ws1 / "MEMORY.md").write_text("# MEMORY\n", encoding="utf-8")

            brain = GraphBrain(ws1 / "graphify-out")
            brain.add_node(
                node_type="preference",
                role="general",
                category="workflow",
                title="Always Verify Before Done",
                summary="Run scripts/verify.py before reporting any task complete.",
                tags=["verification"],
            )
            brain.add_node(
                node_type="component",
                role="frontend",
                category="hero",
                title="Glassmorphism Hero Card",
                project_name="Portfolio",
                project_url="https://example.com/portfolio",
                tags=["glass"],
            )
            brain.finalize_project("Portfolio", "https://example.com/portfolio")
            brain.generate_report()
            brain.render_html()

            bundle = root / "backup.zip"
            exp = export_bundle(ws1, bundle)
            self.assertGreaterEqual(exp.node_count, 3)

            shutil.rmtree(ws1)
            ws2 = root / "semester_2"
            imp = import_bundle(bundle, ws2)
            self.assertEqual(imp.node_count, exp.node_count)
            self.assertTrue((ws2 / "GEMINI.md").exists())
            self.assertTrue((ws2 / "graphify-out" / "AGENT_CONTEXT.md").exists())
            self.assertTrue((ws2 / "graphify-out" / "projects" / "portfolio.md").exists())

            restored = GraphBrain(ws2 / "graphify-out")
            self.assertEqual(len(restored.find_by_project("https://example.com/portfolio")), 1)

            tampered = root / "tampered.zip"
            with zipfile.ZipFile(bundle, "r") as zin, zipfile.ZipFile(tampered, "w") as zout:
                for info in zin.infolist():
                    data = b"CORRUPT" if info.filename == "MEMORY.md" else zin.read(info.filename)
                    zout.writestr(info, data)
            with self.assertRaises(ValueError):
                import_bundle(tampered, root / "ws3")
