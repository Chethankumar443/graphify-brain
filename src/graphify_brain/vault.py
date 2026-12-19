"""Graphify-compatible Lifetime Knowledge Graph vault engine (role-agnostic agent memory)."""

from __future__ import annotations

import html
import json
import re
from collections import Counter, defaultdict, deque
from pathlib import Path
from typing import Any

from graphify_brain.models import BrainGraph, KnowledgeEdge, KnowledgeNode, utc_now_iso


def slugify(text: str) -> str:
    """Convert a title into a stable lowercase identifier slug."""
    cleaned = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return cleaned or "node"


class GraphBrain:
    """Manages graph.json, GRAPH_REPORT.md, AGENT_CONTEXT.md, project recaps, and graph.html."""

    def __init__(self, out_dir: Path) -> None:
        self.out_dir = out_dir
        self.graph_path = out_dir / "graph.json"
        self.report_path = out_dir / "GRAPH_REPORT.md"
        self.context_path = out_dir / "AGENT_CONTEXT.md"
        self.html_path = out_dir / "graph.html"
        self.projects_dir = out_dir / "projects"
        self.graph = self._load_or_init()
        self._edge_keys: set[tuple[str, str, str]] = {
            (e.source, e.target, e.relation) for e in self.graph.edges
        }

    def _load_or_init(self) -> BrainGraph:
        if self.graph_path.exists():
            return BrainGraph.from_dict(json.loads(self.graph_path.read_text(encoding="utf-8")))
        return BrainGraph()

    def save(self) -> Path:
        """Persist graph.json to disk."""
        self.out_dir.mkdir(parents=True, exist_ok=True)
        self.graph.updated_at = utc_now_iso()
        self.graph_path.write_text(json.dumps(self.graph.to_dict(), indent=2) + "\n", encoding="utf-8")
        return self.graph_path

    def _node_index(self) -> dict[str, KnowledgeNode]:
        return {node.id: node for node in self.graph.nodes}

    def _ensure_role_hub(self, role: str) -> str:
        role_id = f"role:{slugify(role)}"
        if role_id not in self._node_index():
            self.graph.nodes.append(
                KnowledgeNode(
                    id=role_id,
                    node_type="role",
                    role=role,
                    category="hub",
                    title=f"{role.title()} Hub",
                    summary=f"Root hub for all {role} decisions, patterns, fixes, preferences, and components.",
                    tags=[role, "hub"],
                )
            )
        return role_id

    def _ensure_project_hub(self, project_name: str, project_url: str = "") -> str:
        proj_id = f"project:{slugify(project_name)}"
        index = self._node_index()
        if proj_id not in index:
            self.graph.nodes.append(
                KnowledgeNode(
                    id=proj_id,
                    node_type="project",
                    role="projects",
                    category="portfolio",
                    title=project_name.strip(),
                    summary=f"Project hub for {project_name.strip()}",
                    project_name=project_name.strip(),
                    project_url=project_url.strip(),
                    tags=[slugify(project_name), "project"],
                )
            )
        elif project_url.strip() and not index[proj_id].project_url:
            index[proj_id].project_url = project_url.strip()
        return proj_id

    def add_node(
        self,
        *,
        node_type: str,
        role: str,
        category: str,
        title: str,
        summary: str = "",
        raw_prompt: str = "",
        refined_prompt: str = "",
        source_url: str = "",
        output_preview: str = "",
        project_name: str = "",
        project_url: str = "",
        tags: list[str] | None = None,
        lesson_learned: str = "",
    ) -> KnowledgeNode:
        """Add or update any memory node and auto-wire EXTRACTED & top-5 INFERRED edges."""
        norm_role = role.strip().lower()
        norm_cat = category.strip().lower()
        node_id = f"{norm_role}/{norm_cat}/{slugify(title)}"
        norm_tags = sorted({t.strip().lower() for t in (tags or []) if t.strip()})

        node = KnowledgeNode(
            id=node_id,
            node_type=node_type,
            role=norm_role,
            category=norm_cat,
            title=title.strip(),
            summary=summary.strip() or output_preview.strip() or lesson_learned.strip() or title.strip(),
            raw_prompt=raw_prompt.strip(),
            refined_prompt=refined_prompt.strip(),
            source_url=source_url.strip(),
            output_preview=output_preview.strip(),
            project_name=project_name.strip(),
            project_url=project_url.strip(),
            tags=norm_tags,
            lesson_learned=lesson_learned.strip(),
        )
        node.validate()

        if node_id in self._node_index():
            self.graph.nodes = [n if n.id != node_id else node for n in self.graph.nodes]
        else:
            self.graph.nodes.append(node)

        role_hub_id = self._ensure_role_hub(norm_role)
        self.add_edge(source=node_id, target=role_hub_id, relation="belongs_to_role", provenance="EXTRACTED", confidence=1.0)

        if node.project_name:
            proj_hub_id = self._ensure_project_hub(node.project_name, node.project_url)
            self.add_edge(source=node_id, target=proj_hub_id, relation="used_in_project", provenance="EXTRACTED", confidence=1.0)

        candidates: list[tuple[float, str, str]] = []
        node_tag_set = set(node.tags)
        for other in self.graph.nodes:
            if other.id in (node_id, role_hub_id) or other.node_type in ("role", "project"):
                continue
            shared = node_tag_set & set(other.tags)
            if shared:
                conf = round(min(0.95, 0.55 + 0.15 * len(shared)), 2)
                candidates.append((conf, other.id, f"shares_tags:{','.join(sorted(shared))}"))
            elif other.role == node.role and other.category == node.category:
                candidates.append((0.65, other.id, "same_category"))

        candidates.sort(key=lambda item: (-item[0], item[1]))
        for conf, target_id, relation in candidates[:5]:
            self.add_edge(source=node_id, target=target_id, relation=relation, provenance="INFERRED", confidence=conf)

        self.save()
        return node

    def add_edge(
        self,
        *,
        source: str,
        target: str,
        relation: str,
        provenance: str = "EXTRACTED",
        confidence: float = 1.0,
    ) -> KnowledgeEdge:
        """Add a directed edge if not already present (O(1) key lookup)."""
        edge = KnowledgeEdge(source=source, target=target, relation=relation, provenance=provenance, confidence=confidence)
        edge.validate()
        key = (edge.source, edge.target, edge.relation)
        if key in self._edge_keys:
            return edge
        self._edge_keys.add(key)
        self.graph.edges.append(edge)
        return edge

    def list_nodes(
        self,
        *,
        role: str | None = None,
        category: str | None = None,
        node_type: str | None = None,
        include_hubs: bool = False,
    ) -> list[KnowledgeNode]:
        """List stored nodes filtered by role, category, and/or node_type."""
        results: list[KnowledgeNode] = []
        for node in self.graph.nodes:
            if not include_hubs and node.node_type in ("role", "project"):
                continue
            if role and node.role != role.strip().lower():
                continue
            if category and node.category != category.strip().lower():
                continue
            if node_type and node.node_type != node_type.strip().lower():
                continue
            results.append(node)
        return results

    def list_hierarchy(self, role: str | None = None) -> dict[str, dict[str, list[KnowledgeNode]]]:
        """Group nodes into role -> category -> nodes."""
        tree: dict[str, dict[str, list[KnowledgeNode]]] = defaultdict(lambda: defaultdict(list))
        for node in self.list_nodes(role=role):
            tree[node.role][node.category].append(node)
        return {r: dict(cats) for r, cats in sorted(tree.items())}

    def find_by_project(self, project_or_url: str) -> list[KnowledgeNode]:
        """Find every component, decision, fix, and pattern used in a project by name or website URL."""
        needle = project_or_url.strip().lower().rstrip("/")
        if not needle:
            return []
        matches: list[KnowledgeNode] = []
        for node in self.list_nodes():
            p_name = node.project_name.lower()
            p_url = node.project_url.lower().rstrip("/")
            s_url = node.source_url.lower().rstrip("/")
            if needle in p_name or (p_url and (needle in p_url or p_url in needle)) or (s_url and needle in s_url):
                matches.append(node)
        return matches

    def finalize_project(self, project_name: str, project_url: str = "") -> Path:
        """Generate a detailed Markdown recap file for a finalized project under graphify-out/projects/."""
        self.projects_dir.mkdir(parents=True, exist_ok=True)
        matches = self.find_by_project(project_name)
        if not matches and project_url:
            matches = self.find_by_project(project_url)

        out_path = self.projects_dir / f"{slugify(project_name)}.md"
        url_display = project_url or next((n.project_url for n in matches if n.project_url), "N/A")

        lines = [
            f"# Project Recap: {project_name}",
            "",
            f"- **Website / URL**: {url_display}",
            f"- **Captured Items**: {len(matches)}",
            f"- **Generated**: {utc_now_iso()}",
            "",
        ]

        grouped: dict[str, list[KnowledgeNode]] = defaultdict(list)
        for n in matches:
            grouped[n.node_type].append(n)

        sections = [
            ("component", "Components & UI Elements"),
            ("pattern", "Design Patterns & Animations"),
            ("decision", "Architectural & Product Decisions"),
            ("fix", "Root-Cause Fixes"),
            ("preference", "Preferences & Usual Cases"),
            ("antipattern", "Lessons Learned / What NOT to Do"),
        ]
        for key, heading in sections:
            items = grouped.get(key, [])
            if not items:
                continue
            lines.append(f"## {heading}")
            for n in items:
                src = f" | Source: {n.source_url}" if n.source_url else ""
                lines.append(f"- **{n.title}** (`{n.role}/{n.category}`){src}")
                if n.output_preview or n.summary:
                    lines.append(f"  - Detail: {n.output_preview or n.summary}")
                if n.raw_prompt:
                    lines.append(f"  - Prompt: `{n.raw_prompt}`")
                if n.lesson_learned:
                    lines.append(f"  - Lesson: {n.lesson_learned}")
            lines.append("")

        out_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
        return out_path

    def generate_agent_context(self) -> Path:
        """Compile AGENT_CONTEXT.md so any fresh AI agent immediately knows what to do and not do."""
        self.out_dir.mkdir(parents=True, exist_ok=True)
        preferences = self.list_nodes(node_type="preference")
        decisions = self.list_nodes(node_type="decision")
        fixes = self.list_nodes(node_type="fix")
        antipatterns = self.list_nodes(node_type="antipattern")
        projects = [n for n in self.graph.nodes if n.node_type == "project"]

        lines = [
            "# AGENT_CONTEXT.md — Instant Agent Orientation (Auto-Generated from Graphify Brain)",
            "",
            "Read this file first after importing a backup on a fresh machine. It encodes the user's preferences, past decisions, fixes, projects, and hard-won anti-patterns across all roles.",
            "",
            "## 1. What to Do (Usual Cases & Preferences)",
        ]
        if preferences:
            for p in preferences:
                lines.append(f"- **{p.title}** (`{p.role}`): {p.summary}")
        else:
            lines.append("- No explicit preferences recorded yet.")

        lines.extend(["", "## 2. What NOT to Do (Anti-Patterns & Guardrails)"])
        if antipatterns:
            for ap in antipatterns:
                lines.append(f"- **Avoid {ap.title}** (`{ap.role}/{ap.category}`): {ap.lesson_learned or ap.summary}")
        else:
            lines.append("- No anti-patterns recorded yet.")

        lines.extend(["", "## 3. Key Decisions & Root-Cause Fixes"])
        if decisions or fixes:
            for d in decisions:
                lines.append(f"- **[Decision] {d.title}** (`{d.role}`): {d.summary}")
            for f in fixes:
                lines.append(f"- **[Fix] {f.title}** (`{f.role}`): {f.lesson_learned or f.summary}")
        else:
            lines.append("- No decisions or fixes recorded yet.")

        lines.extend(["", "## 4. Past Projects & Websites Index"])
        if projects:
            for proj in projects:
                url_txt = f" — {proj.project_url}" if proj.project_url else ""
                lines.append(f"- **{proj.title}**{url_txt} (run `python -m graphify_brain by-project \"{proj.title}\"` for all components/designs)")
        else:
            lines.append("- No projects indexed yet.")

        self.context_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return self.context_path

    def query(self, question: str, limit: int = 10) -> list[dict[str, Any]]:
        """Query the graph and return ranked nodes plus 1-hop connections."""
        tokens = {t for t in re.findall(r"[a-z0-9]+", question.lower()) if len(t) >= 2}
        if not tokens:
            return []

        scored: list[tuple[int, KnowledgeNode]] = []
        for node in self.graph.nodes:
            if node.node_type in ("role", "project"):
                continue
            haystack = " ".join(
                [
                    node.node_type, node.role, node.category, node.title, node.summary,
                    node.raw_prompt, node.refined_prompt, node.output_preview,
                    node.project_name, node.project_url, node.lesson_learned, " ".join(node.tags),
                ]
            ).lower()
            score = sum(3 if tok in node.tags or tok in node.title.lower() else 1 for tok in tokens if tok in haystack)
            if score > 0:
                scored.append((score, node))

        scored.sort(key=lambda pair: (-pair[0], pair[1].title))
        neighbors: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for edge in self.graph.edges:
            neighbors[edge.source].append({"target": edge.target, "relation": edge.relation, "provenance": edge.provenance, "confidence": edge.confidence})
            neighbors[edge.target].append({"target": edge.source, "relation": f"inverse:{edge.relation}", "provenance": edge.provenance, "confidence": edge.confidence})

        return [{"score": score, "node": node.to_dict(), "connections": neighbors.get(node.id, [])} for score, node in scored[:limit]]

    def shortest_path(self, start_id: str, end_id: str) -> dict[str, Any] | None:
        """Find shortest undirected path between two nodes with weakest-hop confidence."""
        index = self._node_index()
        if start_id not in index or end_id not in index:
            return None
        if start_id == end_id:
            return {"nodes": [start_id], "hops": [], "weakest_confidence": 1.0}

        adj: dict[str, list[tuple[str, KnowledgeEdge]]] = defaultdict(list)
        for edge in self.graph.edges:
            adj[edge.source].append((edge.target, edge))
            adj[edge.target].append((edge.source, edge))

        queue: deque[tuple[str, list[str], list[KnowledgeEdge]]] = deque([(start_id, [start_id], [])])
        visited: set[str] = {start_id}

        while queue:
            current, path_nodes, path_edges = queue.popleft()
            for nxt, edge in adj.get(current, []):
                if nxt in visited:
                    continue
                new_nodes = path_nodes + [nxt]
                new_edges = path_edges + [edge]
                if nxt == end_id:
                    return {
                        "nodes": new_nodes,
                        "hops": [e.to_dict() for e in new_edges],
                        "weakest_confidence": min(e.confidence for e in new_edges),
                    }
                visited.add(nxt)
                queue.append((nxt, new_nodes, new_edges))
        return None

    def generate_report(self) -> Path:
        """Generate Graphify-compatible GRAPH_REPORT.md."""
        self.out_dir.mkdir(parents=True, exist_ok=True)
        degree: Counter[str] = Counter()
        for edge in self.graph.edges:
            degree[edge.source] += 1
            degree[edge.target] += 1

        index = self._node_index()
        hierarchy = self.list_hierarchy()
        antipatterns = self.list_nodes(node_type="antipattern")

        lines = [
            "# GRAPH_REPORT.md — Portable Lifetime Brain Summary",
            "",
            f"- **Updated**: {self.graph.updated_at}",
            f"- **Total Nodes**: {len(self.graph.nodes)}",
            f"- **Total Edges**: {len(self.graph.edges)}",
            "",
            "## Hub Nodes",
        ]
        for node_id, deg in degree.most_common(5):
            title = index[node_id].title if node_id in index else node_id
            lines.append(f"- **{title}** (`{node_id}`) — {deg} connections")
        if not degree:
            lines.append("- No connections recorded yet.")

        lines.extend(["", "## Knowledge by Role & Category"])
        for role, cats in hierarchy.items():
            lines.append(f"### Role: `{role}`")
            for cat, nodes in sorted(cats.items()):
                lines.append(f"- **{cat}** ({len(nodes)}):")
                for n in nodes:
                    proj = f" [{n.project_name}]" if n.project_name else ""
                    url_part = f" | [Source]({n.source_url})" if n.source_url else ""
                    lines.append(f"  - `{n.title}` ({n.node_type}){proj}{url_part} — {n.output_preview or n.summary}")

        lines.extend(["", "## Captured Anti-Patterns (What NOT to Do)"])
        if antipatterns:
            for ap in antipatterns:
                lines.append(f"- **{ap.title}** (`{ap.role}/{ap.category}`): {ap.lesson_learned or ap.summary}")
        else:
            lines.append("- None recorded yet.")

        self.report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return self.report_path

    def render_html(self) -> Path:
        """Generate an offline interactive graph.html explorer."""
        self.out_dir.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(self.graph.to_dict()).replace("</", "<\\/")
        title = html.escape("Graphify Brain — Portable Lifetime Knowledge Vault")
        page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{title}</title>
