# Implementation Plan: agent-kit 0.7.8 — OpenClaw linking, project root, and "waiting for an answer"

**Branch**: `0.7.8-openclaw-link-needs-input` | **Date**: 2026-12-13 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/20261213-191822-openclaw-link-needs-input/spec.md` (approved 2026-12-13)

## Summary

Ship the agreed 0.7.8 scope from `docs/plan-0.7.8.md`, corrected by the OpenClaw docs check (see
[research.md](research.md)):

1. Every OpenClaw workspace `AGENTS.md` opens with a "Where you are — read first" block; doctor checks workspaces
   and stale paths.
2. A `needs_input` result status, a `waiting` feature state, reminder/timeout gates, and a stdlib schema validator
   to prove both schemas.
3. `agentkit openclaw link`: adds `agents.entries.$include` → `<project>/.agentkit/openclaw/entries.json` to
   `openclaw.json` after asking, with backup, round-trip-safe editing and `openclaw config validate` + rollback when
   the CLI is available; tells the user to set `OPENCLAW_INCLUDE_ROOTS` and restart once.
4. Doctor reports linked / merged / not linked / stale / no config, the include-roots variable, and the default agent.
5. Generated entries switch from the legacy `agents.list` to `agents.entries`, gain `identity`, and the Orchestrator
   can be made `agents.defaults.systemAgent.agentId`.
6. Docs, CHANGELOG, version 0.7.8, new `tests/smoke-openclaw.sh`.

### Changes to the plan from the docs check (user decisions, 2026-12-13)

| Plan | Now | Why |
|---|---|---|
| `agents.list` array | `agents.entries` map (D-1) | `list` is legacy and doesn't load on 2026.11.5 |
| include `agents.json5` | include a separate strict-JSON `entries.json` (D-4) | comments in included files undocumented |
| include path accepted as is | user sets `OPENCLAW_INCLUDE_ROOTS=<project>/.agentkit/openclaw` (D-2) | includes are confined to `~/.openclaw` by default |
| inline + include: stop and ask | include inside `agents.entries` next to inline agents, validate + roll back (D-3) | user choice |
| "restart the gateway" after every change | restart once after setting the variable; later changes hot-reload (D-5) | hot-reload docs |

The spec gets matching wording fixes (AC-6, AC-17, AC-25, AC-26) and two new criteria: **AC-39** (link prints the
`OPENCLAW_INCLUDE_ROOTS` line; doctor ✓/! for it) and **AC-40** (link validates with `openclaw config validate`
when available and restores the backup on failure).

## Technical Context

**Language/Version**: Python 3.11+ (stdlib only); bash for smoke tests

**Primary Dependencies**: none (Principle II). OpenClaw 2026.11.5 is an *external* target, never imported.

**Storage**: files — generated files under `.agentkit/`, the user's `~/.openclaw/openclaw.json` (edited only by
`link`, after a yes)

**Testing**: `tests/smoke*.sh` (bash + `python3 -c`); new `tests/smoke-openclaw.sh`; a fake `openclaw` script on
`PATH` in tests to exercise validate/rollback

**Target Platform**: macOS, Linux, Windows (path-list separator `:` / `;` from `os.pathsep`)

**Project Type**: CLI generator

**Performance Goals**: n/a (one-shot CLI; config files are a few KB)

**Constraints**: no new dependencies; never print or change credentials; `--yes` never answers link's questions;
re-running sync with no changes writes nothing

**Scale/Scope**: 6 roles, ~40 generated files per project; one OpenClaw config per machine with N projects

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Check | Result |
|---|---|---|
| I. Generator, not a runtime | link edits a config file once; no agent hosting, no timers. Reminder/timeout are rules in the Orchestrator card, applied when it runs. | ✓ |
| II. Standard library only | JSON edit via `json` + round-trip check; schema validator hand-written; `subprocess` for optional `openclaw config validate`. | ✓ |
| III. Hands off the machine | link asks before every write, `--yes` doesn't skip, writes `.bak`, shows the exact change; runs `openclaw config validate` (read-only) only if installed and shows the command first. Doesn't edit `~/.openclaw/.env` (holds API keys) — prints the line instead. No secret is printed. | ✓ |
| IV. Reproducible output | `entries.json` and `agents.json5` are generated, hash-locked; absolute paths are inputs from the project location, so re-sync in place is a no-op. | ✓ |
| V. Code decides how | "Where you are" block, identity names, emojis, messages, link/doctor logic are code/templates; the Orchestrator card only states the waiting rules. | ✓ |
| VI. People hold the gates | `needs_input` answers count only from a person; link changes the user's machine only on their yes. | ✓ |
| VII. Tested and traceable | ACs AC-1 – AC-40; new smoke suite + additions to `smoke.sh`; every task will name its ACs. | ✓ |
| Interface stability | New command `agentkit openclaw link`; new `[gates]` keys with defaults (old configs keep working); `agents.json5` shape change noted in CHANGELOG with the migration step (re-link or re-merge). | ✓ |

Post-design re-check (after Phase 1): unchanged, all ✓. No Complexity Tracking entries.

## Project Structure

### Documentation (this feature)

```text
specs/20261213-191822-openclaw-link-needs-input/
├── spec.md
├── plan.md              # this file
├── research.md          # Phase 0: docs check + decisions D-1 – D-11
├── data-model.md        # Phase 1: entities and state transitions
├── quickstart.md        # Phase 1: validation run guide
├── contracts/
│   ├── cli-openclaw-link.md      # command, prompts, messages, exit codes
│   ├── doctor-openclaw.md        # doctor lines and fixes
│   ├── generated-openclaw-files.md  # AGENTS.md header, agents.json5, entries.json, openclaw.json edit
│   └── schemas.md                # result/state schema changes, gates keys
├── checklists/requirements.md
└── tasks.md             # Phase 2 (/speckit-tasks)
```

### Source Code (repository root)

```text
bin/agentkit                 # sync: header block, entries.json, identity, link status; doctor checks;
                             #   new `openclaw link` subcommand (argparse) calling lib
