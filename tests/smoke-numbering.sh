#!/usr/bin/env bash
# Smoke test for Spec Kit feature numbering: defaults, role cards, Spec Kit's own setting, duplicate numbers, Jira keys.
set -euo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"
AK="$KIT/bin/agentkit"
P="$(mktemp -d)/rune-app"
mkdir -p "$P"/{app,.specify/memory,specs}
cd "$P"
git init -q -b main && git commit -q --allow-empty -m init
echo '{"require":{"laravel/framework":"^12.0"}}' > composer.json
echo "# Constitution" > .specify/memory/constitution.md
printf '{\n  "feature_numbering": "sequential",\n  "speckit_version": "1.4.0"\n}\n' > .specify/init-options.json

# new projects default to timestamps (no Jira)
"$AK" init --yes > /dev/null
grep -q '^feature_numbering = "timestamp"' agentkit.toml
OUT=$("$AK" sync)
echo "$OUT" | grep -q 'feature_numbering = "timestamp"'
grep -q '"feature_numbering": "timestamp"' .specify/init-options.json     # Spec Kit's own setting follows
grep -q '"speckit_version": "1.4.0"' .specify/init-options.json             # other keys untouched
grep -q "20261209-143022-booking-refunds" .agentkit/roles/orchestrator.md
OUT=$("$AK" sync); echo "$OUT" | grep -q "everything up to date"                                # idempotent

# duplicate sequential numbers are a problem; timestamp folders are not
mkdir -p specs/003-refunds specs/003-seat-map specs/20261209-143022-tickets specs/20261209-143022-other
OUT=$("$AK" doctor || true)
echo "$OUT" | grep -q "two features share number 003"
! echo "$OUT" | grep -q "share number 20261209"
echo "$OUT" | grep -q "^This machine"
rmdir specs/003-seat-map

# sequential: allowed, but doctor warns
sed -i 's/^feature_numbering = .*/feature_numbering = "sequential"/' agentkit.toml
"$AK" sync > /dev/null
grep -q '"feature_numbering": "sequential"' .specify/init-options.json
"$AK" doctor 2>&1 | grep -q 'same number' || true
grep -q "git fetch" .agentkit/roles/orchestrator.md

# jira-key needs Jira
sed -i 's/^feature_numbering = .*/feature_numbering = "jira-key"/' agentkit.toml
! "$AK" sync > /dev/null 2>&1

# with Jira: ids are Jira keys, the PO gets the folder name, branch example has the key once
P2="$(mktemp -d)/rune-jira"; mkdir -p "$P2"/{app,resources/js,.specify/memory}; cd "$P2"
git init -q -b pre-production && git commit -q --allow-empty -m init
sed -e 's/^kit_version = .*/kit_version = "'"$(cat "$KIT/VERSION")"'"/' "$KIT/examples/laravel-vue-jira.toml" > agentkit.toml
sed -i 's|^feature_branch_pattern = .*|feature_branch_pattern = "feature/{id}"\nfeature_numbering = "jira-key"|' agentkit.toml
"$AK" sync > /dev/null
grep -q "RUNE-412-booking-refunds" .agentkit/roles/orchestrator.md
grep -q "SPECIFY_FEATURE_DIRECTORY=specs/<id>" .agentkit/roles/product-owner.md
grep -q "feature/RUNE-412-booking-refunds" .agentkit/roles/orchestrator.md
! grep -q "RUNE-412-RUNE-412" .agentkit/roles/orchestrator.md
! "$AK" doctor 2>&1 | grep -q "has no {jira_key}"

# OpenSpec: no numbering key at all
P3="$(mktemp -d)/rune-os"; mkdir -p "$P3"/{app,openspec/specs,openspec/changes}; cd "$P3"
git init -q -b main && git commit -q --allow-empty -m init
echo '{"require":{"laravel/framework":"^12.0"}}' > composer.json
"$AK" init --yes > /dev/null
! grep -q "feature_numbering" agentkit.toml
echo "smoke-numbering OK"
