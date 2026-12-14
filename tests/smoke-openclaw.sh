#!/usr/bin/env bash
# Smoke test for OpenClaw output: workspace "Where you are" block, agents.json5 / entries.json, doctor checks.
# Never touches the real ~/.openclaw: HOME points into a temp folder.
set -euo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"
AK="$KIT/bin/agentkit"
T="$(mktemp -d)"
trap 'rm -rf "$T"' EXIT
export HOME="$T/home"; mkdir -p "$HOME"
unset OPENCLAW_CONFIG_PATH OPENCLAW_INCLUDE_ROOTS || true
# "! cmd" never stops a set -e script; use nope for negative checks
nope() { if "$@"; then echo "FAIL: unexpected match: $*" >&2; exit 1; fi; }

new_project() {   # $1 = folder; a Laravel-ish project with the OpenClaw target on
  mkdir -p "$1/.specify/memory"; cd "$1"
  git init -q -b main && git commit -q --allow-empty -m init
  echo '{"require":{"laravel/framework":"^11.0"}}' > composer.json
  "$AK" init --yes > /dev/null
  grep -q '^openclaw = true' agentkit.toml
}

fake_oc_config() {   # $1 = path; a minimal OpenClaw config with one inline agent and a secret
  mkdir -p "$(dirname "$1")"
  printf '{\n  "agents": {\n    "entries": {\n      "main": {\n        "identity": {\n          "emoji": "🦞"\n        }\n      }\n    }\n  },\n  "channels": {\n    "x": {\n      "token": "SECRET"\n    }\n  }\n}\n' > "$1"
}

