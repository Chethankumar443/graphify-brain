# Changelog — graphify-brain

## v1.1.0 (2026-12-19)

Expands **graphify-brain** beyond UI patterns into a full **role-agnostic personal agent memory** that survives laptop resets with zero retraining and lets you reverse-lookup every component, decision, and fix from any past website or project.

### What's New in v1.1.0
- **9-Type Role-Agnostic Schema (`schema_version = "1.1.0"`)**: Stores `preference` ("what to do" / usual cases), `antipattern` ("what NOT to do"), `decision`, `fix`, `component`, `pattern`, `rule`, `role`, and `project` nodes across any discipline (`frontend`, `backend`, `mobile`, `ai-ml`, `devops`, `product`, `general`).
- **Website / Project Reverse Lookup (`graphify-brain by-project`)**: Pass any project name or website URL to retrieve every design element, component, architectural decision, and root-cause fix used in that project.
- **Project Finalization Recaps (`graphify-brain finalize-project`)**: Generates a structured per-project Markdown recap under `graphify-out/projects/<slug>.md` stored inside the vault.
- **Instant Agent Onboarding (`graphify-brain context`)**: Auto-compiles `graphify-out/AGENT_CONTEXT.md` (and refreshes it automatically on `export` and `import`) so any fresh AI agent immediately knows your rules, habits, and project history without retraining.
- **Privacy & CI**: Added `graphify-out/` to `.gitignore`, MIT `LICENSE`, GitHub Actions CI (Python 3.11–3.13), and README badges.

### Verified Benchmarks (Windows 11, Python 3.13.17 — 209 Nodes / 1,356 Edges)
- **Golden Evals (`B1`–`B6`):** 6/6 PASS (including SHA-256 tamper & path-traversal security tests)
- **200-Node Multi-Role Ingestion:** `608.75 ms`
- **Keyword Query (100 runs):** p50 `0.7394 ms` / p95 `0.8822 ms`
- **Website / Project Reverse Lookup (`by-project`, 100 runs):** p50 `0.0488 ms`
- **Finalize + `AGENT_CONTEXT.md` + Report + HTML:** `9.41 ms`
- **Full SHA-256 Export + Wipe + Import Roundtrip:** `30.54 ms` (`41.78 KB` compressed ZIP)

### Install
```bash
npx skills add Chethankumar443/graphify-brain
pip install git+https://github.com/Chethankumar443/graphify-brain.git
```

## v1.0.0 (2026-12-19)
- Initial Graphify-compatible lifetime knowledge graph (`graph.json`, `GRAPH_REPORT.md`, offline `graph.html`) with top-5 inferred-edge pruning, `O(1)` edge deduplication, and SHA-256 verified export/import bundles.
