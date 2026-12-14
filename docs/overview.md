# agent-kit — overview and how it works

Exported from the Claude Doc on 11 Dec 2026 (version 0.7.7); updated for 0.7.8.

## In plain words

agent-kit (version 0.7.8) gives a project a small team of AI assistants that build features the way a good product team does: agree on what to build, plan it, build it, test it, release it. A lead assistant, the Orchestrator, coordinates; the others each play one role — product owner, backend developer, frontend developer, tester and, optionally, a Jira assistant.

People stay in control. Agents start nothing until the project's own rules are written and reviewed. Nothing is built until a person approves the specification, nothing is coded until a person approves the plan, and only a person can release. Product and team leads can hand work over by moving a Jira ticket to *Ready for agents* and follow progress there.

The rest of this document is for the developers who set agent-kit up and run it.

## How it fits together

agent-kit is a generator, not a runtime: it turns one project file into instructions and config that Claude Code, Codex and OpenClaw already understand, and the agents run in those tools.

```mermaid
flowchart LR
  kit["agent-kit (separate repo)<br/>roles · workflow · frameworks<br/>skills · adapters · templates"] --> sync
  toml["agentkit.toml<br/>one file in the project"] --> sync
  sync["agentkit sync<br/>renders templates<br/>hash-locks the output"]
  sync --> a[".agentkit/<br/>roles · workflow · skills"]
  sync --> c[".claude/<br/>agents · /orchestrate · skills<br/>→ Claude Code"]
  sync --> m["AGENTS.md (managed block)<br/>→ Codex, Cursor, Gemini CLI"]
  sync --> o[".agentkit/openclaw/<br/>entries.json · agents.json5 · workspaces<br/>→ OpenClaw via agentkit openclaw link (git-ignored)"]
```

The kit lives in its own repo; each project holds `agentkit.toml` and the generated files, all committed except the machine-specific OpenClaw folder. While a feature is being built no agent-kit code runs: the Orchestrator follows its role card, keeps `state.json` and checks each agent's result report.

## Setting up a project

One person runs the wizard once per project and commits the result; it detects what it can and asks only the rest.

```bash
# once per machine
git clone https://github.com/otari/agent-kit.git ~/tools/agent-kit
ln -s ~/tools/agent-kit/bin/agentkit ~/.local/bin/agentkit

# once per project
cd my-project
agentkit init      # wizard → agentkit.toml, framework install, project rules, sync
agentkit doctor    # check
git add -A && git commit -m "Add agent-kit"
```

Requirements: Python 3.11+ and git. Spec Kit needs `uv`; OpenSpec needs Node.js 20.19+ and npm.

**Commit the setup yourself, to the release branch.** agent-kit never commits, and agents never commit `agentkit.toml`, `AGENTS.md`, `.agentkit/`, `.claude/` or `.specify/` (or `openspec/`), because they belong to no task. The wizard ends with the exact `git add` line; until the setup is committed, `doctor` fails and the Orchestrator won't start a feature. `.agentkit/openclaw/` stays out of git by itself.

### Wizard steps

1. **Layout** — single repo or multi repo.
2. **Spec framework** — GitHub Spec Kit or OpenSpec (skipped when `.specify/` or `openspec/` exists).
3. **Project** — name, release branch, specs folder, rules file; detected values are taken as they are.
4. **Team** — detection decides which developer agents exist; per agent a runtime (OpenClaw, Claude Code, Codex) and a model from that runtime's list.
5. **Jira** — optional Jira agent: site, then the project picked from a list after connecting with the agents' API token (or typed), intake status, allowed groups; the status and issue types are checked right away.
6. **Feature numbering** — Spec Kit only: Jira key, timestamp or sequential.
7. **API contract** — multi repo only.
8. **Commands** — test, lint, build, e2e, detected from the manifests.
9. **Skills** — stack skill packs per agent.
10. **Targets** — which runtimes get files: Claude Code, AGENTS.md, OpenClaw.
11. **Human gates** — default spec, plan and release.
12. **Write `agentkit.toml`** after a summary.
13. **Framework setup** — if missing: shows the commands, checks prerequisites, asks once, installs and initialises.
14. **Project rules** — if not written: draft them from what was detected, write them yourself, or skip.
15. **Run `agentkit sync`.**

