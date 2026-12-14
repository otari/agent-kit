---
description: "Tasks: real clone URL in the quick start"
---

# Tasks: Real clone URL in the quick start

**Input**: Design documents from `specs/20261214-210024-fix-quickstart-clone-url/`

**Prerequisites**: plan.md, spec.md, research.md, quickstart.md (no data-model.md or contracts/ apply)

**Tests**: Requested by the spec (FR-004, AC-4, SC-004) and required by constitution VII: one new suite,
`tests/smoke-docs.sh`. It is written first and must fail before the docs are fixed.

**Organization**: Tasks are grouped by user story so each story can be built and checked on its own.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (US1, US2, US3)

**Constants used below**
- URL line: `git clone https://github.com/otari/agent-kit.git ~/tools/agent-kit`
- Fork note: `# using a fork or an internal mirror? clone that URL instead`
- Kit clone line: a line containing both `git clone` and `agent-kit`, in `README.md`, `docs/**/*.md` or
  `adapters/**/*.md` (not `CHANGELOG.md`, not `specs/`)

---

## Phase 1: Setup

- [X] T001 Confirm the branch is `fix-quickstart-clone-url` and the only placeholders are at `README.md:34` and `docs/overview.md:36` (`grep -rn "your-remote" README.md docs adapters`)

---

## Phase 2: Foundational (blocks all stories)

- [X] T002 Create `tests/smoke-docs.sh` skeleton in the style of the other suites: `#!/usr/bin/env bash`, `set -euo pipefail`, `KIT="$(cd "$(dirname "$0")/.." && pwd)"`, and a function `kit_clone_placeholders DIR` that:
  - looks only at those of `DIR/README.md`, `DIR/docs`, `DIR/adapters` that exist (missing ones are skipped, not an error)
  - prints `file:line` for every line containing both `git clone` and `agent-kit` that also matches `<[^>]+>` (grep -rnE, POSIX options only)
  - treats grep's "no match" (exit 1) as success and still fails on a real error (exit 2)
  - captures output into a variable before testing it (constitution VII)
  Every check added later starts with a comment naming the criteria it covers (e.g. `# AC-4, SC-004`); the file ends with `echo "SMOKE DOCS OK"`

**Checkpoint**: `bash tests/smoke-docs.sh` runs; checks are added per story below.

---

## Phase 3: User Story 1 — Install the kit by copying the quick start (Priority: P1) 🎯 MVP

**Goal**: Both kit clone commands name the real public repo and work when pasted unchanged.

**Independent Test**: `bash tests/smoke-docs.sh` passes; quickstart.md step 1 clones the kit.

### Tests for User Story 1

- [X] T003 [US1] In `tests/smoke-docs.sh`, add the check: `kit_clone_placeholders "$KIT"` output must be empty, else print it and `exit 1` (AC-1, SC-002)
- [X] T004 [US1] In `tests/smoke-docs.sh`, add the check: `README.md` and `docs/overview.md` each contain the exact URL line (`grep -qF` with the exact URL line), else name the missing file and `exit 1` (AC-2, SC-003)
- [X] T005 [US1] Run `bash tests/smoke-docs.sh` and confirm it FAILS on the current docs, naming `README.md:34` and `docs/overview.md:36`

### Implementation for User Story 1

- [X] T006 [P] [US1] Replace `git clone <your-remote>/agent-kit ~/tools/agent-kit` with the URL line in `README.md` (quick start block, line 34) (FR-001)
- [X] T007 [P] [US1] Replace the same placeholder line with the URL line in `docs/overview.md` ("Setting up a project" block, line 36) (FR-002)
- [X] T008 [US1] Run `bash tests/smoke-docs.sh`; the US1 checks pass

**Checkpoint**: MVP done: the quick start works when copied.

---

## Phase 4: User Story 2 — Teams that host their own copy (Priority: P2)

**Goal**: Readers learn they can clone a fork or mirror instead, without the command becoming a placeholder.

