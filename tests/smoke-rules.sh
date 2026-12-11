#!/usr/bin/env bash
# Smoke test for project rules: template / draft / written, for Spec Kit and OpenSpec.
set -euo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"
AK="$KIT/bin/agentkit"
T="$(mktemp -d)"

# --- Spec Kit: untouched template → doctor fails, sync warns, Orchestrator card has the stop
P="$T/sk"; mkdir -p "$P"/{app,.specify/memory}; cd "$P"
git init -q -b main && git commit -q --allow-empty -m init
echo '{"require":{"laravel/framework":"^12.0"}}' > composer.json
printf '# [PROJECT_NAME] Constitution\n\n### [PRINCIPLE_1_NAME]\n[PRINCIPLE_1_DESCRIPTION]\n<!-- Example: III. Test-First -->\n' > .specify/memory/constitution.md
"$AK" init --yes > /dev/null
OUT=$("$AK" sync); echo "$OUT" | grep -q "warn: Project constitution not ready (still Spec Kit's template"
OUT=$("$AK" doctor || true); echo "$OUT" | grep -q "✗ Project constitution not ready: still Spec Kit's template (\[PRINCIPLE_1_DESCRIPTION\]"
grep -q "do not start: tell the person" .agentkit/roles/orchestrator.md

# draft from facts: DRAFT marker → still not ready; known facts present; no invented principles
python3 - "$KIT" <<'PY'
import sys; from pathlib import Path
sys.path[:0] = [sys.argv[1] + "/lib", sys.argv[1] + "/bin"]
import importlib.machinery, importlib.util
loader = importlib.machinery.SourceFileLoader("ak", sys.argv[1] + "/bin/agentkit")
ak = importlib.util.module_from_spec(importlib.util.spec_from_loader("ak", loader)); loader.exec_module(ak)
from agentkit_rules import write_draft
cfg = ak.load_config(Path("."))
write_draft(Path("."), cfg)
PY
C=.specify/memory/constitution.md
grep -q "DRAFT — review before use" $C
grep -q "php artisan test" $C                       # detected command
grep -q "Laravel (PHP) 12" $C                       # detected stack + version
grep -q "Open questions" $C
! grep -q "Library-First\|CLI Interface" $C          # no template examples carried over
! grep -qE "\[[A-Z][A-Z_]{2,}\]" $C                  # no placeholders left
OUT=$("$AK" doctor || true); echo "$OUT" | grep -q "not ready: drafted by agentkit and not reviewed yet"

# reviewed: delete the DRAFT line → ready
sed -i '/DRAFT — review before use/d' $C
OUT=$("$AK" doctor || true); echo "$OUT" | grep -q "✓ Project constitution written"
OUT=$("$AK" sync); ! echo "$OUT" | grep -q "not ready"

# --- OpenSpec: config with only comments → template; draft keeps OpenSpec's comments
P="$T/os"; mkdir -p "$P"/{app,openspec/specs,openspec/changes}; cd "$P"
git init -q -b main && git commit -q --allow-empty -m init
echo '{"require":{"laravel/framework":"^12.0"}}' > composer.json
printf 'schema: spec-driven\n\n# Project context (optional)\n# Example:\n#   context: |\n#     Write all artifacts in Spanish\n' > openspec/config.yaml
"$AK" init --yes > /dev/null
OUT=$("$AK" doctor || true); echo "$OUT" | grep -q "no \`context:\` or \`rules:\` yet"
python3 - "$KIT" <<'PY'
import sys; from pathlib import Path
sys.path[:0] = [sys.argv[1] + "/lib"]
import importlib.machinery, importlib.util
loader = importlib.machinery.SourceFileLoader("ak", sys.argv[1] + "/bin/agentkit")
ak = importlib.util.module_from_spec(importlib.util.spec_from_loader("ak", loader)); loader.exec_module(ak)
from agentkit_rules import write_draft
write_draft(Path("."), ak.load_config(Path(".")))
PY
Y=openspec/config.yaml
head -1 $Y | grep -q "^schema: spec-driven"
grep -q "^context: |" $Y && grep -q "^rules:" $Y
grep -q "Write all artifacts in Spanish" $Y           # OpenSpec's own comments kept
python3 -c "import sys; t=open('$Y').read(); assert t.count('schema:')==1"
OUT=$("$AK" doctor || true); echo "$OUT" | grep -q "not ready: drafted by agentkit"
sed -i '/DRAFT — review before use/d' $Y
OUT=$("$AK" doctor || true); echo "$OUT" | grep -q "✓ OpenSpec project context written"
echo "smoke-rules OK"
