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

# needs_input result and waiting state validate against the schemas (AC-8, AC-9, AC-14, AC-16)
python3 - "$KIT" <<'EOF'
import json, sys
kit = sys.argv[1]; sys.path.insert(0, f"{kit}/lib")
from agentkit_schema import validate
rs = json.load(open(f"{kit}/workflow/result.schema.json"))
ss = json.load(open(f"{kit}/workflow/state.schema.json"))
ex = json.load(open(f"{kit}/workflow/examples/result.needs_input.json"))
assert ex["status"] == "needs_input" and validate(ex, rs) == [], validate(ex, rs)
no_q = {k: v for k, v in ex.items() if k != "question"}
errs = validate(no_q, rs); assert errs and any("question" in e for e in errs), errs
assert validate(dict(ex, options=["a", 1]), rs), "options must be strings"
assert validate(dict(ex, status="maybe"), rs), "unknown status must fail"
done = {"role": "backend", "feature": "f", "status": "done", "summary": "ok"}
assert validate(done, rs) == []                               # question only needed for needs_input
st = json.load(open(f"{kit}/workflow/state.example.json"))
assert validate(st, ss) == [], validate(st, ss)
w = dict(st, phase="waiting", waiting={"question": "Pro rata?", "asked_at": "2026-12-14T09:00:00Z",
                                        "previous_phase": "implement", "reminded_at": None})
assert validate(w, ss) == [], validate(w, ss)
assert validate(dict(st, phase="waiting"), ss), "waiting without the waiting object must fail"
bad = dict(w, waiting={k: v for k, v in w["waiting"].items() if k != "asked_at"})
assert validate(bad, ss), "waiting without asked_at must fail"
print("schemas OK")
EOF
# answer reminder / timeout gates and the Orchestrator rules (AC-10 – AC-13, AC-15; SC-005)
grep -q "^answer_reminder_hours = 4" agentkit.toml && grep -q "^answer_timeout_hours = 72" agentkit.toml
grep -q "^answer_reminder_hours = 4 .*#" "$KIT/templates/agentkit.toml" && grep -q "^answer_timeout_hours = 72 .*#" "$KIT/templates/agentkit.toml"
ORC=$(cat .agentkit/roles/orchestrator.md)
for s in needs_input waiting "after 4 hours" "after 72 hours" "only from a person"; do grep -q "$s" <<<"$ORC" || { echo "orchestrator card lacks: $s" >&2; exit 1; }; done
grep -q "needs_input" .agentkit/roles/backend.md
echo "SMOKE NEEDS-INPUT OK"

# an empty repo with --yes gets no developer agents
E="$(mktemp -d)/empty"; mkdir -p "$E"; git -C "$E" init -q
( cd "$E" && OUT=$("$AK" init --yes) && echo "$OUT" | grep -q "no developer agents" && grep -q "enabled = false" agentkit.toml )
echo "SMOKE EMPTY-REPO OK"
