#!/usr/bin/env bash
# Smoke test for the spec-driven framework choice: OpenSpec detection, framework-specific output, switching, old configs.
set -euo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"
AK="$KIT/bin/agentkit"
P="$(mktemp -d)/rune-app"
mkdir -p "$P"/{app,resources/js,openspec/specs,openspec/changes}
cd "$P"
git init -q -b pre-production && git commit -q --allow-empty -m init
printf 'schema: spec-driven\ncontext: |\n  Laravel + Vue ticketing platform\n' > openspec/config.yaml
echo '{"require":{"laravel/framework":"^12.0"}}' > composer.json
echo '{"dependencies":{"vue":"^3.5"}}' > package.json
"$AK" init --yes > /dev/null
grep -q '^spec_framework = "openspec"' agentkit.toml                   # detected from openspec/
grep -q '^specs_dir = "openspec/changes"' agentkit.toml
grep -q '^constitution = "openspec/config.yaml"' agentkit.toml
grep -q 'openspec-writing@1' agentkit.toml                             # PO skill follows the framework
"$AK" sync > /dev/null
grep -q "/opsx:propose" .agentkit/roles/product-owner.md
grep -q "openspec/changes/<change>/state.json" .agentkit/roles/orchestrator.md
grep -q "openspec archive <change>" .agentkit/roles/orchestrator.md     # finish step
grep -q "/opsx:apply" .agentkit/roles/backend.md
grep -q "design.md" .agentkit/roles/frontend.md
grep -q "# SDLC workflow (spec-driven, OpenSpec)" .agentkit/workflow/sdlc.md
grep -q "Spec-driven framework: \*\*OpenSpec\*\*" AGENTS.md
test -f .claude/skills/product-owner-openspec-writing/SKILL.md
! grep -rqi "speckit\|spec kit\|\.specify" .agentkit/roles .agentkit/workflow/sdlc.md AGENTS.md   # no Spec Kit leftovers
! grep -rq --exclude-dir=skills "{{" .agentkit/roles .agentkit/workflow .claude AGENTS.md
OUT=$("$AK" doctor || true)
echo "$OUT" | grep -q "OpenSpec initialised"
echo "$OUT" | grep -q "OpenSpec project context written"
# switching an existing project to Spec Kit regenerates everything for Spec Kit
mkdir -p .specify/memory && echo "# C" > .specify/memory/constitution.md
python3 - <<'PY'
from pathlib import Path
p = Path("agentkit.toml"); t = p.read_text()
t = t.replace('spec_framework = "openspec"', 'spec_framework = "speckit"').replace('specs_dir = "openspec/changes"', 'specs_dir = "specs"')
t = t.replace('constitution = "openspec/config.yaml"', 'constitution = ".specify/memory/constitution.md"')
p.write_text(t)
PY
OUT=$("$AK" doctor || true); echo "$OUT" | grep -q "skill 'openspec-writing@1' is for the other framework"   # stale PO skill caught
OUT=$("$AK" sync); echo "$OUT" | grep -q "openspec-writing@1' → 'spec-writing@1'"   # ...and swapped by sync
grep -q '"spec-writing@1"' agentkit.toml
grep -q "/speckit.specify" .agentkit/roles/product-owner.md
test ! -e .claude/skills/product-owner-openspec-writing/SKILL.md && test -f .claude/skills/product-owner-spec-writing/SKILL.md
OUT=$("$AK" doctor || true); echo "$OUT" | grep -q "OpenSpec folder (openspec/) also exists"   # both folders present → warned
# a config from before 0.7 (no spec_framework) keeps working as Spec Kit
python3 - <<'PY'
from pathlib import Path
p = Path("agentkit.toml"); p.write_text(p.read_text().replace('spec_framework = "speckit"\n', ''))
PY
"$AK" sync > /dev/null && grep -q "/speckit.specify" .agentkit/roles/product-owner.md
# an unknown framework is refused clearly
sed -i 's/^\[project\]$/[project]\nspec_framework = "kiro"/' agentkit.toml
OUT=$("$AK" sync 2>&1 || true); echo "$OUT" | grep -q "spec_framework = 'kiro' is not supported"
echo "SMOKE OPENSPEC OK  ($P)"