**Independent Test**: the README quick start block shows the fork note right above the clone line.

- [X] T009 [US2] In `tests/smoke-docs.sh`, add the check: `README.md` contains the fork note (`grep -qF`), else `exit 1` (AC-3)
- [X] T010 [US2] Insert the fork note as a comment line directly above the clone line in the `README.md` quick start block, keeping the block's existing `# once: …` comment and column alignment (FR-003)
- [X] T011 [US2] Run `bash tests/smoke-docs.sh`; the US2 check passes

---

## Phase 5: User Story 3 — The placeholder does not come back (Priority: P3)

**Goal**: The guard is proven to catch a reintroduced placeholder and to ignore project examples.

**Independent Test**: the self-test inside `tests/smoke-docs.sh` passes.

- [X] T012 [US3] In `tests/smoke-docs.sh`, add a self-test: copy `README.md` into a `mktemp -d` dir, `sed` the URL line back to `git clone <your-remote>/agent-kit ~/tools/agent-kit` (portable sed: write to a new file, no `-i`), run `kit_clone_placeholders` on it and assert the output is non-empty and contains `README.md` (AC-4, SC-004)
- [X] T013 [US3] In the same self-test, write a second temp dir whose `README.md` holds three lines: the URL line, `git clone … && cd project`, and `see specs/<feature>/spec.md`; run `kit_clone_placeholders` on it and assert it prints nothing (project examples and placeholders outside kit clone lines are not flagged). Label the check `# FR-005`
- [X] T014 [US3] Run `bash tests/smoke-docs.sh`; all checks pass and it prints `SMOKE DOCS OK`

---

## Phase 6: Polish & Cross-Cutting

- [X] T015 Run all suites: `for t in tests/smoke*.sh; do bash "$t" || echo "FAIL $t"; done`; no `FAIL` lines (AC-5)
  - **2026-12-14, macOS**: `smoke-docs`, `smoke`, `smoke-jira`, `smoke-skills` pass; `smoke-doctor`, `smoke-multirepo`, `smoke-numbering`, `smoke-openspec`, `smoke-rules`, `smoke-setup` fail identically on untouched `main` (BSD `sed -i`), so they predate this change; they belong to the roadmap's macOS smoke-test fixes
- [X] T016 Walk through `specs/20261214-210024-fix-quickstart-clone-url/quickstart.md` step 1 (clone into a temp dir with the URL from the README) and confirm `bin/agentkit` exists (AC-1, SC-001)
- [ ] T017 Add a line to `CHANGELOG.md` under the next release's heading: "Quick start: the clone command names the kit's real repo (`https://github.com/otari/agent-kit.git`) instead of `<your-remote>`; new `tests/smoke-docs.sh` keeps placeholders out" — only once 0.7.8 has landed or this branch is rebased onto it (plan Risks); otherwise leave it for the release step and say so (FR-006)
  - **Deferred**: 0.7.8 has not landed on `main` yet; add the line at release time
- [X] T018 Leave all changes uncommitted and report the diff to the person (constitution III)

---

## Dependencies & Execution Order

- T001 → T002 → US1 (T003–T008) → US2 (T009–T011) → US3 (T012–T014) → Polish (T015–T018)
- US2 and US3 only add checks to `tests/smoke-docs.sh` and depend on T002; they could run before US1, but they
  share that file with US1's checks, so run the stories in order.
- Within US1: tests T003–T005 before T006–T007 (red, then green).

## Parallel Opportunities

- T006 and T007 touch different files and can be done together.
- Everything else edits `tests/smoke-docs.sh` or `README.md` in sequence.

## Implementation Strategy

- **MVP**: Phases 1–3 (T001–T008). The reported bug is fixed and guarded.
- **Increment**: add US2 (fork note), then US3 (self-test), then Polish.
- Each checkpoint leaves `tests/smoke-docs.sh` green.