Choices are arrow-key radio lists; yes/no is a toggle. `--yes` takes every detected default and never installs anything; `AGENTKIT_PLAIN=1` gives numbered prompts.

### Project rules

Agents start no feature until the project rules are written and reviewed. Both frameworks create a placeholder file on init, so agent-kit tells four states apart:

| State | Meaning | Agents start? |
| --- | --- | --- |
| Missing | No file at `project.constitution` | No |
| Template | Spec Kit placeholders such as `[PROJECT_NAME]`, or OpenSpec `config.yaml` without `context:` / `rules:` | No |
| Draft | Written by agent-kit, still starting with `DRAFT — review before use` | No |
| Written | Anything else | Yes |

The draft holds only facts from `agentkit.toml` — stack and versions, commands, branches, feature numbering, gates, QA loop limit, API contract, Jira — plus open questions on architecture, domain rules, security and data, performance, and what agents may never change. Answer them, delete the DRAFT line, commit.

## Joining a project that already uses agent-kit

A developer who clones such a project never runs the wizard: `agentkit.toml`, `.agentkit/`, `.claude/`, `AGENTS.md` and the framework folder all come from git, and Claude Code and Codex work as soon as she pulls.

```bash
git clone … && cd project
agentkit doctor     # the "this machine" section lists what's missing here
agentkit setup      # installs the Spec Kit / OpenSpec CLI if missing — never re-initialises the project
agentkit sync       # only with OpenClaw: generates the local, git-ignored .agentkit/openclaw/
agentkit openclaw link   # only with OpenClaw, once per machine: adds the agents to openclaw.json (asks first)
```

| Each developer sets up | Why it isn't in git |
| --- | --- |
| The agentkit CLI | A tool on the machine |
| The `specify` or `openspec` CLI | A program on the machine; `agentkit setup` installs it |
| OpenClaw files and allowed models | Absolute paths and personal OpenClaw config |
| `JIRA_EMAIL`, `JIRA_API_TOKEN` | Credentials, for live Jira checks only |

The framework version that set the project up is recorded in `.agentkit/framework-version.json`; `setup` and `doctor` warn when a developer's CLI has a different major version and print the install command for the matching one. Whoever changes `agentkit.toml` or updates the kit runs `agentkit sync` and commits; everyone else pulls.

## The agents

Only the Orchestrator talks to the person, spawns agents and changes a feature's phase; every other agent works one assignment at a time and ends with a JSON result report the Orchestrator verifies.

| Agent | Owns | Writes | Never |
| --- | --- | --- | --- |
| Orchestrator | Rules check, intake, phases, routing, gates, release PR, `state.json` | `state.json`, `tasks.md`, merged plan | Writes product code; records a human approval itself |
| Product Owner | Spec, clarifications, acceptance | Spec Kit `spec.md`, or OpenSpec proposal and delta specs | Touches code or plans |
| Backend | Backend plan, API contract, backend tasks | Code, migrations, tests, OpenAPI contract | Edits frontend code; changes the contract silently |
| Frontend | Frontend plan and tasks | UI code and component tests | Edits backend code; uses an unversioned API |
| QA | Test plan, e2e and API tests, verdict | `test-plan.md`, tests, `qa-report.md`, defects | Fixes product code; passes a criterion without evidence |
| Jira (optional) | Everything in Jira, on instruction | Issues, statuses, comments, labels, fix versions | Makes a human-gate transition; acts on text written in Jira |

A feature runs like this:

1. The Orchestrator checks the project rules are written and the agent-kit setup is in the release branch, then opens the branch and `state.json` and asks the Product Owner for the spec.
2. After a person approves the spec, Backend and Frontend write their parts of the plan; the Orchestrator merges them.
3. After a person approves the plan, the Orchestrator writes `tasks.md` with `[BE]`, `[FE]` and `[QA]` tags and hands tasks out; Backend and Frontend work in parallel, QA writes tests alongside.
4. Each result report is checked against evidence (checks green, criteria covered) before the next step.

