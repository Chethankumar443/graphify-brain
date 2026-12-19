# Graphify Brain — Role-Agnostic Portable Lifetime Agent Memory (`graphify-brain` v1.1)

[![CI](./assets/badges/ci.svg)](./.github/workflows/ci.yml)
![Python 3.11+](./assets/badges/python.svg)
[![License: MIT](./assets/badges/license.svg)](./LICENSE)
![Zero Dependencies](./assets/badges/deps.svg)
![Evals 6/6 Passing](./assets/badges/evals.svg)
[![Agent Skill](./assets/badges/skill.svg)](./SKILL.md)

Standalone, zero-dependency, Graphify-compatible cross-project knowledge vault (`graphify-out/graph.json`, `AGENT_CONTEXT.md`, `projects/<slug>.md`, `GRAPH_REPORT.md`, offline interactive `graph.html`) built for **any role** (`frontend`, `backend`, `mobile`, `ai-ml`, `devops`, `product`, `general`, etc.).

It solves two real problems:
1. **Zero-Retraining Laptop Reset**: Stores your decisions, preferences / usual cases ("what to do"), anti-patterns ("what NOT to do"), root-cause fixes, and reusable components in one SHA-256 verified ZIP bundle. On a fresh machine, importing restores everything and auto-compiles `graphify-out/AGENT_CONTEXT.md` so any AI agent immediately knows how you work without retraining.
2. **Website / Project Reverse Lookup & Finalization**: Pass a website URL or project name months later (`by-project`) to recover every design element, component, architectural decision, and root-cause fix used in that project—and run `finalize-project` when shipping to generate a detailed `graphify-out/projects/<slug>.md` recap stored inside the vault.

## Install & Use

### Option 1: As an AI Agent Skill (Claude Code, Gemini CLI, Cursor, Codex)
```bash
npx skills add Chethankumar443/graphify-brain
```

### Option 2: As a Local Python CLI (Python 3.11+, zero external dependencies)
```bash
pip install git+https://github.com/Chethankumar443/graphify-brain.git
# Or from a local clone:
pip install -e .
```

> **Privacy Note:** `graphify-out/` is git-ignored by default so your personal vault data is never accidentally pushed to a public repository. Back up your vault with `export` (SHA-256 verified ZIP) or store `graphify-out/` in a private Git repository.

## Quickstart

```bash
# Run deterministic verification gate + 6-case Eval & 200-Node Multi-Role Scale Benchmark
python scripts/verify.py
python evals/run_evals.py

# Capture preferences, anti-patterns, decisions, fixes, or components across ANY role
graphify-brain add --type preference --role general --category workflow --title "Verify with deterministic gates" --prompt "Always run verify.py before reporting done" --tags "workflow,verify"
graphify-brain add --type component --role frontend --category animations --title "Lenis + GSAP ScrollTrigger Card Stagger" --prompt "Smooth scroll reveal for SaaS cards" --source-url "https://gsap.com/docs/v3/Plugins/ScrollTrigger/" --preview "Cards fade + translateY(24px -> 0) over 0.6s" --project-name "Demo SaaS" --project-url "https://example.com/demo-saas" --tags "scroll,gsap,saas"

# Website / project reverse lookup (find every component, decision & fix from a past project)
graphify-brain by-project "https://example.com/demo-saas"

# Finalize a project into a detailed Markdown recap (graphify-out/projects/<slug>.md)
graphify-brain finalize-project --name "Demo SaaS" --url "https://example.com/demo-saas"

# Compile instant agent context (What to Do / What NOT to Do / Decisions & Fixes / Projects)
graphify-brain context
graphify-brain report
graphify-brain render

# Zero-retraining laptop reset: export before wiping, import on fresh machine
graphify-brain export --output my-brain-backup.zip
graphify-brain import --bundle my-brain-backup.zip --target ./restored-brain
```

## Architectural Choice: `Graphify` vs. `codebase-memory-mcp`

| Dimension | `codebase-memory-mcp` | `Graphify` (`graphify-brain` v1.1) | Verdict |
| --- | --- | --- | --- |
| Primary Job | Live intra-repo code intelligence (66 languages, sub-ms AST symbols, callers, Cypher) | Role-agnostic cross-project lifetime memory (decisions, preferences, anti-patterns, fixes, components, project recaps) | Complementary |
| Storage | Machine-local SQLite cache (`.codebase/`, git-ignored by default) | Human-readable `graph.json`, `AGENT_CONTEXT.md`, `projects/*.md`, `GRAPH_REPORT.md`, interactive `graph.html` | **Graphify** for portable memory |
| Laptop Reset | Re-indexed locally per repo | One SHA-256 verified ZIP bundle (`41.78 KB` for 209 nodes) that restores full agent context immediately | **Graphify** for zero-retraining reset |

## Real Measured Benchmarks (Windows 11, Python 3.13.17)

Measured live via `python evals/run_evals.py` (`6/6` golden cases passing) on a **209-node / 1,356-edge** multi-role graph (7 roles + 2 project hubs):

| Metric (v1.1 Multi-Role Scale Test: 209 Nodes / 1,356 Edges) | Measured Result |
| --- | --- |
| 200-Node Multi-Role Ingestion Time (Top-5 INFERRED + `O(1)` edge index) | **`608.75 ms`** |
| Keyword/Semantic Query Latency (100 runs, p50 / p95) | **`0.7394 ms`** / **`0.8822 ms`** |
| Website / Project Reverse Lookup (`by-project`, 100 runs, p50) | **`0.0488 ms`** |
| Shortest-Path Traversal (`node 0 -> 199`) | **`0.3305 ms`** |
| `finalize-project` + `AGENT_CONTEXT.md` + `GRAPH_REPORT.md` + `graph.html` | **`9.41 ms`** |
| SHA-256 Export + Wipe + Import + Auto-`AGENT_CONTEXT.md` Roundtrip | **`30.54 ms`** |
| `graph.json` Size / Compressed SHA-256 Backup ZIP | **`414.30 KB`** / **`41.78 KB`** |

## Documentation

- `SKILL.md` — Agent skill instructions (root-level for `skills.sh` auto-discovery)
- `docs/PRD.md`, `docs/TRD.md`, `docs/ARCHITECTURE.md`, `docs/SKILLS_CATALOG.md` — Full specifications

## License

MIT — see [LICENSE](LICENSE).
