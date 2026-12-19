# AGENTS.md — graphify-brain

## Mandatory Verification Gate
```powershell
python scripts/verify.py
```
Do not report work complete unless `python scripts/verify.py` exits with status `0`.

## Decision Rules (Step 4)
- Keep this project 100% standalone with zero imports from sibling folders.
- Query `graphify-out/graph.json` before inventing new UI patterns, animations, or architectures.
- Never store API keys, tokens, `.env` files, or credentials in the knowledge graph.
