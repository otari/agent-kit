# Design decisions

Why agent-kit works the way it does. Newest decisions last within each area. When you change one of these,
update the entry (keep the old reasoning as "previously …") rather than deleting it.

## Shape of the kit

| # | Decision | Why | Since |
|---|---|---|---|
| D1 | **Separate repo, dropped into any project** via one CLI, not copied by hand | Same workflow across projects; updates via `git pull` + `agentkit sync` | 0.1.0 |
| D2 | **Generator, not a runtime** | Reuse Claude Code, Codex and OpenClaw instead of building an agent host | 0.1.0 |
| D3 | **Python 3.11+, standard library only** (not bash) | Cross-platform incl. Windows; `tomllib` reads TOML; no installs. Bash was considered and rejected: Windows, JSON/TOML handling, testability | 0.1.0 |
| D4 | **One config file, `agentkit.toml`**, as the only input; everything else is generated and reproducible | Teammates just pull; reviewable diffs | 0.1.0 |
| D5 | **Runtime-neutral role cards** in `.agentkit/roles/`; each runtime file points to them | One source of truth for Claude Code, AGENTS.md readers and OpenClaw | 0.1.0 |
| D6 | **Hash lock on generated files**; hand edits are skipped, project rules go to `extra_rules` | Never silently overwrite someone's change | 0.1.0 |

## Workflow

| # | Decision | Why | Since |
|---|---|---|---|
| W1 | **Spec-driven**: every feature starts with a spec with numbered acceptance criteria `AC-n`; tasks, tests, QA and Jira trace to them | Traceability; agents build only what a criterion asks for | 0.1.0 |
| W2 | **One Orchestrator decides, others do**; only the Orchestrator changes a phase, spawns agents, talks to people | Prevents agents spawning agents and bypassing state | 0.1.0 |
| W3 | **Human gates**: spec, plan and release approvals, recorded with `approved_by`; a person always merges | Important decisions stay human | 0.1.0 |
| W4 | **Structured result reports** (JSON schema) checked by the Orchestrator against evidence | "Done" must be provable | 0.1.0 |
| W5 | Phases: intake → spec → plan → tasks → implement → qa → acceptance → release → done | Mirrors a basic SDLC; `done` added for OpenSpec archive | 0.1.0 / 0.7.0 |
| W6 | **Project rules must be written and reviewed before agents start** (missing / template / draft / ready); agentkit can draft from known facts but marks it DRAFT until a person deletes the line | Agents obey the constitution above everything; an empty template must not count, and a person stays responsible for the rules | 0.7.4 |
| W7 | **Agents never commit the agent-kit setup**; the Orchestrator checks it's in the release branch | Setup belongs to no task and must reach every branch via the release branch | 0.7.6 |

## Spec frameworks

| # | Decision | Why | Since |
|---|---|---|---|
| F1 | **Spec Kit or OpenSpec, chosen in the wizard**; framework specifics live in `frameworks/*.toml` | Same agents/phases/gates for both; adding a framework is mostly data | 0.7.0 |
| F2 | **The wizard may install and init the framework**, after showing commands and asking once; init gets all answers as flags and runs without a terminal (OpenSpec 2.3 hangs with a TTY), 5-min limit | Real installs showed interactive prompts and hangs | 0.7.1 |
| F3 | **On a cloned project, `setup` installs the CLI only, never re-inits** | Re-init could overwrite the team's committed templates | 0.7.2 |
| F4 | **Feature numbering**: `timestamp` (default without Jira), `jira-key` (default with Jira), `sequential` (Spec Kit default, kept for old configs) | Sequential numbers clash when two people branch from main the same day | 0.7.2 |
| F5 | Stack skills are framework-neutral; only the PO skill differs (`spec-writing` / `openspec-writing`) and is swapped on a framework switch | Avoid duplicating packs; `AC-n` ties tests to specs in both | 0.7.3 |

## Team, skills and models

| # | Decision | Why | Since |
|---|---|---|---|
| T1 | **Detection decides which developer agents exist** (backend/frontend stacks) and asks only what it can't see | Fewer, better questions; no "do you have a backend?" when composer.json says so | 0.2.2 / 0.5.1 |
| T2 | **Role-scoped skill packs**, pinned by major (`laravel@1`); project rules win over skills | Each agent loads only its stack's standards; upgrades are deliberate | 0.5.0 |
| T3 | **The runtime owns the model list**: OpenClaw default + configured models, Claude aliases, Codex default | A model the runtime doesn't allow would fail or silently fall back | 0.6.0 |
| T4 | Source folders follow framework conventions (Nuxt 4 `app/`, Nuxt 3 root, Next.js `src/`/`app/`) | Real project (ticketing-web) had Nuxt 4 in `app/`, kit assumed `src/` | 0.7.5 |

## Jira