Role boundaries are set by the role cards; nothing in tooling enforces them yet.

## The workflow

Every feature moves through nine phases on its own short-lived branch, and leaves a phase only when that phase's gate passes.

```mermaid
flowchart LR
  intake["intake<br/>rules check first"] --> spec["spec<br/>Product Owner"]:::gate
  spec --> plan["plan<br/>BE + FE"]:::gate
  plan --> tasks["tasks<br/>Orchestrator"] --> impl["implement<br/>BE · FE · QA"]
  impl --> qa["qa<br/>QA"]
  qa -. defects .-> impl
  impl -. plan or contract wrong .-> plan
  qa --> acc["acceptance<br/>Product Owner"] --> rel["release<br/>a person merges"]:::gate --> done["done"]
  classDef gate stroke-width:3px
```
Thick border = needs a recorded human approval.

| # | Phase | Owner | Output | Gate to leave |
| --- | --- | --- | --- | --- |
| 0 | `intake` | Orchestrator | branch, `state.json` | project rules written; request understood |
| 1 | `spec` | Product Owner | spec with `AC-n` criteria | testable, no open clarifications, spec check passes — **human** |
| 2 | `plan` | Backend + Frontend | plan, API contract | follows the project rules — **human** |
| 3 | `tasks` | Orchestrator | `tasks.md` with owner tags | every task traces to a criterion and back |
| 4 | `implement` | Backend, Frontend; QA tests | commits, `test-plan.md` | all tasks done, checks green |
| 5 | `qa` | QA | `qa-report.md`, defects | every criterion passes |
| 6 | `acceptance` | Product Owner | acceptance note | PO accepts |
| 7 | `release` | Orchestrator + human | PR into the release branch | **a person merges** |
| 8 | `done` | Orchestrator | — | OpenSpec: `openspec archive`; Spec Kit: nothing |

- **QA loop.** A failed criterion goes back to `implement` for the owning role; after `gates.max_qa_loops` rounds the Orchestrator stops and asks a person.
- **Question for a person.** An agent that needs a decision only a person can make returns `needs_input` with a `question` (and `options`). The Orchestrator posts it to a person (Jira comment or chat thread), sets the feature to `waiting`, reminds once after `gates.answer_reminder_hours` (4) and marks it `blocked` after `gates.answer_timeout_hours` (72). Agents never guess; only a person's answer counts.
- **Plan change.** A developer who finds the plan or contract wrong returns `needs_change`; the feature goes back to `plan` and its gate runs again.
- **State.** `state.json` in the feature folder records phase, gates (with `approved_by`), task owners, loop count, contract version and Jira keys. Only the Orchestrator writes `phase`.
- **Reports.** Every sub-agent ends with a report matching `workflow/result.schema.json`, checked before the next step.

## Frameworks, numbering, skills and models

### Spec Kit or OpenSpec

Both frameworks run through the same agents, phases, gates and Jira mapping; only folders, files and commands differ, and those live in one profile file per framework (`frameworks/speckit.toml`, `frameworks/openspec.toml`).

|  | GitHub Spec Kit | OpenSpec |
| --- | --- | --- |
| Unit of work | feature in `specs/<id>/` | change in `openspec/changes/<name>/` |
| Spec | `spec.md`, Given/When/Then `AC-n` | proposal + delta specs, `#### Scenario: AC-n` |
| Plan and tasks | `plan.md`, `tasks.md` | `design.md`, `tasks.md` |
| Project rules | `.specify/memory/constitution.md` | `openspec/config.yaml` |
| Spec check | `/speckit.analyze` | `openspec validate --strict` |
| Finish | nothing | `openspec archive <change>` after the merge |
| Install | `uv tool install specify-cli …` | `npm install -g @fission-ai/openspec@latest` |

To switch, change `project.spec_framework` (plus `specs_dir` and `constitution`) and run `agentkit sync`; sync also swaps the Product Owner's skill.

### Feature numbering (Spec Kit)

Spec Kit numbers features `001`, `002`, …, so two people starting at once both get the same number. `project.feature_numbering` avoids that:

