"""Standalone CLI for `python -m graphify_brain` (role-agnostic lifetime agent memory)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from graphify_brain.models import VALID_NODE_TYPES
from graphify_brain.portable import export_bundle, import_bundle
from graphify_brain.vault import GraphBrain


def build_parser() -> argparse.ArgumentParser:
    """Build argument parser for graphify_brain CLI."""
    parser = argparse.ArgumentParser(prog="graphify_brain", description="Portable Lifetime Brain (Graphify-compatible)")
    parser.add_argument("--out-dir", default="graphify-out", help="Graphify output directory")
    sub = parser.add_subparsers(dest="command", required=True)

    b_add = sub.add_parser("add", help="Add any memory item (decision, fix, preference, component, pattern, antipattern)")
    b_add.add_argument("--type", default="pattern", choices=sorted(VALID_NODE_TYPES - {"role"}))
    b_add.add_argument("--role", required=True)
    b_add.add_argument("--category", required=True)
    b_add.add_argument("--title", required=True)
    b_add.add_argument("--summary", default="")
    b_add.add_argument("--prompt", default="")
    b_add.add_argument("--refined-prompt", default="")
    b_add.add_argument("--source-url", default="")
    b_add.add_argument("--preview", default="")
    b_add.add_argument("--project-name", default="")
    b_add.add_argument("--project-url", default="")
    b_add.add_argument("--tags", default="")
    b_add.add_argument("--lesson", default="")

    b_list = sub.add_parser("list", help="List nodes grouped by role and category")
    b_list.add_argument("--role", default=None)
    b_list.add_argument("--category", default=None)

    b_proj = sub.add_parser("by-project", help="Reverse-lookup every component, design, decision, and fix by project name or website URL")
    b_proj.add_argument("project_or_url")

    b_fin = sub.add_parser("finalize-project", help="Generate a detailed Markdown recap file for a completed project")
    b_fin.add_argument("--name", required=True)
    b_fin.add_argument("--url", default="")

    b_query = sub.add_parser("query", help="Query the knowledge graph")
    b_query.add_argument("question")
    b_query.add_argument("--limit", type=int, default=10)

    b_path = sub.add_parser("path", help="Find shortest path & weakest confidence between two nodes")
    b_path.add_argument("start_id")
    b_path.add_argument("end_id")

    sub.add_parser("context", help="Compile AGENT_CONTEXT.md (Do / Don't / Decisions / Projects) for instant agent onboarding")
    sub.add_parser("report", help="Generate GRAPH_REPORT.md")
    sub.add_parser("render", help="Generate interactive graph.html")

    p_exp = sub.add_parser("export", help="Export portable SHA-256 ZIP bundle")
    p_exp.add_argument("--root", default=".")
    p_exp.add_argument("--output", required=True)

    p_imp = sub.add_parser("import", help="Verify checksums, restore setup, and refresh AGENT_CONTEXT.md")
    p_imp.add_argument("--bundle", required=True)
    p_imp.add_argument("--target", required=True)

    p_doc = sub.add_parser("doctor", help="Check local graphify-brain health")
    p_doc.add_argument("--root", default=".")

    return parser


def main(argv: list[str] | None = None) -> int:
    """Execute CLI subcommand and return POSIX exit code."""
    args = build_parser().parse_args(argv)
    brain = GraphBrain(Path(args.out_dir))

    if args.command == "add":
        tags = [t.strip() for t in args.tags.split(",") if t.strip()]
        node = brain.add_node(
            node_type=args.type, role=args.role, category=args.category, title=args.title,
            summary=args.summary, raw_prompt=args.prompt, refined_prompt=args.refined_prompt,
            source_url=args.source_url, output_preview=args.preview,
            project_name=args.project_name, project_url=args.project_url,
            tags=tags, lesson_learned=args.lesson,
        )
        print(json.dumps(node.to_dict(), indent=2))
        return 0
    if args.command == "list":
        if args.category:
            print(json.dumps([n.to_dict() for n in brain.list_nodes(role=args.role, category=args.category)], indent=2))
        else:
            tree = {r: {c: [n.to_dict() for n in items] for c, items in cats.items()} for r, cats in brain.list_hierarchy(role=args.role).items()}
            print(json.dumps(tree, indent=2))
        return 0
    if args.command == "by-project":
        print(json.dumps([n.to_dict() for n in brain.find_by_project(args.project_or_url)], indent=2))
        return 0
    if args.command == "finalize-project":
        print(f"Generated {brain.finalize_project(args.name, args.url)}")
        return 0
    if args.command == "query":
        print(json.dumps(brain.query(args.question, limit=args.limit), indent=2))
        return 0
    if args.command == "path":
        res = brain.shortest_path(args.start_id, args.end_id)
        print(json.dumps({"found": res is not None, **(res or {})}, indent=2))
        return 0 if res is not None else 1
    if args.command == "context":
        print(f"Generated {brain.generate_agent_context()}")
        return 0
    if args.command == "report":
        print(f"Generated {brain.generate_report()}")
        return 0
    if args.command == "render":
        print(f"Generated {brain.render_html()}")
        return 0
    if args.command == "export":
        print(json.dumps(export_bundle(Path(args.root), Path(args.output)).to_dict(), indent=2))
        return 0
    if args.command == "import":
        print(json.dumps(import_bundle(Path(args.bundle), Path(args.target)).to_dict(), indent=2))
        return 0
    if args.command == "doctor":
        root = Path(args.root)
        checks = {"AGENTS.md": (root / "AGENTS.md").exists(), "SKILL.md": (root / "SKILL.md").exists()}
        print(json.dumps({"status": "ok" if all(checks.values()) else "warn", "checks": checks}, indent=2))
        return 0
    return 1