# --- sync output (AC-1, AC-2, AC-4, AC-26) ---
P="$T/proj"; new_project "$P"
ROOT="$(pwd -P)"
"$AK" sync > /dev/null
N=0
for A in .agentkit/openclaw/workspaces/*/AGENTS.md; do
  N=$((N + 1))
  [ "$(head -1 "$A")" = "## Where you are — read first" ]
  [ "$(grep -c "$ROOT\`" "$A")" -ge 2 ]                       # project root line + cd line
  grep -q "project root not reachable" "$A"
  nope grep -q "## Project location" "$A"
done
[ "$N" -ge 4 ]
J5=.agentkit/openclaw/agents.json5
[ "$(grep -c 'workspace = instructions only; code lives in' "$J5")" -eq "$N" ]
grep -q "entries: {" "$J5"; nope grep -q "list: \[" "$J5"
python3 - "$ROOT" <<'EOF'
import json, sys
root = sys.argv[1]
d = json.load(open(".agentkit/openclaw/entries.json"))      # strict JSON
assert d and all(k.startswith("proj-") for k in d), d.keys()
for k, e in d.items():
    assert e["workspace"] == f"{root}/.agentkit/openclaw/workspaces/{k}", e["workspace"]
    assert "id" not in e and e["tools"]["profile"] == "coding"
assert d["proj-orchestrator"]["subagents"]["requireAgentId"] is True
labels = {"orchestrator": ("Orchestrator", "🧭"), "product-owner": ("Product Owner", "📋"),
          "backend": ("Backend", "🛠"), "frontend": ("Frontend", "🎨"), "qa": ("QA", "🔍"), "jira": ("Jira", "🎫")}
for k, e in d.items():
    name, emoji = labels[k[len("proj-"):]]
    assert e["identity"] == {"name": f"{name} · proj", "emoji": emoji}, e["identity"]
EOF
grep -q 'identity: { name: "Backend · proj", emoji: "🛠" }' "$J5"
OUT=$("$AK" sync); nope grep -q "^wrote" <<<"$OUT"           # second sync writes nothing

# --- doctor: workspaces (AC-5) ---
OUT=$("$AK" doctor || true)
echo "$OUT" | grep -q "✓ OpenClaw workspaces: $N of $N exist on this machine"

# --- doctor: project moved (AC-6) ---
mv "$P" "$T/moved"; cd "$T/moved"
OUT=$("$AK" doctor || true)
echo "$OUT" | grep -q "✗ OpenClaw paths point to $ROOT, but the project is at $(pwd -P)"
echo "$OUT" | grep -q "agentkit sync — OpenClaw reloads it; restart the gateway if not"
"$AK" sync > /dev/null
OUT=$("$AK" doctor || true); echo "$OUT" | grep -q "✓ OpenClaw workspaces"

# --- doctor: OpenClaw off → no OpenClaw checks (AC-7) ---
sed 's/^openclaw = true/openclaw = false/' agentkit.toml > agentkit.toml.new && mv agentkit.toml.new agentkit.toml
"$AK" sync > /dev/null
OUT=$("$AK" doctor || true)
nope grep -q "OpenClaw " <<<"$OUT"

# ================= agentkit openclaw link (US3) and doctor link checks (US4) =================
FAKEBIN="$T/fakebin"; mkdir -p "$FAKEBIN"
cat > "$FAKEBIN/openclaw" <<'EOF'
#!/bin/sh
# fake `openclaw config validate --json`: answer from $FAKE_OC_VALID
[ "$1 $2" = "config validate" ] || exit 2
if [ "${FAKE_OC_VALID:-true}" = true ]; then echo '{"valid": true}'
else echo '{"valid": false, "issues": [{"path": "agents.entries", "message": "bad include"}]}'; fi
EOF
chmod +x "$FAKEBIN/openclaw"
HAS_REAL_OC=0; command -v openclaw > /dev/null 2>&1 && HAS_REAL_OC=1

L="$T/linkp"; new_project "$L"; LR="$(pwd -P)"
"$AK" sync > /dev/null
INC="$LR/.agentkit/openclaw/entries.json"
C="$T/oc/openclaw.json"; fake_oc_config "$C"; cp "$C" "$T/orig.json"

# sync tells whether OpenClaw knows the agents (AC-25)
OUT=$("$AK" sync); grep -q "OpenClaw not found on this machine" <<<"$OUT"
OUT=$(OPENCLAW_CONFIG_PATH="$C" "$AK" sync); grep -q "OpenClaw: not linked — run agentkit openclaw link" <<<"$OUT"

# no answer → refuse, even with --yes (AC-20)
for flags in "" "--yes"; do
  RC=0; OUT=$("$AK" openclaw link --config "$C" $flags < /dev/null 2>&1) || RC=$?
  [ "$RC" -eq 1 ]; grep -q "link needs an answer; run it in a terminal" <<<"$OUT"
  cmp -s "$C" "$T/orig.json"; [ ! -e "$C.bak" ]
done
# answer no → nothing changes (AC-18)
OUT=$(printf 'n\n' | "$AK" openclaw link --config "$C"); grep -q "no change" <<<"$OUT"
cmp -s "$C" "$T/orig.json"; [ ! -e "$C.bak" ]
# answer yes → backup, include added, other settings and agents kept (AC-17, AC-23, AC-24, AC-39)
OUT=$(printf 'y\nn\n' | PATH="$FAKEBIN:$PATH" "$AK" openclaw link --config "$C")
cmp -s "$C.bak" "$T/orig.json"
nope grep -q SECRET <<<"$OUT"
grep -q "OPENCLAW_INCLUDE_ROOTS=$LR/.agentkit/openclaw" <<<"$OUT"
grep -q "restart the gateway once" <<<"$OUT"
python3 - "$C" "$INC" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1]))
e = d["agents"]["entries"]
assert e["$include"] == sys.argv[2], e["$include"]
assert e["main"] == {"identity": {"emoji": "🦞"}}, e["main"]
assert d["channels"] == {"x": {"token": "SECRET"}}
assert list(d) == ["agents", "channels"] and list(e) == ["$include", "main"], (list(d), list(e))
EOF
# second run → already linked, unchanged (AC-19)
cp "$C" "$T/linked.json"
OUT=$(printf 'n\n' | "$AK" openclaw link --config "$C"); grep -q "already linked" <<<"$OUT"
cmp -s "$C" "$T/linked.json"
OUT=$(OPENCLAW_CONFIG_PATH="$C" "$AK" sync); grep -q "OpenClaw: linked ✓" <<<"$OUT"

# doctor: linked, include roots (AC-27, AC-39)
OUT=$(OPENCLAW_CONFIG_PATH="$C" "$AK" doctor || true)
grep -q "✓ OpenClaw: linked (include in" <<<"$OUT"
grep -q "! OPENCLAW_INCLUDE_ROOTS doesn't include" <<<"$OUT"
OUT=$(OPENCLAW_CONFIG_PATH="$C" OPENCLAW_INCLUDE_ROOTS="$LR/.agentkit/openclaw" "$AK" doctor || true)
nope grep -q "OPENCLAW_INCLUDE_ROOTS" <<<"$OUT"
mkdir -p "$HOME/.openclaw"; printf 'ANTHROPIC_API_KEY=SECRET\nOPENCLAW_INCLUDE_ROOTS="%s"\n' "$LR" > "$HOME/.openclaw/.env"
OUT=$(OPENCLAW_CONFIG_PATH="$C" "$AK" doctor || true)
nope grep -q "OPENCLAW_INCLUDE_ROOTS" <<<"$OUT"; nope grep -q SECRET <<<"$OUT"
OUT=$(printf 'n\n' | "$AK" openclaw link --config "$C"); nope grep -q "OPENCLAW_INCLUDE_ROOTS=" <<<"$OUT"
grep -q "picks up changes automatically" <<<"$OUT"
rm "$HOME/.openclaw/.env"

# a second project → $include becomes a list, the first one stays first
M="$T/other"; new_project "$M"; MR="$(pwd -P)"; "$AK" sync > /dev/null
printf 'y\nn\n' | "$AK" openclaw link --config "$C" > /dev/null
python3 -c "import json,sys; i=json.load(open(sys.argv[1]))['agents']['entries']['\$include']; assert i == [sys.argv[2], sys.argv[3]], i" "$C" "$INC" "$MR/.agentkit/openclaw/entries.json"
cd "$L"

# OpenClaw's own check fails → backup restored (AC-40)
fake_oc_config "$C"; cp "$C" "$T/before.json"
RC=0; OUT=$(printf 'y\nn\n' | FAKE_OC_VALID=false PATH="$FAKEBIN:$PATH" "$AK" openclaw link --config "$C") || RC=$?
[ "$RC" -eq 1 ]; grep -q "running: openclaw config validate --json" <<<"$OUT"
grep -q "agents.entries: bad include" <<<"$OUT"; grep -q "restored .* from backup" <<<"$OUT"
cmp -s "$C" "$T/before.json"
if [ "$HAS_REAL_OC" -eq 0 ]; then
  rm -f "$C.bak"; OUT=$(printf 'y\nn\n' | "$AK" openclaw link --config "$C"); grep -q "couldn't verify — run: openclaw config validate" <<<"$OUT"
fi

# a config that can't be rewritten safely → print the lines, change nothing (AC-21)
printf '{\n  // my comment\n  "agents": {}\n}\n' > "$T/oc/commented.json"; cp "$T/oc/commented.json" "$T/commented.orig"
RC=0; OUT=$(printf 'y\n' | "$AK" openclaw link --config "$T/oc/commented.json") || RC=$?
[ "$RC" -eq 1 ]; grep -q "Can't edit .* safely" <<<"$OUT"; grep -q "\"\$include\": \"$INC\"" <<<"$OUT"
cmp -s "$T/oc/commented.json" "$T/commented.orig"; [ ! -e "$T/oc/commented.json.bak" ]

# doctor: merged by hand / not linked / stale / missing include / no config (AC-28 – AC-31)
python3 - "$INC" "$T/oc/merged.json" <<'EOF'
import json, sys
entries = json.load(open(sys.argv[1]))
json.dump({"agents": {"entries": dict({"main": {}}, **entries)}}, open(sys.argv[2], "w"), indent=2)
EOF
OUT=$(OPENCLAW_CONFIG_PATH="$T/oc/merged.json" "$AK" doctor || true); grep -q "✓ OpenClaw: merged by hand, ids and paths match" <<<"$OUT"
fake_oc_config "$T/oc/bare.json"
OUT=$(OPENCLAW_CONFIG_PATH="$T/oc/bare.json" "$AK" doctor || true)
grep -q "✗ OpenClaw doesn't know this project's agents" <<<"$OUT"; grep -q "→ agentkit openclaw link" <<<"$OUT"
sed "s|$LR/|/old/place/|" "$T/oc/merged.json" > "$T/oc/stale.json"
OUT=$(OPENCLAW_CONFIG_PATH="$T/oc/stale.json" "$AK" doctor || true); grep -q "✗ OpenClaw agents differ from the generated file" <<<"$OUT"
printf '{"agents": {"entries": {"$include": "/old/place/.agentkit/openclaw/entries.json"}}}\n' > "$T/oc/missing.json"
OUT=$(OPENCLAW_CONFIG_PATH="$T/oc/missing.json" "$AK" doctor || true)
grep -q "✗ OpenClaw includes a file that no longer exists: /old/place/.agentkit/openclaw/entries.json" <<<"$OUT"
python3 -c "
import json; d = json.load(open('$T/oc/missing.json'))
d['agents']['entries']['\$include'] = '/old/place/.agentkit/openclaw/entries.json'
json.dump(d, open('$T/oc/missing.json', 'w'), indent=2); open('$T/oc/missing.json', 'a').write('\n')"
printf 'y\nn\n' | "$AK" openclaw link --config "$T/oc/missing.json" > /dev/null          # link replaces it
python3 -c "import json,sys; assert json.load(open(sys.argv[1]))['agents']['entries']['\$include'] == sys.argv[2]" "$T/oc/missing.json" "$INC"
OUT=$(OPENCLAW_CONFIG_PATH="$T/oc/nothing-here.json" "$AK" doctor || true); grep -q "· OpenClaw config not found" <<<"$OUT"

# Orchestrator as the default agent (AC-33 – AC-35)
fake_oc_config "$C"; rm -f "$C.bak"
OUT=$(printf 'y\ny\n' | "$AK" openclaw link --config "$C")
grep -q "Make the Orchestrator (linkp-orchestrator) the default agent?" <<<"$OUT"
python3 -c "import json,sys; d=json.load(open(sys.argv[1])); assert d['agents']['defaults']['systemAgent']['agentId']=='linkp-orchestrator', d; assert d['channels']=={'x':{'token':'SECRET'}}" "$C"
OUT=$(OPENCLAW_CONFIG_PATH="$C" "$AK" doctor || true); nope grep -q "Default agent is" <<<"$OUT"
OUT=$(printf 'n\n' | "$AK" openclaw link --config "$C"); grep -q "already linked" <<<"$OUT"; nope grep -q "default agent?" <<<"$OUT"
python3 - "$C" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
d["agents"]["defaults"] = {"model": {"primary": "x"}, "systemAgent": {"agentId": "other"}}
open(sys.argv[1], "w").write(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
PY
OUT=$(printf 'n\n' | "$AK" openclaw link --config "$C")
grep -q "The default agent is other. Replace it with the Orchestrator (linkp-orchestrator)?" <<<"$OUT"
python3 -c "import json,sys; d=json.load(open(sys.argv[1]))['agents']['defaults']; assert d=={'model':{'primary':'x'},'systemAgent':{'agentId':'other'}}, d" "$C"
OUT=$(OPENCLAW_CONFIG_PATH="$C" "$AK" doctor || true)
grep -q "! Default agent is other, not the Orchestrator" <<<"$OUT"
printf 'y\n' | "$AK" openclaw link --config "$C" > /dev/null
python3 -c "import json,sys; d=json.load(open(sys.argv[1]))['agents']['defaults']; assert d=={'model':{'primary':'x'},'systemAgent':{'agentId':'linkp-orchestrator'}}, d" "$C"

echo "smoke-openclaw OK"
