# Quickstart validation: Real clone URL in the quick start

Prerequisites: network access, git, a shell (zsh or bash).

1. **AC-1 — copy-paste works**: in an empty temp dir, take the clone line from `README.md` verbatim, changing
   only the target path to the temp dir:
   `git clone https://github.com/otari/agent-kit.git "$TMPDIR/ak-check"` → clones, and `bin/agentkit` exists.
2. **AC-2 / AC-3**: read both docs; the clone lines match and the README has the fork/mirror comment.
   `bash tests/smoke-docs.sh` checks this automatically.
3. **AC-4 — guard bites**: `bash tests/smoke-docs.sh` includes a self-test against a copy with the old
   placeholder; to see it by hand, put `<your-remote>` back in `README.md` and run the suite → it fails and
   prints `README.md:<line>`. Revert afterwards.
4. **AC-5 — everything green**:
   `for t in tests/smoke*.sh; do bash "$t" || echo "FAIL $t"; done` → no `FAIL` lines.
