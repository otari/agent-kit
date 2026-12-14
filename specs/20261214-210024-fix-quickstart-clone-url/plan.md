# Implementation Plan: Real clone URL in the quick start

**Branch**: `fix-quickstart-clone-url` | **Date**: 2026-12-14 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/20261214-210024-fix-quickstart-clone-url/spec.md`

## Summary

Replace the `<your-remote>/agent-kit` placeholder in the two kit clone commands (`README.md` quick start,
`docs/overview.md` "Setting up a project") with `https://github.com/otari/agent-kit.git`, add a one-line
fork/mirror note under the README command, and add a smoke suite `tests/smoke-docs.sh` that fails when a kit
clone line in user-facing docs holds an angle-bracket placeholder (AC-4) and checks both docs show the same
command (AC-2). Docs and tests only; no CLI code changes.

## Technical Context

**Language/Version**: Markdown docs; bash for the smoke test (Python 3.11+ CLI untouched)

**Primary Dependencies**: none (grep/sed from the base system only)

**Storage**: N/A

**Testing**: bash smoke tests in `tests/`, run with `for t in tests/smoke*.sh; do bash "$t" || echo "FAIL $t"; done`

**Target Platform**: macOS, Linux (and Git Bash on Windows) — the test uses only POSIX grep options

**Project Type**: CLI generator (documentation change)

**Performance Goals**: N/A (test runs in well under a second)

**Constraints**: stdlib/base-tools only; test output captured into a variable before `grep -q`

**Scale/Scope**: 2 doc lines changed, 1 note added, 1 new test file (~25 lines), 1 CHANGELOG line

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **I. Generator, Not a Runtime** — pass: no runtime behaviour touched.
- **II. Standard Library Only** — pass: no new dependencies; test uses bash + grep.
- **III. Hands Off the User's Machine and History** — pass: docs only; the kit still never clones or installs
  anything itself. Nothing is committed for the user.
- **IV. Reproducible, Respectful Output** — pass: no generated files change, so `agentkit sync` output is
  unaffected.
- **V. Code Decides How** — pass: the "no placeholder" rule is enforced by a test, not by prose.
- **VI. People Hold the Gates** — pass: spec approved by the user before this plan; plan awaits approval.
- **VII. Tested and Traceable** — pass: AC-1…AC-5 each map to a check in `tests/smoke-docs.sh` or the manual
  quickstart (see [quickstart.md](quickstart.md)); new suite runs with the existing loop.

Post-design re-check: unchanged, all pass. No violations, so Complexity Tracking is empty.

## Project Structure

### Documentation (this feature)

```text
specs/20261214-210024-fix-quickstart-clone-url/
├── spec.md
├── plan.md              # this file
├── research.md          # Phase 0
├── quickstart.md        # Phase 1: validation guide
└── checklists/requirements.md
```

No `data-model.md` (no data entities) and no `contracts/` (no CLI, file-format or schema interface changes).

### Source Code (repository root)

```text
README.md                # quick start: real URL + fork/mirror note          (FR-001, FR-003)
docs/overview.md         # "Setting up a project": same URL                  (FR-002)
tests/smoke-docs.sh      # NEW: placeholder guard + same-command check       (FR-004, FR-005)
CHANGELOG.md             # one line in the next release's entry              (FR-006)
CLAUDE.md                # Layout: test suite count / list, if it names them
```

**Structure Decision**: Single project, existing layout. The guard is a new suite rather than a block in
`tests/smoke.sh` because it needs no temp project or `agentkit` run, and a separate file makes the failure
obvious in the loop output (`FAIL tests/smoke-docs.sh`).

## Design

**Kit clone line** — a line in `README.md`, `docs/**/*.md` or `adapters/**/*.md` that contains both
`git clone` and `agent-kit`. Project examples (`git clone … && cd project`) don't name `agent-kit`, so they
are neither changed nor flagged (FR-005). `CHANGELOG.md` and `specs/` are outside the scanned set
(history is not rewritten).

**`tests/smoke-docs.sh` checks**
1. No kit clone line contains `<…>` (regex `<[^>]+>`); on failure print `file:line` and exit 1 (AC-4).
2. `README.md` and `docs/overview.md` each contain the exact line
   `git clone https://github.com/otari/agent-kit.git ~/tools/agent-kit` (AC-1, AC-2, SC-003).
3. `README.md` contains the fork/mirror note (AC-3).
4. Self-test: run check 1 against a temp copy of the README with the old placeholder restored and assert it
   fails (SC-004) — proves the guard actually bites.
Ends with `echo "SMOKE DOCS OK"` like the other suites.

**README note wording** (comment inside the code block, so the block stays copy-pasteable):
`# using a fork or an internal mirror? clone that URL instead`

## Risks

- **Branch base**: this branch is cut from `main` (0.7.7); 0.7.8 is still on its own branch and also edits
  `CHANGELOG.md` and `CLAUDE.md`. Add the CHANGELOG line only once the release version is known, after 0.7.8
  lands, or rebase onto it first — otherwise a trivial merge conflict.
- **Repo moves**: if the repo leaves `github.com/otari/agent-kit`, check 2 fails and points at both lines —
  intended.

## Complexity Tracking

None.
