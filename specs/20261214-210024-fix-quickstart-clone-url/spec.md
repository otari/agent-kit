# Feature Specification: Real clone URL in the quick start

**Feature Branch**: `fix-quickstart-clone-url`

**Created**: 2026-12-14

**Status**: Draft

**Input**: User description: "quick start guide is confusing coz it says <your-remote>/agent-kit instead of current repo it lives in"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Install the kit by copying the quick start (Priority: P1)

A developer who has never used agent-kit opens the README, goes to "Quick start" and copies the first
command block into a terminal. Today the clone line reads `git clone <your-remote>/agent-kit …`, which
fails (in zsh/bash it is parsed as a redirect from a file named `your-remote`) and leaves the reader
guessing where the kit actually lives. After this change the line names the kit's real public repository,
so the copied block works as-is.

**Why this priority**: It is the first command anyone runs; if it fails, nothing else in the guide is
reachable.

**Independent Test**: On a machine without the kit, paste the quick start's "once" block into a shell; the
kit is cloned to `~/tools/agent-kit` with no edits to the command.

**Acceptance Scenarios**:

1. **AC-1**: **Given** the README quick start, **When** a reader copies the clone line unchanged into a
   terminal with network access, **Then** the kit is cloned from its public repository and no placeholder
   needs to be filled in.
2. **AC-2**: **Given** the "Setting up a project" section of `docs/overview.md`, **When** a reader copies its
   clone line, **Then** it is identical to the README's and also works unchanged.

---

### User Story 2 - Teams that host their own copy (Priority: P2)

A team that forks or mirrors the kit (e.g. on an internal Git server) still needs to know it can clone from
its own copy instead.

**Why this priority**: Secondary audience; the placeholder used to serve them, so removing it must not
leave them without guidance.

**Independent Test**: Read the quick start; one short note says a fork or mirror URL can be used in place of
the public one.

**Acceptance Scenarios**:

1. **AC-3**: **Given** the quick start, **When** a reader looks for how to use their own fork or mirror,
   **Then** one short note next to the clone command says so, without turning the command itself back into a
   placeholder.

---

### User Story 3 - The placeholder does not come back (Priority: P3)

A maintainer editing the docs later does not reintroduce a non-working clone placeholder.

**Why this priority**: Cheap guard against regression; the constitution asks for a smoke test for every
user-visible change.

**Independent Test**: Put `<your-remote>` back into the README and run the smoke tests; one fails and names the
file.

**Acceptance Scenarios**:

1. **AC-4**: **Given** the smoke tests, **When** any user-facing doc (`README.md`, `docs/`, `adapters/`)
   contains a `git clone` line for the kit with a `<…>` placeholder instead of a URL, **Then** a smoke test
   fails and names the file.
2. **AC-5**: **Given** the docs after this change, **When** all smoke tests run, **Then** they pass.

### Edge Cases

- A reader without SSH keys set up for GitHub: the published URL must work for anonymous cloning (HTTPS),
  so the first command needs no account.
- The repository later moves or is renamed: the URL appears in a small, known set of places so it is easy to
  update, and the smoke check from AC-4 keeps the placeholder from creeping back in the meantime.
- Clone lines for *project* repos (`git clone … && cd project`) are illustrative, not the kit, and stay as
  they are.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The README quick start MUST give the kit's real public repository URL in its clone command,
  in a form that clones anonymously (`https://github.com/otari/agent-kit.git`).
- **FR-002**: Every other user-facing doc that tells the reader how to clone the kit (currently
  `docs/overview.md`) MUST use the same URL.
- **FR-003**: The quick start MUST include a one-line note that a fork or mirror URL may be used instead.
- **FR-004**: A smoke test MUST fail when a kit clone command in user-facing docs contains an angle-bracket
  placeholder instead of a URL, and MUST name the offending file.
- **FR-005**: Illustrative clone lines for user projects (`git clone … && cd project`) MUST NOT be changed
  or flagged.
- **FR-006**: The fix MUST be recorded in `CHANGELOG.md` with the next release.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A first-time reader can go from the README to a cloned kit by pasting the quick start's first
  block, with zero edits to the commands.
- **SC-002**: 0 occurrences of `<your-remote>` (or any other angle-bracket placeholder in a kit clone command)
  remain in user-facing docs.
- **SC-003**: The README and `docs/overview.md` show exactly the same clone command.
- **SC-004**: Reintroducing the placeholder makes the smoke test suite fail.

## Assumptions

- The kit's canonical home is the public repository `github.com/otari/agent-kit` (the repo's `origin`,
  verified public on 2026-12-14).
- HTTPS is preferred over SSH for the published command because it works without a GitHub account or keys;
  readers who prefer SSH can adapt it.
- The symlink step (`ln -s … ~/.local/bin/agentkit`) and PATH setup are out of scope; they belong to the
  roadmap's macOS smoke-test fixes.
- Historical text in `CHANGELOG.md` and `specs/` is not rewritten.
- This ships with the next release after 0.7.8 (patch-sized; version number decided at release time).
