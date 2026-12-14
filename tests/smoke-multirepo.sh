#!/usr/bin/env bash
# Smoke test for multi-repo layout: coordination + backend + frontend repos side by side.
set -euo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"
AK="$KIT/bin/agentkit"
B="$(mktemp -d)"
for r in rune-specs rune-backend rune-frontend; do
  mkdir -p "$B/$r"; git -C "$B/$r" init -q -b pre-production; git -C "$B/$r" commit -q --allow-empty -m init
done
mkdir -p "$B/rune-specs/.specify/memory" "$B/rune-backend/app" "$B/rune-backend/docs" "$B/rune-frontend/src" "$B/rune-frontend/tests/e2e"
echo "# Constitution" > "$B/rune-specs/.specify/memory/constitution.md"
echo "openapi: 3.1.0" > "$B/rune-backend/docs/openapi.yaml"
echo "# Frontend notes" > "$B/rune-frontend/AGENTS.md"
sed 's/^kit_version = .*/kit_version = "'"$(cat "$KIT/VERSION")"'"/' "$KIT/examples/multi-repo.toml" > "$B/rune-specs/agentkit.toml"
sed -i 's|^path = "app"$|path = "app"|; s|^path = "src"$|path = "src"|' "$B/rune-specs/agentkit.toml"
cd "$B/rune-specs"
"$AK" sync
# coordination repo has every role + orchestrator files
for f in orchestrator product-owner backend frontend qa; do test -f .agentkit/roles/$f.md; done
test -f .claude/commands/orchestrate.md && test -f .agentkit/openclaw/agents.json5
grep -q "api-ready" .agentkit/roles/orchestrator.md
grep -q "add-dir ../rune-backend" .claude/commands/orchestrate.md
# OpenClaw workspaces start with "Where you are": the agent's own repo root + the coordination repo (AC-3)
COORD="$(pwd -P)"; BE="$(cd "$B/rune-backend" && pwd -P)"
WS=$(ls -d .agentkit/openclaw/workspaces/*-backend); A="$WS/AGENTS.md"
[ "$(head -1 "$A")" = "## Where you are — read first" ]
grep -q "project root\*\*: \`$BE\`" "$A"
grep -q "coordination repo: \`$COORD\`" "$A"
grep -q "^## Location" "$A"                                  # multi-repo location details kept at the end
if grep -q "## Project location" "$A"; then echo "FAIL: old location section" >&2; exit 1; fi
# backend repo: only backend
test -f "$B/rune-backend/.claude/agents/backend.md"
test ! -f "$B/rune-backend/.claude/agents/frontend.md"
test ! -f "$B/rune-backend/.claude/commands/orchestrate.md"
grep -q "owns the API contract\|You own the API contract" "$B/rune-backend/.agentkit/roles/backend.md"
# frontend repo: frontend + qa (qa.repo = frontend), own notes kept
test -f "$B/rune-frontend/.claude/agents/frontend.md" && test -f "$B/rune-frontend/.claude/agents/qa.md"
grep -q "Frontend notes" "$B/rune-frontend/AGENTS.md"
grep -q "coordination repo" "$B/rune-frontend/AGENTS.md"
! grep -q "php artisan" "$B/rune-frontend/AGENTS.md"
! grep -rq --exclude-dir=skills "{{" .agentkit/roles .claude AGENTS.md "$B/rune-backend/.agentkit/roles" "$B/rune-frontend/.agentkit/roles" "$B"/rune-*/AGENTS.md
OUT=$("$AK" sync); echo "$OUT" | grep -q "everything up to date"
"$AK" doctor > /dev/null || true
echo "SMOKE MULTI-REPO OK  ($B)"
