#!/usr/bin/env bash
# Smoke test for the framework install/init step: --yes never installs, `setup` without a terminal only prints,
# and the step itself calls the CLIs with non-interactive flags. Uses fake CLIs — nothing is downloaded.
set -euo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"
AK="$KIT/bin/agentkit"
T="$(mktemp -d)"; FAKE="$T/bin"; LOG="$T/calls.log"; mkdir -p "$FAKE"; : > "$LOG"
for cmd in npm uv; do
  printf '#!/usr/bin/env bash\necho "%s $*" >> "%s"\n' "$cmd" "$LOG" > "$FAKE/$cmd"
done
# fake `openspec`: advertises the 2.x flags in --help, logs, creates openspec/ on init
cat > "$FAKE/openspec" <<EOF
#!/usr/bin/env bash
if [[ " \$* " == *" --help "* ]]; then echo "--tools <tools> --scope <scope> --no-copilot-cloud"; exit 0; fi
echo "openspec \$*" >> "$LOG"; [ -t 0 ] && { echo "stdin is a terminal" >> "$LOG"; exit 3; }
[ "\$1" = init ] && mkdir -p openspec/specs openspec/changes; echo "done"
EOF
cat > "$FAKE/specify" <<EOF
#!/usr/bin/env bash
if [[ " \$* " == *" --help "* ]]; then echo "--integration --script --force --ignore-agent-tools"; exit 0; fi
echo "specify \$*" >> "$LOG"; [ "\$1" = init ] && mkdir -p .specify/memory; echo "done"
EOF
cat > "$FAKE/node" <<'EOF'
#!/usr/bin/env bash
echo v22.0.0
EOF
chmod +x "$FAKE"/*
export PATH="$FAKE:$PATH"

P="$T/app"; mkdir -p "$P"; cd "$P"
git init -q -b main && git commit -q --allow-empty -m init
echo '{"require":{"laravel/framework":"^12.0"}}' > composer.json

# 1. --yes: never installs or initialises anything
"$AK" init --yes > /dev/null
test ! -s "$LOG"; test ! -d .specify

# 2. `agentkit setup` without a terminal: prints the commands, runs nothing
OUT=$("$AK" setup < /dev/null)
echo "$OUT" | grep -q "Not a terminal"
echo "$OUT" | grep -q "specify init --here --integration claude"
test ! -s "$LOG"

# 3. the step itself (answer "yes"): Spec Kit gets --force/--ignore-agent-tools, OpenSpec gets --tools/--scope
cat > "$T/drive.py" <<'PY'
import sys, tomllib; from pathlib import Path
sys.path.insert(0, sys.argv[1] + "/lib")
from agentkit_setup import offer
class Yes:
    def yes(self, q, default=True): return True
fw = sys.argv[2]
meta = tomllib.loads(Path(sys.argv[1], "frameworks", fw + ".toml").read_text())
offer(Yes(), Path("."), fw, meta, {"claude_code": True, "codex": True, "openclaw": True})
PY
python3 "$T/drive.py" "$KIT" speckit > "$T/out1"
grep -q "^specify init --here --integration claude --script sh --force --ignore-agent-tools" "$LOG"
test -d .specify; grep -q "GitHub Spec Kit is set up" "$T/out1"
python3 "$T/drive.py" "$KIT" speckit > "$T/out2"           # already set up → silent no-op
test ! -s "$T/out2"
python3 "$T/drive.py" "$KIT" openspec > "$T/out3"
grep -q "^openspec init --tools claude,codex,openclaw --scope project --no-copilot-cloud" "$LOG"
! grep -q "stdin is a terminal" "$LOG"
test -d openspec; grep -q "OpenSpec is set up" "$T/out3"
! grep -qE "^(npm|uv) " "$LOG"                             # CLIs present → no install

# 4. joining a project: folder came from git, CLI missing → install only, never init, version recorded/compared
F2="$T/bin2"; L2="$T/calls2.log"; mkdir -p "$F2"; : > "$L2"
cat > "$F2/uv" <<EOF
#!/usr/bin/env bash
echo "uv \$*" >> "$L2"
if [ "\$1" = tool ] && [ "\$2" = install ]; then
  printf '#!/usr/bin/env bash\nif [ "\$1" = --version ]; then echo "specify 1.9.0"; exit 0; fi\necho "specify \$*" >> "$L2"\n' > "$F2/specify"
  chmod +x "$F2/specify"
fi
EOF
chmod +x "$F2/uv"
P2="$T/joined"; mkdir -p "$P2/.specify"; cd "$P2"
printf '{"speckit_version": "1.4.0"}\n' > .specify/init-options.json
PATH="$F2:/usr/bin:/bin" python3 "$T/drive.py" "$KIT" speckit > "$T/out4"
grep -q "is not installed on this machine" "$T/out4"
grep -q "^uv tool install specify-cli" "$L2"
! grep -q "^specify init" "$L2"                            # never re-initialises a committed project
grep -q "set up with 1.4.0" "$T/out4"
grep -q "1.9.0 installed — matches the project (1.4.0)" "$T/out4"
PATH="$F2:/usr/bin:/bin" python3 "$T/drive.py" "$KIT" speckit > "$T/out5"   # now present → quiet
test ! -s "$T/out5"
echo "smoke-setup OK"
