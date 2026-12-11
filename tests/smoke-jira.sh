#!/usr/bin/env bash
# Smoke test for the Jira agent: generated files, rules in other roles, YAML-safe frontmatter, doctor vs a mock Jira.
set -euo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"
AK="$KIT/bin/agentkit"
P="$(mktemp -d)/rune-app"
mkdir -p "$P"/{app,resources/js,tests/e2e,.specify/memory}
cd "$P"
git init -q -b pre-production && git commit -q --allow-empty -m init
echo "# Constitution" > .specify/memory/constitution.md
PORT=$(( 20000 + RANDOM % 20000 ))
sed -e 's/^kit_version = .*/kit_version = "'"$(cat "$KIT/VERSION")"'"/' -e "s|^site = .*|site = \"http://127.0.0.1:$PORT\"|" \
    "$KIT/examples/laravel-vue-jira.toml" > agentkit.toml
"$AK" sync > /dev/null
test -f .agentkit/roles/jira.md && test -f .claude/agents/jira.md
! grep -q "^tools:" .claude/agents/jira.md                 # Jira agent inherits tools (Atlassian MCP)
grep -q "^## Jira" .agentkit/roles/orchestrator.md
grep -q "Jira: RUNE-120" .agentkit/roles/backend.md
grep -q "allowAgents.*rune-app-jira" .agentkit/openclaw/agents.json5
! grep -rq --exclude-dir=skills "{{" .agentkit/roles .claude AGENTS.md
python3 - <<'PY'
import glob, json
for f in glob.glob(".claude/agents/*.md") + glob.glob(".claude/commands/*.md"):
    fm = open(f, encoding="utf-8").read().split("---")[1]
    for line in fm.strip().splitlines():
        k, v = line.split(": ", 1)
        assert not (": " in v and not v.startswith('"')), (f, line)
        if v.startswith('"'):
            json.loads(v)
try:
    import yaml
    for f in glob.glob(".claude/agents/*.md"):
        yaml.safe_load(open(f, encoding="utf-8").read().split("---")[1])
except ImportError:
    pass
PY
# disabling Jira removes its files
python3 - <<'PY'
from pathlib import Path
p = Path("agentkit.toml"); p.write_text(p.read_text().replace("[jira]\nenabled = true", "[jira]\nenabled = false"))
PY
"$AK" sync > /dev/null
test ! -f .claude/agents/jira.md && ! grep -q "^## Jira" .agentkit/roles/orchestrator.md
python3 - <<'PY'
from pathlib import Path
p = Path("agentkit.toml"); p.write_text(p.read_text().replace("[jira]\nenabled = false", "[jira]\nenabled = true"))
PY
"$AK" sync > /dev/null
# doctor against a mock Jira
python3 "$KIT/tests/mock_jira.py" "$PORT" "" & MOCK=$!
trap 'kill $MOCK 2>/dev/null' EXIT
sleep 1
OUT=$(JIRA_EMAIL=agents@example.com JIRA_API_TOKEN=secret NO_PROXY=127.0.0.1 no_proxy=127.0.0.1 "$AK" doctor || true)
echo "$OUT" | grep -q "project RUNE reachable"
echo "$OUT" | grep -q "phase statuses"
echo "$OUT" | grep -q "service account has the permissions"
OUT=$(JIRA_EMAIL=agents@example.com JIRA_API_TOKEN=wrong NO_PROXY=127.0.0.1 no_proxy=127.0.0.1 "$AK" doctor || true)
echo "$OUT" | grep -q "rejected the credentials"
# no credentials → the hint says where to create a token
OUT=$(env -u JIRA_EMAIL -u JIRA_API_TOKEN "$AK" doctor || true)
echo "$OUT" | grep -q "id.atlassian.com/manage-profile/security/api-tokens"
# wizard helpers: project list, live checks, wrong token handled, nothing written
NO_PROXY=127.0.0.1 no_proxy=127.0.0.1 python3 - "$KIT" "$PORT" <<'PY'
import sys; sys.path.insert(0, sys.argv[1] + "/lib")
from agentkit_jira import Jira, JiraError, connect
site = f"http://127.0.0.1:{sys.argv[2]}"
j = Jira(site, "agents@example.com", "secret")
assert j.projects() == [("OPS", "Operations"), ("RUNE", "Rune")], j.projects()
assert "Ready for agents" in j.project_statuses("RUNE")["Story"]
try:
    Jira(site, "agents@example.com", "wrong").projects(); raise SystemExit("wrong token accepted")
except JiraError:
    pass
class A:
    interactive = True
    def __init__(s, a): s.a = list(a)
    def pick(s, q, o, d): return s.a.pop(0)
    def text(s, q, d="", **k): return s.a.pop(0)
    def secret(s, q): return s.a.pop(0)
assert connect(A(["yes", "agents@example.com", "wrong"]), site) is None   # falls back to typing the key
assert connect(A(["no"]), site) is None
assert connect(A(["yes", "agents@example.com", "secret"]), site).projects_cache
PY
! grep -q "secret" agentkit.toml
echo "SMOKE JIRA OK  ($P)"
