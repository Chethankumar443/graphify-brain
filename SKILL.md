---
name: portable-brain-graphify
description: Role-agnostic portable lifetime memory and agent identity vault (Graphify-compatible). Stores preferences (usual cases), decisions, fixes, components, animations, prompts, website/project recaps, and anti-patterns across any role, and auto-generates AGENT_CONTEXT.md on import so fresh agents need zero retraining after a laptop reset.
---
# Graphify Brain — Universal Portable Agent Memory

1. **Orient First**: Read `graphify-out/AGENT_CONTEXT.md` at session start to immediately apply the user's usual cases ("What to Do"), guardrails ("What NOT to Do"), past decisions, and fixes across any role.
2. **Lookup by Website or Project**: When the user gives a website URL or project name (e.g., *"find the exact design from https://example.com/portfolio"*), run `python -m graphify_brain by-project "<url-or-name>"`.
3. **Capture Everything Continuously**: Save confirmed `preference`, `decision`, `fix`, `component`, `pattern`, or `antipattern` nodes with `--project-name` and `--project-url` when applicable.
4. **Finalize Projects**: When completing a project, run `python -m graphify_brain finalize-project --name "<project>" --url "<url>"` to write `graphify-out/projects/<slug>.md`.
5. **Zero-Retraining Laptop Reset**: Before wiping a machine, run `python -m graphify_brain export --output brain-backup.zip`. On the fresh machine, install this skill and run `python -m graphify_brain import --bundle brain-backup.zip --target .`—`AGENT_CONTEXT.md` refreshes automatically.
