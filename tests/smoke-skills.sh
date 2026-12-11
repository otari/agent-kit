#!/usr/bin/env bash
# Smoke test for stack skills: defaults per stack, generated files per runtime, overrides, removal, hand-edit protection, doctor.
set -euo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"
AK="$KIT/bin/agentkit"
P="$(mktemp -d)/rune-app"
mkdir -p "$P"/{app,resources/js,tests/e2e,.specify/memory}
cd "$P"
git init -q -b pre-production && git commit -q --allow-empty -m init
echo "# Constitution" > .specify/memory/constitution.md
echo '{"require":{"laravel/framework":"^12.0"},"require-dev":{"larastan/larastan":"^3","laravel/pint":"^1"}}' > composer.json
echo '{"dependencies":{"nuxt":"^4.1.0","vue":"^3.5"},"devDependencies":{"typescript":"^5","@playwright/test":"^1"}}' > package.json
"$AK" init --yes > /dev/null
grep -q 'skills = \["php@1", "laravel@1"\]' agentkit.toml
grep -q 'skills = \["typescript@1", "vue@1", "nuxt@1"\]' agentkit.toml
grep -q 'skills = \["qa-laravel@1", "qa-vue@1", "qa-playwright@1"\]' agentkit.toml
"$AK" sync > /dev/null
# runtime-neutral copies, Claude skills, OpenClaw workspace skills, tooling
test -f .agentkit/skills/backend/laravel/core.md && test -f .agentkit/skills/backend/laravel/reference/eloquent.md
test -f .agentkit/skills/frontend/nuxt/core.md && test -f .agentkit/skills/qa/qa-playwright/core.md
test -f .claude/skills/backend-laravel/SKILL.md && test -f .claude/skills/frontend-nuxt/reference/ssr-and-data-fetching.md
test ! -e .claude/skills/backend-nuxt && test ! -e .claude/skills/frontend-laravel          # role-scoped, no cross-loading
test -f .agentkit/openclaw/workspaces/rune-app-backend/skills/laravel/SKILL.md
test ! -e .agentkit/openclaw/workspaces/rune-app-backend/skills/nuxt
test -f .agentkit/tooling/phpstan.neon && test -f .agentkit/tooling/eslint.config.mjs
grep -q "^skills: backend-php, backend-laravel" .claude/agents/backend.md
grep -q "## Your skills" .agentkit/roles/frontend.md
grep -q ".agentkit/skills/frontend/nuxt/core.md" .agentkit/roles/frontend.md
OUT=$("$AK" sync); echo "$OUT" | grep -q "everything up to date"
# override: switch frontend to Next.js → nuxt/vue skills removed, react/next added
python3 - <<'PY'
from pathlib import Path
p = Path("agentkit.toml"); t = p.read_text()
t = t.replace('skills = ["typescript@1", "vue@1", "nuxt@1"]', 'skills = ["next@1"]')
p.write_text(t)
PY
"$AK" sync > /dev/null
test ! -e .claude/skills/frontend-nuxt/SKILL.md && test ! -e .claude/skills/frontend-vue/SKILL.md
test -f .claude/skills/frontend-next/SKILL.md && test -f .claude/skills/frontend-react/SKILL.md   # dependency pulled in
grep -q "^skills: frontend-typescript, frontend-react, frontend-next" .claude/agents/frontend.md
# hand edit is protected
echo "local note" >> .claude/skills/backend-laravel/SKILL.md
OUT=$("$AK" sync); echo "$OUT" | grep -q "skipped .claude/skills/backend-laravel/SKILL.md"
"$AK" sync --force > /dev/null
# unknown skill and wrong pin are reported by doctor
python3 - <<'PY'
from pathlib import Path
p = Path("agentkit.toml"); t = p.read_text()
t = t.replace('skills = ["php@1", "laravel@1"]', 'skills = ["php@1", "laravel@2", "rails@1"]')
p.write_text(t)
PY
OUT=$("$AK" doctor || true)
echo "$OUT" | grep -q "unknown skill 'rails'"
echo "$OUT" | grep -q "pinned to @2"
# empty list = no skills for that agent
python3 - <<'PY'
from pathlib import Path
p = Path("agentkit.toml"); t = p.read_text()
t = t.replace('skills = ["php@1", "laravel@2", "rails@1"]', 'skills = []')
p.write_text(t)
PY
"$AK" sync > /dev/null
test ! -e .claude/skills/backend-laravel/SKILL.md && ! grep -q "^skills:" .claude/agents/backend.md
"$AK" skills > /dev/null && "$AK" skills --project-view > /dev/null
echo "SMOKE SKILLS OK  ($P)"
