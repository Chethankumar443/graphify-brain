#!/usr/bin/env bash
set -euo pipefail

BUNDLE_PATH="${1:-}"
echo "=== Graphify Brain — Ubuntu/Linux Fresh-Laptop Bootstrap ==="

if [[ -n "$BUNDLE_PATH" ]]; then
  echo "Importing SHA-256 verified brain bundle: $BUNDLE_PATH"
  PYTHONPATH=src python3 -m graphify_brain import --bundle "$BUNDLE_PATH" --target .
fi

echo "Running standalone verification gate..."
python3 scripts/verify.py
echo "Done! See SKILLS_CATALOG.md for optional graphifyy and skills.sh installs."
