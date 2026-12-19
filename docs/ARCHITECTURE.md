# ARCHITECTURE.md — Graphify Brain v1.1

```text
graphify-brain/
├── AGENTS.md                   # Lean verification-first entry point
├── GEMINI.md / rules.md        # Portable senior-architect persona & decision rules
├── SKILL.md                    # Role-Agnostic Portable Lifetime Brain skill
├── SKILLS_CATALOG.md           # Verified Graphify + skills.sh companion commands
├── PRD.md / TRD.md / MEMORY.md # Complete standalone v1.1 documentation
├── src/graphify_brain/
│   ├── models.py               # v1.1 schemas (pattern, antipattern, decision, fix, preference, component, rule, role, project)
│   ├── vault.py                # Graph engine, role/project hubs, by-project lookup, finalize_project, AGENT_CONTEXT.md, report & HTML
│   ├── portable.py             # SHA-256 verified zero-retraining laptop-reset export/import (auto-refreshes AGENT_CONTEXT.md)
│   └── cli.py                  # Standalone CLI (`python -m graphify_brain`)
├── scripts/
│   ├── verify.py               # Compile + AST typing/hygiene + unittest + CLI doctor gate
│   ├── bootstrap.ps1           # Windows 11 fresh-laptop restore script
│   └── bootstrap.sh            # Ubuntu Linux fresh-laptop restore script
├── evals/
│   ├── golden-test-suite.md    # 6-case v1.1 golden evaluation spec (B1–B6)
│   └── run_evals.py            # Automated eval runner + 200-node multi-role scale benchmark
├── graphify-out/
│   ├── graph.json              # Graphify-compatible knowledge graph
│   ├── AGENT_CONTEXT.md        # Auto-compiled instant agent onboarding brief (What to Do / NOT to Do / Decisions / Projects)
│   ├── GRAPH_REPORT.md         # Human-readable graph summary & hubs
│   ├── graph.html              # Offline interactive node/edge explorer
│   └── projects/<slug>.md      # Detailed per-project finalization recaps
└── tests/test_graphify_brain.py
```
