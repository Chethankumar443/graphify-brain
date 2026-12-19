# SKILLS_CATALOG.md — Curated Skills & Tools (Ask Before Installing)

Per `GEMINI.md` Skills Discovery policy (`Discover -> Recommend -> Get Permission -> Install -> Read Instructions -> Apply -> Verify`), confirm installation scope (**Project-level** vs **Global-level**) before running any external install command below.

## 1. Core External Tools
- **Graphify CLI** (`Graphify-Labs/graphify`, Apache-2.0):
  ```powershell
  uv tool install graphifyy
  graphify install
  graphify antigravity install
  ```
- **Codebase Memory MCP** (`DeusData/codebase-memory-mcp`, MIT — for live intra-repo symbol/call-graph navigation):
  - See official releases at `https://github.com/DeusData/codebase-memory-mcp`
- **`find-skills`** (`vercel-labs/skills`, 4.9M+ installs on `skills.sh`):
  ```powershell
  # Project-level:
  npx skills add https://github.com/vercel-labs/skills --skill find-skills -y
  # Global-level (only with explicit approval):
  npx skills add https://github.com/vercel-labs/skills --skill find-skills -g -y
  ```

## 2. Recommended Companion Skills from `skills.sh` (Verified Sources)
| Skill | Source | Purpose |
| --- | --- | --- |
| `webapp-testing` | `anthropics/skills` | Playwright UI & frontend verification |
| `vercel-react-best-practices` | `vercel-labs/agent-skills` | React/Next.js performance guardrails |
| `web-design-guidelines` | `vercel-labs/agent-skills` | UI/UX & accessibility checks |
| `codebase-design` | `mattpocock/skills` | Clean architectural decomposition |
| `writing-for-agents` | `mattpocock/skills` | Lean `AGENTS.md` & skill authoring |
| `python-testing-patterns` | `wshobson/agents` | Pytest & TDD patterns |
