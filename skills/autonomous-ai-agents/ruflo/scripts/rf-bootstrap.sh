#!/usr/bin/env bash
# rf-bootstrap.sh — headless Ruflo bootstrap for a Hermes-driven project.
# Usage: bash rf-bootstrap.sh [project-dir]
# Idempotent: re-running upgrades nothing, just re-checks.
set -uo pipefail

PROJ="${1:-$PWD}"
cd "$PROJ" || { echo "no such dir: $PROJ"; exit 1; }

RF="ruflo"
if ! command -v ruflo >/dev/null 2>&1; then
  echo "[warn] no global 'ruflo' binary — using npx (slower). Install: npm i -g ruflo@latest"
  RF="npx -y ruflo@latest"
fi

echo "== ruflo: $($RF --version 2>&1 | tail -1)"

if [ ! -f .claude-flow/config.yaml ]; then
  echo "== init (minimal, no Claude Code surface, no telemetry)"
  $RF init --minimal --skip-claude --no-signup --no-telemetry-prompt \
           --no-skills-sh --no-plugin-install --no-global 2>&1 | tail -4
else
  echo "== init: already initialized (.claude-flow/config.yaml present)"
fi

echo "== memory init"
$RF memory init 2>&1 | grep -Ei "sqlite|vector|hnsw|temporal|error" | head -5

echo "== doctor"
$RF doctor 2>&1 | tail -5

cat <<'EOF'

Next:
  ruflo memory search -q "<task keywords>"      # recall before you plan
  ruflo hooks pre-task --description "<task>"   # agent type + model tier
  ruflo swarm init --topology hierarchical --max-agents 4
  ... do the work in Hermes (terminal / delegate_task) ...
  ruflo memory store -k "<slug>" --value "<what worked>" --namespace patterns
  ruflo daemon stop                              # when the run is over
EOF
