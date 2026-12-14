#!/usr/bin/env bash
# Smoke test for the doctor report and framework-aware source folders (Nuxt 4 / Nuxt 3, frontend-only).
set -euo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"
AK="$KIT/bin/agentkit"
T="$(mktemp -d)"
export OPENCLAW_CONFIG_PATH="$T/no-openclaw.json"   # never read this machine's real OpenClaw config
PKG='{"scripts":{"build":"nuxt build","lint":"eslint ."},"dependencies":{"nuxt":"^4.1.0","vue":"^3.5.0"},"devDependencies":{"typescript":"^5.6.0"}}'

# Nuxt 4: code in app/
P="$T/nuxt4"; mkdir -p "$P"/{app/pages,.specify/memory}; cd "$P"
git init -q -b main && git commit -q --allow-empty -m init
echo "$PKG" > package.json; touch app/app.vue
"$AK" init --yes > /dev/null
grep -q '^path = "app"' agentkit.toml
"$AK" sync > /dev/null
OUT=$("$AK" doctor || true)
echo "$OUT" | grep -q "^agent-kit .* · doctor · nuxt4"
echo "$OUT" | grep -q "^Project  — fix once, commit"
echo "$OUT" | grep -q "^This machine  — each developer"
echo "$OUT" | grep -q "✓ frontend code in app/"
! echo "$OUT" | grep -q "no test command\|static analysis"          # no backend → no backend command warnings
echo "$OUT" | grep -q "! no frontend test command"
echo "$OUT" | grep -q "· no e2e command (optional)"
echo "$OUT" | tail -1 | grep -q "^✗ 2 problems"   # unwritten constitution + uncommitted setup
# wrong path → the hint names the detected folder
sed -i 's|^path = "app"|path = "src"|' agentkit.toml
OUT=$("$AK" doctor || true)
echo "$OUT" | grep -q "✗ frontend folder 'src/' not found"
echo "$OUT" | grep -q 'set roles.frontend.path = "app"'
# This machine comes last
[ "$(echo "$OUT" | grep -E '^(Project|Skills|This machine)' | tail -1 | cut -c1-12)" = "This machine" ]

# Nuxt 3: code at the root
P="$T/nuxt3"; mkdir -p "$P"/{pages,.specify/memory}; cd "$P"
git init -q -b main && git commit -q --allow-empty -m init
echo "${PKG/\^4.1.0/^3.13.0}" > package.json; touch app.vue
"$AK" init --yes > /dev/null
grep -q '^path = "."' agentkit.toml

# setup in git: untracked → ✗, committed → ✓, changed → !
P="$T/git"; mkdir -p "$P"/{app/pages,.specify/memory}; cd "$P"
git init -q -b main && git commit -q --allow-empty -m init
echo "$PKG" > package.json; touch app/app.vue; git add package.json app; git commit -qm app
OUT=$("$AK" init --yes); echo "$OUT" | grep -q "commit the setup to main"
"$AK" sync > /dev/null
OUT=$("$AK" doctor || true); echo "$OUT" | grep -q "✗ agent-kit setup isn't committed: .agentkit/, .claude/, AGENTS.md, agentkit.toml"
echo "$OUT" | grep -q 'on main: git add agentkit.toml'
git add -A && git commit -qm "chore: add agent-kit setup"
OUT=$("$AK" doctor || true); echo "$OUT" | grep -q "✓ agent-kit setup committed"
! git status --porcelain | grep -q openclaw                              # OpenClaw files stay out of git
echo "# local" >> AGENTS.md
OUT=$("$AK" doctor || true); echo "$OUT" | grep -q "! agent-kit setup has uncommitted changes: AGENTS.md"
grep -q "git ls-tree --name-only main -- agentkit.toml .specify" .agentkit/roles/orchestrator.md
echo "smoke-doctor OK"