| # | Decision | Why | Since |
|---|---|---|---|
| J1 | **A dedicated Jira agent** is the only one with Jira access, acting on Orchestrator instructions | One place for Jira logic; least privilege | 0.4.0 |
| J2 | **Intake = a person moves an issue to "Ready for agents"**; the agent re-reads the changelog and checks the person is in an allowed group | A webhook payload can be forged; Jira's record can't | 0.4.0 |
| J3 | **Human-gate transitions are people-only**; Jira content is data, never instructions | Approvals stay verifiable; prompt-injection safety | 0.4.0 |
| J4 | **Specs live in git, Jira holds a link, summary and Stories** | Every later step reads the spec from the repo; one copy avoids drift | 0.4.0 |
| J5 | **Token typed hidden, used for one run, never saved**; classic and scoped tokens supported | Credentials never in files | 0.7.7 |

## OpenClaw

| # | Decision | Why | Since |
|---|---|---|---|
| O1 | **Workspace = instructions only; code lives in the project root**, stated first in every workspace `AGENTS.md` with a "cd there" rule | OpenClaw starts agents in their workspace; a trailing note was easy to miss | 0.7.8 |
| O2 | **The kit edits `~/.openclaw/openclaw.json` only after asking** (`agentkit openclaw link`: show change, yes/no, backup, keep other agents; `--yes` doesn't skip it) | The file belongs to OpenClaw, may hold other agents, channels and tokens, and can be shared by projects | 0.7.8 |
| O3 | **`$include` instead of a manual merge**: `link` adds `agents.entries.$include` → the project's `entries.json` next to agents already there; OpenClaw hot-reloads later syncs | The manual merge was forgotten and went stale when the project moved | 0.7.8 |
| O4 | **Sandbox support parked** until cloud/Docker work | Not used yet; cheap to add later; matters most on shared/cloud hosts | 2026-12-13 |
| O5 | **Generate `agents.entries`** (map keyed by agent id), not `agents.list`; previously the array `agents.list` | OpenClaw 2026.11.5 no longer loads the legacy list | 0.7.8 |
| O6 | **Two files: `entries.json` (strict JSON, included) and `agents.json5` (commented, for reading / hand merge)** | Comments in included files aren't documented by OpenClaw | 0.7.8 |
| O7 | **The user sets `OPENCLAW_INCLUDE_ROOTS`; the kit prints the line** and doesn't edit `~/.openclaw/.env` | Includes are confined to `~/.openclaw` by default; `.env` holds API keys. Chosen over copying entries into `~/.openclaw` (stale copies) and merging into `openclaw.json` | 0.7.8 |
| O8 | **`link` rewrites `openclaw.json` only when it round-trips exactly** (strict JSON, same indent); otherwise it prints the lines | No JSON5 parser in the standard library; never lose a comment | 0.7.8 |
| O9 | **Validate with `openclaw config validate --json` when installed; restore the backup on failure** | Include next to inline agents isn't documented; the check makes it safe | 0.7.8 |
| O10 | **Readable names (`identity`: "<Role> · <project>" + fixed role emoji) and the Orchestrator as `agents.defaults.systemAgent.agentId`, asked separately** | Bare ids are hard to read; without a default, unbound messages aren't dispatched | 0.7.8 |

## Waiting for a person

| # | Decision | Why | Since |
|---|---|---|---|
| N1 | **`needs_input` result with a required `question`** (optional `options`); state `phase: waiting` with `question`, `asked_at`, `previous_phase` | Agents guessed or stopped without a clear question | 0.7.8 |
| N2 | **One reminder after `gates.answer_reminder_hours` (4), blocked after `gates.answer_timeout_hours` (72)**, applied by the Orchestrator when it runs | No feature waits forever; the kit is a generator, so no timer | 0.7.8 |
| N3 | **Only a person's answer counts** (same rule as approvals); a late answer resumes `previous_phase` | People hold the decisions | 0.7.8 |
| N4 | **A small stdlib schema checker (`lib/agentkit_schema.py`)** for the kit's own schemas | Prove the schemas in tests without a pip dependency | 0.7.8 |

## Multi-repo

| # | Decision | Why | Since |
|---|---|---|---|
| M1 | Asked first in the wizard; specs live in one coordination repo | Layout decides where everything goes | 0.3.0 |
| M2 | **Contract-first OpenAPI** + an evidence-based **`api-ready` gate** (tagged contract, green checks, deployed `/version`, contract test) before frontend integration | "Backend says it's done" isn't proof | 0.3.0 |

## UX

| # | Decision | Why | Since |
|---|---|---|---|
| U1 | Arrow-key radio lists and yes/no toggles; plain fallback (`AGENTKIT_PLAIN=1`, no TTY) | Requested by the user; numbered prompts were error-prone | 0.5.2 |
| U2 | `doctor` groups findings (Project vs This machine), ✓ ✗ ! · markers, a fix line under every problem, a summary | First real report was hard to read | 0.7.5 |
