#!/usr/bin/env bash
# Smoke test for the kit's own docs: the command that clones the kit names its real repository,
# never a <placeholder>. Spec: specs/20261214-210024-fix-quickstart-clone-url/
set -euo pipefail
KIT="$(cd "$(dirname "$0")/.." && pwd)"
URL_LINE='git clone https://github.com/otari/agent-kit.git ~/tools/agent-kit'
FORK_NOTE='# using a fork or an internal mirror? clone that URL instead'

# Prints file:line for every kit clone line (both "git clone" and "agent-kit" on it) that holds a
# <placeholder>, in DIR's README.md, docs/ and adapters/. Missing ones are skipped; "no match" is success;
# a file that can't be read is an error. Paths are matched on the line's text, not the file's path.
kit_clone_placeholders() {
  local dir="$1" files
  files=$(cd "$dir" && for t in README.md docs adapters; do [ -e "$t" ] && find "$t" -type f -name '*.md'; done; true)
  [ -n "$files" ] || return 0
  ( cd "$dir" && printf '%s\n' "$files" | while IFS= read -r f; do
      awk -v f="$f" '/git clone/ && /agent-kit/ && /<[^>]+>/ { print f ":" FNR }' "$f" || exit 2
    done )
}

# AC-1, SC-002: no kit clone line in README.md, docs/ or adapters/ holds a <placeholder>
OUT=$(kit_clone_placeholders "$KIT")
if [ -n "$OUT" ]; then
  echo "placeholder instead of a URL in a kit clone line (use: $URL_LINE):"; echo "$OUT"; exit 1
fi

# AC-1, AC-2, SC-003: README and the overview show the same, real clone command
for f in README.md docs/overview.md; do
  grep -qF "$URL_LINE" "$KIT/$f" || { echo "$f: missing the kit clone line: $URL_LINE"; exit 1; }
done

# AC-3: the README tells teams they can clone their own fork or mirror
grep -qF "$FORK_NOTE" "$KIT/README.md" || { echo "README.md: missing the fork/mirror note: $FORK_NOTE"; exit 1; }

# AC-4, SC-004: self-test — the guard catches the old placeholder when it is put back
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
mkdir -p "$T/bad" "$T/ok"
sed "s|$URL_LINE|git clone <your-remote>/agent-kit ~/tools/agent-kit|" "$KIT/README.md" > "$T/bad/README.md"
OUT=$(kit_clone_placeholders "$T/bad")
[[ "$OUT" == README.md:* ]] || { echo "self-test: the guard missed a restored <your-remote> placeholder"; exit 1; }

# FR-005: project examples and placeholders outside kit clone lines are not flagged
printf '%s\n' "$URL_LINE" 'git clone … && cd project' 'see specs/<feature>/spec.md' > "$T/ok/README.md"
OUT=$(kit_clone_placeholders "$T/ok")
[ -z "$OUT" ] || { echo "self-test: the guard flagged lines it should leave alone:"; echo "$OUT"; exit 1; }

echo "SMOKE DOCS OK"