lib/agentkit_openclaw.py     # NEW: config locate/read/round-trip check, link plan + apply + rollback,
                             #   include-roots check, status for sync/doctor (linked/merged/stale/none)
lib/agentkit_schema.py       # NEW: stdlib JSON Schema subset validator
lib/agentkit_init.py         # [gates] answer_reminder_hours / answer_timeout_hours defaults
roles/orchestrator.md        # needs_input → waiting → reminder → blocked rules
roles/_common.md             # result statuses list includes needs_input (workers)
workflow/result.schema.json  # needs_input + question/options (allOf if/then)
workflow/state.schema.json   # phase waiting + waiting object
workflow/examples/result.needs_input.json   # NEW
templates/agentkit.toml      # new gates keys + kit_version 0.7.8
adapters/openclaw.md, README.md, docs/overview.md, CHANGELOG.md, VERSION, docs/decisions.md, docs/roadmap.md
tests/smoke-openclaw.sh      # NEW
tests/smoke.sh               # needs_input validates / fails without question
```

**Structure Decision**: keep the existing layout; put OpenClaw config logic in a new `lib/agentkit_openclaw.py`
(like `agentkit_jira.py`) so `bin/agentkit` stays the CLI wiring. Validator in its own module so doctor can reuse it
later.

## Phase 0 — Research

Done: [research.md](research.md). No open NEEDS CLARIFICATION.

## Phase 1 — Design

- Entities and transitions: [data-model.md](data-model.md)
- Contracts: [contracts/](contracts/)
- Validation guide: [quickstart.md](quickstart.md)

## Build order (input for /speckit-tasks)

1. Schema validator + result/state schema changes + example + `smoke.sh` additions (AC-8, AC-9, AC-14, AC-16).
2. Gates keys in init/template + Orchestrator card rules (AC-10 – AC-13, AC-15).
3. Sync: "Where you are" block, drop trailing location (single repo), entries map, identity, `entries.json`,
   comments (AC-1 – AC-4, AC-26, AC-32).
4. `lib/agentkit_openclaw.py`: status detection (AC-27 – AC-31) → doctor lines incl. workspaces, stale paths,
   include roots, default agent (AC-5 – AC-7, AC-35, AC-39).
5. `agentkit openclaw link` + default-agent question + validate/rollback (AC-17 – AC-24, AC-33, AC-34, AC-40);
   sync "linked ✓" line (AC-25).
6. `tests/smoke-openclaw.sh` covering 3–5.
7. Docs, decisions (D-1 – D-11 → `docs/decisions.md`), roadmap, CHANGELOG, VERSION, all suites (AC-36 – AC-38).

## Complexity Tracking

No constitution violations.