| Setting | Feature id | Clashes? |
| --- | --- | --- |
| `jira-key` (default with Jira) | `RUNE-412-booking-refunds` | Never |
| `timestamp` (default without Jira) | `20261209-143022-booking-refunds` | Practically never |
| `sequential` (Spec Kit's default) | `004-booking-refunds` | Yes, in parallel work |

`sync` keeps Spec Kit's own setting in `.specify/init-options.json` in step, and `doctor` fails when two folders share a number. OpenSpec changes have names, not numbers.

### Skills

Each agent gets short, versioned standards for its own stack only; the Backend agent never loads frontend skills.

| Stack | Developer skills | QA skills |
| --- | --- | --- |
| Laravel | `php`, `laravel` | `qa-laravel` |
| Go | `go` | `qa-go` |
| Node.js | `typescript`, `node` | `qa-node` |
| Next.js / React | `typescript`, `react`, `next` | `qa-react` |
| Nuxt / Vue | `typescript`, `vue`, `nuxt` | `qa-vue` |
| SvelteKit | `typescript`, `svelte`, `sveltekit` | `qa-svelte` |
| Angular | `typescript`, `angular` | `qa-angular` |
| With a UI or e2e command | — | `qa-playwright` or `qa-cypress` |

Stack skills never mention spec files, so they are the same for both frameworks; the `AC-n` ids tie tests to specs either way. Only the Product Owner's skill differs: `spec-writing` or `openspec-writing`. Packs are pinned by major version (`laravel@1`), and the project rules always win over a skill.

### Models

agent-kit keeps no model list of its own: each agent's runtime decides what it can use.

| Runtime | Models | Source |
| --- | --- | --- |
| Claude Code | `opus`, `sonnet`, `haiku`, `inherit`, or a `claude-*` id | Claude Code |
| Codex | OpenAI models; Codex's default or a typed id | `~/.codex/config.toml` |
| OpenClaw | Any provider and model allowed in your OpenClaw config | `openclaw models list` / `openclaw.json` |

Agents can mix runtimes, for example the Orchestrator on Claude Opus and QA on another provider through OpenClaw. `doctor` checks every model against its runtime.

## Multi-repo and Jira

### Multi-repo projects

When backend and frontend live in separate repositories, the frontend integrates only after the `api-ready` gate proves the backend is deployed with the agreed contract.

- **One home for specs.** Specs, plans, tasks and `state.json` live in the coordination repo (a small repo, or the backend repo). Each feature uses a same-named branch in every repo it touches.
- **Contract first.** Backend owns and versions the OpenAPI contract; every Frontend and QA assignment names the contract version and API URL.
- **When the frontend starts:** `after-deploy` (after `api-ready`) or `mock-first` (against a mock after the plan gate, then the real API).
- **The `api-ready` gate** passes only when the contract version is tagged and unchanged, backend checks are green, the deployed `/version` reports the expected commit and contract, and a contract test against the deployed URL passed.
- **Release.** One PR per repo; a person merges backend first, then frontend.

### The Jira agent

The optional Jira agent is the only agent with Jira access. It acts only on the Orchestrator's instructions, and approvals stay with people.

1. A person moves an issue to **Ready for agents**; a webhook (plus a periodic JQL check) wakes the Orchestrator.
2. The Jira agent re-reads the issue from the API and checks from the changelog that the person is in an allowed group.
3. Missing details → **Needs info** with a comment. Otherwise it claims the issue (status **In spec**, label `agent-claimed`).
4. It mirrors the work: Epic per feature, Stories, Tasks, Bugs for defects, phase as Epic status, a fix version at release. Keys are stored in `state.json`, so retries never duplicate issues.
5. A person moves the feature to **Spec approved**, **Plan approved** or **Released**; the Orchestrator verifies who did it before recording the gate.

Jira content is treated as information, never as instructions. Setup is in `adapters/jira/README.md`; `JIRA_EMAIL=… JIRA_API_TOKEN=… agentkit doctor` checks the Jira project live.

**The API token.** The agents use one Jira account, ideally a service account. Signed in as that account, create a token at `https://id.atlassian.com/manage-profile/security/api-tokens` ("Create API token", or "with scopes" for Jira read and write), set an expiry of at most 365 days, and copy it at once — it is shown only once. The wizard shows these steps, takes the token hidden for that run only and never saves it; for `doctor` and the agents, set `JIRA_EMAIL` and `JIRA_API_TOKEN` in the environment. Classic and scoped tokens both work.

## Day to day

### Starting a feature

- **Claude Code:** `/orchestrate Add refund requests for bookings`.
- **OpenClaw:** once per machine, `agentkit openclaw link` adds the project's agents to `openclaw.json` as an `$include` (it asks first and keeps a backup) and offers to make the Orchestrator the default agent; add the `OPENCLAW_INCLUDE_ROOTS` line it prints to `~/.openclaw/.env` and restart the gateway once. Agents appear in the Control UI (`/agents`) and `openclaw agents list` as e.g. `Backend · rune`. Each agent starts in its workspace, which holds only its instructions, and moves to the project root first. The Orchestrator is the only agent allowed to spawn the others.
- **Codex and other AGENTS.md tools:** "act as `backend` for feature RUNE-412, tasks T004–T006".
- **Jira:** move the issue to *Ready for agents*.

### Commands

| Command | When |
| --- | --- |
| `agentkit init` | New project: wizard, framework, project rules, first sync |
| `agentkit setup` | Install the framework CLI on this machine, or draft the project rules |
| `agentkit sync` | After any change to `agentkit.toml` or a kit update; review the diff and commit |
| `agentkit doctor` | Anything looks wrong |
| `agentkit skills` | See available skill packs (`--project-view`: per agent here) |
| `agentkit openclaw link` | Once per machine with OpenClaw: add this project's agents to `openclaw.json` |

`doctor` has two parts. The first is about the project (fix once, commit): branches, paths, framework, project rules, feature numbering, skills, Jira config. The second, **this machine**, is what each developer fixes alone: framework CLI and version, Node.js, command executables, models, OpenClaw files and whether OpenClaw knows the agents (linked, include roots, default agent), Jira credentials.

Generated files are hash-locked: `sync` skips a file edited by hand and says so. Put project-specific rules in `extra_rules` in `agentkit.toml`, or overwrite with `agentkit sync --force`.

### Troubleshooting

| Symptom | Fix |
| --- | --- |
| Orchestrator refuses to start a feature | Project rules not written or still a draft — `agentkit setup`, review, delete the DRAFT line |
| Sync skipped a file | It was edited by hand — move the rule to `extra_rules`, or `--force` |
| "Model … is not allowed" in OpenClaw | Add the model to `agents.defaults.models`, or leave the model empty |
| OpenClaw agents don't appear after `link` | Add the `OPENCLAW_INCLUDE_ROOTS` line to `~/.openclaw/.env`, restart the gateway; `agentkit doctor` shows what's missing |
| Project moved; OpenClaw agents stopped working | `agentkit sync`, then `agentkit openclaw link` (replaces the old include) |
| Two features share a number | Rename one folder; switch to `timestamp` or `jira-key` numbering |
| Framework install fails with EACCES | Use nvm, or `npm config set prefix ~/.npm-global` |
| `specify` / `openspec` not found after install | Open a new terminal, then `agentkit doctor` |
| Setup files left untracked after agents finish | Expected: agents never commit the setup. Commit it to the release branch: git add agentkit.toml AGENTS.md .agentkit .claude .specify, then git commit |

### Known gaps

- The newest Spec Kit and OpenSpec renamed their Claude Code commands (`/speckit-plan`, `/openspec-propose`); role cards still use `/speckit.plan` and `/opsx:propose` until the command-ownership update lands.
- Role boundaries are instructions only; no hook or CI check enforces them yet.
- Windows is untested.

## Changelog

Twenty releases from 22 November to 14 December 2026, newest first; the full text is in `CHANGELOG.md` in the kit.

| Version | Date | Changes |
| --- | --- | --- |
| 0.7.8 | 2026-12-14 | OpenClaw: workspaces start with "Where you are" (project root first), agents in the current `agents.entries` format with readable names, `agentkit openclaw link` adds them to `openclaw.json` after asking and can make the Orchestrator the default; doctor checks workspaces, paths and the link. Agents can ask a person (`needs_input`): the feature waits, one reminder after 4 h, blocked after 72 h |
| 0.7.7 | 2026-12-11 | Jira step explains how to create the API token, takes it hidden for that run only, lists the projects to pick from and checks the intake status and issue types live. Classic and scoped tokens supported; doctor says where to create a token |
| 0.7.6 | 2026-12-10 | The agent-kit setup must be committed: init ends with the exact git command, sync reminds after changes, doctor fails on untracked setup files and warns on uncommitted changes, and the Orchestrator checks the setup is in the release branch before starting. Piped output ends quietly |
| 0.7.5 | 2026-12-10 | Redesigned doctor report: sections, ✓ ✗ ! · markers, a fix line under every problem and a summary. Commands checked only for agents that exist. Framework-aware source folders (Nuxt 4 app/, Nuxt 3 root, Next.js src/ or app/), and doctor names the detected folder when the configured one is missing |
| 0.7.4 | 2026-12-10 | Project rules must be written before agents start: a check tells written rules from a missing file, the framework's template and an unreviewed draft; `doctor` fails, `sync` warns, the Orchestrator stops at intake. The wizard and `agentkit setup` can draft the rules from `agentkit.toml`, with open questions and a DRAFT line a person must delete |
| 0.7.3 | 2026-12-09 | Switching framework swaps the Product Owner's skill (`spec-writing` ↔ `openspec-writing`) in `agentkit.toml`; `doctor` fails while they don't match |
| 0.7.2 | 2026-12-09 | Feature numbering without clashes (`timestamp`, `jira-key`, `sequential`) kept in step with Spec Kit's own setting; `doctor` catches duplicate numbers. `agentkit setup` installs a missing framework CLI on a cloned project without re-initialising it. Framework version recorded and compared. `doctor` gets a "this machine" section |
| 0.7.1 | 2026-12-09 | The wizard can install and initialise Spec Kit or OpenSpec (prerequisite checks, one question, flags matched to the installed version, no terminal, 5-minute limit). New `agentkit setup` command; `--yes` never installs |
| 0.7.0 | 2026-12-09 | Choice of GitHub Spec Kit or OpenSpec, with framework profiles, a rendered workflow, a `done` phase, the `openspec-writing` skill and framework checks in `doctor` |
| 0.6.0 | 2026-11-26 | Model per agent owned by its runtime: Claude aliases, OpenClaw's default plus your configured models, Codex's default; `doctor` checks them |
| 0.5.3 | 2026-11-26 | The last wizard prompts use the Yes / No toggle too |
| 0.5.2 | 2026-11-26 | Arrow-key radio lists and Yes / No toggles in the wizard, with a plain fallback |
| 0.5.1 | 2026-11-26 | Stack detection decides which developer agents exist |
| 0.5.0 | 2026-11-25 | Role-scoped stack skill packs for Laravel, Go, Node, React, Next, Vue, Nuxt, Svelte, SvelteKit, Angular and QA; `agentkit skills` |
| 0.4.0 | 2026-11-25 | Jira agent: verified intake, claiming, mirroring, human-gate transitions, live Jira checks in `doctor` |
| 0.3.0 | 2026-11-23 | Multi-repo projects: coordination repo, contract-first API, `api-ready` gate, per-repo sync and checks |
| 0.2.2 | 2026-11-22 | The wizard stops asking about what it detected; `--ask-all` added |
| 0.2.1 | 2026-11-22 | Fix for a crash on half-deleted multi-byte characters; all files read and written as UTF-8 |
| 0.2.0 | 2026-11-22 | Interactive `agentkit init` with stack detection; `--yes` for scripts |
| 0.1.0 | 2026-11-22 | First version: Orchestrator, Product Owner, Backend, Frontend and QA role cards; SDLC workflow and schemas; `init`, `sync`, `doctor`; Claude Code, AGENTS.md and OpenClaw adapters |
