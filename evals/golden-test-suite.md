# Golden Evaluation Suite — Graphify Brain v1.1 (`evals/golden-test-suite.md`)

Run via: `python evals/run_evals.py`

| Test ID | Scenario | Pass Criteria |
| --- | --- | --- |
| B1 | Multi-Role Memory (Decisions, Fixes, Preferences, Components) | Stores and groups nodes across any role cleanly |
| B2 | Website / Project Reverse Lookup (`by-project`) | Given a website URL (`https://example.com/demo-saas`), returns all designs, components, decisions, and fixes from that project |
| B3 | Project Finalization (`finalize-project`) | Generates detailed `graphify-out/projects/<slug>.md` recap with components, decisions, and fixes |
| B4 | Instant Agent Context (`AGENT_CONTEXT.md`) | Auto-compiles "What to Do", "What NOT to Do", "Decisions & Fixes", and "Projects" |
| B5 | Zero-Retraining Laptop Reset Roundtrip | Export -> full wipe -> import restores `GEMINI.md`, `rules.md`, recaps, graph, and auto-refreshes `AGENT_CONTEXT.md` |
| B6 | Security (Tamper & Path Traversal) | Rejects modified SHA-256 digests and `../` path-traversal ZIP entries |