<style>
  :root {{ --bg:#0f172a; --panel:#1e293b; --text:#e2e8f0; --muted:#94a3b8; --accent:#38bdf8; --warn:#f43f5e; --ok:#10b981; --info:#a78bfa; }}
  body {{ margin:0; font-family:system-ui,-apple-system,sans-serif; background:var(--bg); color:var(--text); display:grid; grid-template-columns:300px 1fr; height:100vh; }}
  aside {{ background:var(--panel); padding:16px; border-right:1px solid #334155; overflow-y:auto; }}
  main {{ padding:20px; overflow-y:auto; }}
  input, select {{ width:100%; padding:8px; margin:6px 0 12px; border-radius:6px; border:1px solid #475569; background:#0f172a; color:var(--text); box-sizing:border-box; }}
  .card {{ background:var(--panel); border:1px solid #334155; border-radius:10px; padding:14px; margin-bottom:12px; }}
  .badge {{ display:inline-block; font-size:12px; padding:2px 8px; border-radius:999px; margin-right:6px; background:#334155; }}
  .badge.pattern, .badge.preference {{ background:var(--ok); color:#052e16; font-weight:600; }}
  .badge.decision, .badge.fix, .badge.component {{ background:var(--info); color:#1e1b4b; font-weight:600; }}
  .badge.antipattern {{ background:var(--warn); color:white; }}
  pre {{ background:#020617; padding:10px; border-radius:6px; white-space:pre-wrap; }}
  a {{ color:var(--accent); }}
</style>
</head>
<body>
  <aside>
    <h2>Graphify Brain</h2>
    <input id="q" placeholder="Search decisions, fixes, websites, prompts..." />
    <select id="roleFilter"><option value="">All roles</option></select>
    <div id="stats" style="color:var(--muted);font-size:13px;"></div>
  </aside>
  <main><div id="list"></div></main>
<script>
const GRAPH = {payload};
const q = document.getElementById('q');
const roleFilter = document.getElementById('roleFilter');
const list = document.getElementById('list');
const stats = document.getElementById('stats');
const roles = [...new Set(GRAPH.nodes.filter(n => !['role','project'].includes(n.node_type)).map(n => n.role))].sort();
roles.forEach(r => {{ const o = document.createElement('option'); o.value = r; o.textContent = r; roleFilter.appendChild(o); }});
function render() {{
  const term = q.value.toLowerCase();
  const role = roleFilter.value;
  const items = GRAPH.nodes.filter(n => !['role','project'].includes(n.node_type) && (!role || n.role === role) && (!term || JSON.stringify(n).toLowerCase().includes(term)));
  stats.textContent = `${{items.length}} visible items · ${{GRAPH.edges.length}} total edges`;
  list.innerHTML = items.map(n => `
    <div class="card">
      <div><span class="badge ${{n.node_type}}">${{n.node_type}}</span><span class="badge">${{n.role}}/${{n.category}}</span>${{n.project_name ? `<span class="badge">${{n.project_name}}</span>` : ''}}</div>
      <h3 style="margin:8px 0 4px;">${{n.title}}</h3>
      <p style="color:var(--muted);margin:0 0 8px;">${{n.output_preview || n.summary}}</p>
      ${{n.raw_prompt ? `<pre>Prompt: ${{n.raw_prompt}}</pre>` : ''}}
      ${{n.lesson_learned ? `<p><strong>Lesson:</strong> ${{n.lesson_learned}}</p>` : ''}}
      ${{n.project_url ? `<p>Project URL: <a href="${{n.project_url}}" target="_blank" rel="noopener">${{n.project_url}}</a></p>` : ''}}
      ${{n.source_url ? `<p>Source: <a href="${{n.source_url}}" target="_blank" rel="noopener">${{n.source_url}}</a></p>` : ''}}
    </div>`).join('') || '<p>No matching items.</p>';
}}
q.addEventListener('input', render);
roleFilter.addEventListener('change', render);
render();
</script>
</body>
</html>
"""
        self.html_path.write_text(page, encoding="utf-8")
        return self.html_path
