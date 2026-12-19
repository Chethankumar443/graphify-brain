# PRD — Graphify Brain: Universal Portable Agent Memory (`graphify-brain`)

## 1. Core Ideology
`graphify-brain` is **not** just a UI component library—it is your **portable, role-agnostic AI agent identity and lifetime memory vault**.

1. **Zero-Retraining Laptop Resets**: Before wiping your laptop (e.g., every 6 months), export your entire Graphify brain, `GEMINI.md`, `rules.md`, `AGENTS.md`, `MEMORY.md`, project recaps, and `AGENT_CONTEXT.md` into one SHA-256 verified ZIP. On the fresh machine, install the skill and run `import`—your AI agent immediately knows your usual cases, preferences, decisions, fixes, and what NOT to do with zero manual retraining.
2. **Any Role, Any Decision**: Captures `preference` (usual cases / how you work), `decision` (architectural & product choices + rationale), `fix` (root causes + solutions), `component` / `pattern` (UI animations, API patterns, workflows), and `antipattern` (mistakes never to repeat) across **every** role (`frontend`, `backend`, `mobile`, `ai-ml`, `devops`, `product`, etc.).
3. **Website / Project Reverse Lookup & Finalization**: Give the agent a website URL or project name (e.g., `https://example.com/portfolio`) and retrieve every component, design element, decision, and fix used in that project. When finishing any project, run `finalize-project` to generate a detailed Markdown recap (`graphify-out/projects/<slug>.md`) stored permanently inside the vault.
4. **Instant Agent Orientation (`AGENT_CONTEXT.md`)**: Automatically compiles a concise Markdown brief ("What to Do / Usual Cases", "What NOT to Do / Anti-Patterns", "Decisions & Fixes", "Projects & Websites") so any agent reads one file and behaves like your trained collaborator immediately.
