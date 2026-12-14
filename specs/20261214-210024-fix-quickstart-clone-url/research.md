# Research: Real clone URL in the quick start

## URL form
- **Decision**: `https://github.com/otari/agent-kit.git`
- **Rationale**: The repo is public (`gh repo view`, 2026-12-14). HTTPS clones anonymously, so the very first
  command needs no GitHub account or SSH key.
- **Alternatives**: `git@github.com:otari/agent-kit.git` (fails without an SSH key on GitHub);
  `gh repo clone otari/agent-kit` (needs the gh CLI); keeping a placeholder (the bug).

## Fork / mirror guidance
- **Decision**: one comment line inside the README code block.
- **Rationale**: stays next to the command, keeps the block copy-pasteable (comments are ignored by the shell).
- **Alternatives**: a prose paragraph under the block (easy to miss); an env var like `AGENTKIT_REPO`
  (over-engineered for a one-off clone).

## Where the guard lives
- **Decision**: new `tests/smoke-docs.sh`.
- **Rationale**: no temp project needed; picked up by the existing `tests/smoke*.sh` loop; a named failure.
- **Alternatives**: a block in `tests/smoke.sh` (mixes concerns); a check in `agentkit doctor` (doctor checks
  user projects, not the kit's own docs).

## What counts as a kit clone line
- **Decision**: `git clone` + `agent-kit` on one line, in `README.md`, `docs/`, `adapters/`.
- **Rationale**: matches both real occurrences; excludes project examples and historical files.
- **Alternatives**: flag every `<…>` in docs (false positives: `<feature>`, `<change>` and friends are
  legitimate placeholders elsewhere).
