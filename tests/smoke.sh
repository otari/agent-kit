#!/usr/bin/env bash
# Smoke test: init → doctor → sync → idempotent re-sync → hand-edit protection → disable role.
set -euo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"
AK="$KIT/bin/agentkit"
P="$(mktemp -d)/demo-app"
mkdir -p "$P"/{app,resources/js,tests,.specify/memory}
cd "$P"
git init -q -b pre-production && git commit -q --allow-empty -m "init"
echo "# Constitution" > .specify/memory/constitution.md
echo "# My own notes" > AGENTS.md
echo '{"require":{"laravel/framework":"^12.0"}}' > composer.json
echo '{"dependencies":{"vue":"^3.5"}}' > package.json

"$AK" init --name demo-app
"$AK" doctor || true                       # commands like php may be missing here
"$AK" sync
test -f .agentkit/roles/orchestrator.md
test -f .claude/agents/backend.md
test -f .claude/commands/orchestrate.md
test -f .agentkit/openclaw/agents.json5
grep -q "My own notes" AGENTS.md
grep -q "agent-kit:begin" AGENTS.md
! grep -rq --exclude-dir=skills "{{" .agentkit/roles .claude AGENTS.md

OUT=$("$AK" sync); echo "$OUT" | grep -q "everything up to date"

echo "hand edit" >> .claude/agents/qa.md
OUT=$("$AK" sync); echo "$OUT" | grep -q "skipped .claude/agents/qa.md"

python3 - <<'PY'
import pathlib
p = pathlib.Path("agentkit.toml")
p.write_text(p.read_text().replace("[roles.frontend]\nenabled = true", "[roles.frontend]\nenabled = false"))
PY
"$AK" sync --force
test ! -f .claude/agents/frontend.md
echo "SMOKE OK  ($P)"

# an empty repo with --yes gets no developer agents
E="$(mktemp -d)/empty"; mkdir -p "$E"; git -C "$E" init -q
( cd "$E" && OUT=$("$AK" init --yes) && echo "$OUT" | grep -q "no developer agents" && grep -q "enabled = false" agentkit.toml )
echo "SMOKE EMPTY-REPO OK"
