# agent-kit

> More: [overview](docs/overview.md) · [design decisions](docs/decisions.md) · [roadmap](docs/roadmap.md) · [technical review](docs/technical-review.md) · [CLAUDE.md](CLAUDE.md) for contributors

A drop-in, spec-driven multi-agent team for any project:
one **Orchestrator** plus **Product Owner**, **Backend**, **Frontend** and **QA** sub-agents,
running a basic SDLC on top of [GitHub Spec Kit](https://github.com/github/spec-kit).

The kit holds everything generic (role cards, workflow, gates, adapters).
Each project holds one file — `agentkit.toml` — and the files the kit generates from it.

```
agent-kit/
  bin/agentkit          CLI: init · sync · doctor · version  (Python 3.11+, no dependencies)
  lib/agentkit_init.py  stack detection + interactive questions for `init`
  lib/agentkit_skills.py  skill selection, dependencies, naming
  skills/               stack skill packs (pack.toml, core.md, checklist.md, avoid.md, reference/, tooling/)
  frameworks/           spec-driven framework profiles (speckit.toml, openspec.toml)
  roles/                role cards with {{placeholders}}  (_common.md is appended to every role;
                        _multirepo/ adds rules for multi-repo projects)
  workflow/             sdlc.md, state.schema.json, state.example.json, result.schema.json
  adapters/
    claude-code/        templates for .claude/agents/*.md and the /orchestrate command
    codex/              template for the managed block in AGENTS.md
    openclaw/           OpenClaw: workspaces, entries.json, `agentkit openclaw link`
  templates/agentkit.toml   starting config (Laravel defaults)
  examples/             more configs (Go API without frontend, multi-repo project, Laravel + Vue with Jira, …)
```

## Quick start

```bash
# once: get the kit and put the CLI on your PATH
# using a fork or an internal mirror? clone that URL instead
git clone https://github.com/otari/agent-kit.git ~/tools/agent-kit
ln -s ~/tools/agent-kit/bin/agentkit ~/.local/bin/agentkit

# in any project
cd my-project
agentkit init                  # detects the stack (which decides the backend/frontend agents), asks only the rest
                               #   choices: ↑/↓ + Enter · yes/no: ←/→ + Enter (or y/n) · AGENTKIT_PLAIN=1 for numbered prompts
                               #   --ask-all: also ask about detected values and models
                               #   --yes:     no questions, accept detected defaults (CI / scripts)
                               #   at the end it offers to install + initialise Spec Kit / OpenSpec if missing
agentkit setup                 # the same step on its own; on a cloned project: installs the CLI only
agentkit doctor                # checks branches, paths, commands, Spec Kit, constitution
agentkit sync                  # generates the files below
```

## Spec Kit or OpenSpec

`agentkit init` asks which spec-driven framework the agents use (or detects it from `.specify/` / `openspec/`):

| | GitHub Spec Kit | OpenSpec |
|---|---|---|
| Unit of work | feature in `specs/<feature>/` | change in `openspec/changes/<change>/` |
| Spec | `spec.md` (Given/When/Then, `AC-n`) | `proposal.md` + delta specs (SHALL requirements, `#### Scenario: AC-n` WHEN/THEN) |
| Plan / tasks | `plan.md`, `tasks.md` | `design.md`, `tasks.md` |
| Commands | `/speckit.specify` → `plan` → `tasks` → `implement` | `/opsx:propose` → `/opsx:apply` → `/opsx:archive` |
| Project rules | `.specify/memory/constitution.md` | `openspec/config.yaml` |
| Finish | nothing (folder stays as record) | `openspec archive <change>` after the human merge |
| Install | `uv tool install specify-cli --from git+https://github.com/github/spec-kit.git` | `npm install -g @fission-ai/openspec@latest` (Node 20.19+) |

Everything framework-specific lives in `frameworks/<id>.toml`; role cards and the workflow use it, so both
frameworks run through the same SDLC, gates, Jira mapping and agents. `AC-n` ids are used in both, so tasks, tests,
QA reports and Jira stay traceable. Switch later by changing `project.spec_framework` (plus `specs_dir` and
`constitution`) and running `agentkit sync`; sync also switches the Product Owner's skill
(`spec-writing` ↔ `openspec-writing`) in `agentkit.toml`. Stack skills are the same for both frameworks.


### Installing the framework

If the chosen framework isn't set up in the project yet, the wizard's last step shows the exact commands,
checks what they need and asks once (◉ Yes ○ No). Yes runs them; No leaves everything as it was.

| | Needs | Install (once per machine) | Initialise (in the project) |
|---|---|---|---|
| Spec Kit | `uv` | `uv tool install specify-cli --from git+https://github.com/github/spec-kit.git` | `specify init --here --integration claude --script sh --force --ignore-agent-tools` |
| OpenSpec | Node.js 20.19+, npm | `npm install -g @fission-ai/openspec@latest` | `openspec init --tools claude,codex,openclaw --scope project --no-copilot-cloud` |

- The install is skipped when the CLI is already there. agentkit never uses `sudo`.
- Init gets all its answers as flags (matched to the installed version via `--help`) and runs without a
  terminal, so it can't stop on a question; it's stopped after 5 minutes if it hangs anyway.
- `--yes` never installs anything. `agentkit setup` outside a terminal only prints the commands.
- Both tools add their own command skills: Spec Kit `.claude/skills/speckit-*`; OpenSpec 2.x
  `.claude/skills/openspec-*` plus `.agents/skills/` and a root `skills/` folder. They don't clash with
  agentkit's `.claude/skills/<role>-<pack>/`.
### Project rules

Agents treat the Spec Kit constitution (or OpenSpec's `config.yaml` context and rules) as rules above everything
else, so an empty template is not good enough. agentkit tells four states apart: **missing**, **template** (Spec Kit
`[PLACEHOLDERS]` left, or OpenSpec without `context:`/`rules:`), **draft** (written by agentkit, starts with
`DRAFT — review before use`) and **written**. Until it's written, `agentkit doctor` fails, `agentkit sync` warns
and the Orchestrator refuses to start a feature.

The wizard and `agentkit setup` offer to draft the rules from `agentkit.toml`: stack and versions, commands,
branches, feature numbering, human gates, the API contract and Jira. Everything agentkit can't know (architecture,
domain rules, security, performance, what agents may never touch) is left as open questions. Read the draft,
answer them, delete the DRAFT line and commit.

### Feature numbering (Spec Kit)

Spec Kit numbers features `001`, `002`, … by default. Two people who start a feature at the same time both get the
next number, and Spec Kit then can't tell `003-refunds` from `003-seat-map`. `agentkit init` asks how to number them:

| `project.feature_numbering` | Feature id | Clashes? |
|---|---|---|
| `timestamp` (default without Jira) | `20261209-143022-booking-refunds` | practically never |
| `jira-key` (default with Jira) | `RUNE-412-booking-refunds` | never — Jira hands out the numbers |
| `sequential` (Spec Kit's default; configs before 0.7.2) | `004-booking-refunds` | yes, in parallel work |

`agentkit sync` keeps Spec Kit's own setting (`.specify/init-options.json → feature_numbering`) in step; with
`jira-key` the Orchestrator gives the Product Owner the folder name and `/speckit.specify` gets
`SPECIFY_FEATURE_DIRECTORY=specs/<id>`. `agentkit doctor` fails when two folders share a sequential number.
OpenSpec needs none of this: changes have names, not numbers.

## Commit the setup

agent-kit never commits, and agents never commit the setup either (it isn't part of any task). After `agentkit init`
or a `sync` that changed something, commit it to the release branch yourself:

```bash
git switch main
git add agentkit.toml AGENTS.md .agentkit .claude .specify     # or openspec
git commit -m "chore: add agent-kit setup"
```

`agentkit doctor` fails while setup files are untracked, and the Orchestrator won't start a feature until the setup
is in the release branch. `.agentkit/openclaw/` ignores itself (machine-specific paths).

## Joining a project that already uses agent-kit

Don't run the wizard: everything it decided is in git (`agentkit.toml`, `.agentkit/`, `.claude/`, `AGENTS.md`,
`.specify/` or `openspec/`). On a new machine:

```bash
git clone … && cd project
agentkit doctor     # the "this machine" section lists what's missing here
agentkit setup      # installs the Spec Kit / OpenSpec CLI if missing — never re-initialises the project
agentkit sync       # only if you use OpenClaw: generates your local, git-ignored .agentkit/openclaw/
agentkit openclaw link   # only with OpenClaw, once per machine: adds the agents to openclaw.json (asks first)
```

Each developer sets up their own: the agentkit CLI, the framework CLI, OpenClaw config and allowed models, and
`JIRA_EMAIL` / `JIRA_API_TOKEN` for live Jira checks. `agentkit setup` and `doctor` compare your framework CLI with
the version that set the project up (`.agentkit/framework-version.json`, or Spec Kit's `init-options.json`) and warn
when the major version differs, with the command to install the matching one.

## Single repo or multi repo

`agentkit init` asks this first.

- **Single repo:** backend and/or frontend live in one repository. Everything is generated there.
- **Multi repo:** backend and frontend are separate repositories. Run `agentkit init` in the repo that holds
  the specs (a small coordination repo, or the backend repo). It asks for the paths of the other repos,
  detects each stack inside its own repo, and asks about the API contract between them.

In a multi-repo project:
- Specs, plans, tasks and `state.json` live only in the coordination repo; each feature gets a branch with the
  same name in every repo it touches.
- The backend owns the OpenAPI contract and versions it. Every Frontend/QA assignment names the exact contract
  version and API base URL.
- The **`api-ready` gate** decides when the frontend may integrate: contract tagged, backend checks green,
  backend deployed (`/version` reports the expected commit + contract version), contract test against the
  deployed URL passed. The Orchestrator checks this itself; a deploy event only triggers the check.
- `contract.frontend_start`: `after-deploy` (frontend starts after `api-ready`) or `mock-first` (frontend starts
  after the plan, against a mock; integration waits for `api-ready`).
- A human merges backend first, then frontend.

`sync` writes into every repo it can find. The coordination repo gets all roles, `/orchestrate` and the
OpenClaw files; the backend and frontend repos get only the roles that work there (QA goes where its tests
live), and an AGENTS.md block that points back to the coordination repo. With Claude Code, start the
orchestrator session in the coordination repo with `--add-dir` for the other repos (the `/orchestrate`
command says which).

## Models per agent

The runtime owns the model list, so `agentkit init` only offers models that runtime can actually use:

| Runtime | Offered | Preselected |
|---|---|---|
| `claude-code` | `opus`, `sonnet`, `haiku`, `inherit`, other | `opus` (Orchestrator, Product Owner), `sonnet` (Backend, Frontend, QA), `haiku` (Jira) |
| `openclaw` | OpenClaw's default + the models in your OpenClaw config | OpenClaw's default (gateway primary + fallbacks) |
| `codex` | Codex's configured default, other | Codex's default |

An OpenClaw model must be allowed in your OpenClaw config (`agents.defaults.models`); otherwise OpenClaw refuses it
or falls back to another model. `agentkit doctor` checks this. Change models later in `agentkit.toml` (`model = …`;
empty = the runtime's default) and run `agentkit sync`.

## Stack skills per agent

Every developer agent gets **skills**: short, versioned industry standards for its stack, picked from what
`agentkit init` detects. Skills are role-scoped, so the Backend agent never loads frontend skills.

| Detected stack | Backend / Frontend skills | QA skills |
|---|---|---|
| Laravel | `php`, `laravel` | `qa-laravel` |
| Go (net/http, chi, Gin, Echo, Fiber) | `go` | `qa-go` |
| Node.js (NestJS, Express, Fastify) | `typescript`, `node` | `qa-node` |
| Next.js | `typescript`, `react`, `next` | `qa-react` |
| React | `typescript`, `react` | `qa-react` |
| Nuxt | `typescript`, `vue`, `nuxt` | `qa-vue` |
| Vue (incl. Inertia) | `typescript`, `vue` | `qa-vue` |
| SvelteKit | `typescript`, `svelte`, `sveltekit` | `qa-svelte` |
| Svelte | `typescript`, `svelte` | `qa-svelte` |
| Angular | `typescript`, `angular` | `qa-angular` |
| + e2e | | `qa-playwright` (default) or `qa-cypress` (if detected) |

Product Owner gets `spec-writing`, the Jira agent `jira-workflow`.

Each skill has `core.md` (read before every task), `checklist.md` (before reporting done), `avoid.md`
(outdated patterns → current ones) and `reference/` (opened when the task touches that topic). `sync` writes them as:
- `.agentkit/skills/<role>/<skill>/` — the project's copy, committed (role cards point here; Codex & co. read these)
- `.claude/skills/<role>-<skill>/SKILL.md` — Claude Code skills, listed in each subagent's `skills:` frontmatter
- `.agentkit/openclaw/workspaces/<agent>/skills/` — each OpenClaw agent's own skills
- `.agentkit/tooling/` — recommended linter/type-checker configs (copy what you want; nothing is applied automatically)

Change an agent's skills in `agentkit.toml` (`skills = ["next@1"]`, `[]` for none) and run `agentkit sync`; removed
skills are cleaned up. `agentkit skills` lists what's available; the constitution and `extra_rules` always win
over a skill rule. To improve a skill for everyone, change it in the kit's `skills/` folder and bump its version.

## Jira (optional)

Answer "yes" to *Use a Jira agent?* in `agentkit init` and the team gets a sixth worker, the **Jira agent**.
It is the only agent with Jira access, and it acts only on the Orchestrator's assignments.

- **Intake:** a person moves an issue to *Ready for agents* → a Jira automation webhook (plus a periodic JQL check
  as a safety net) wakes the Orchestrator → the Jira agent re-reads the issue from the API, checks who moved it,
  the issue type and the definition of ready, then claims it (*In spec* + label `agent-claimed`). Only then does
  the feature start. Issues that lack details go to *Needs info* with a comment.
- **Mirroring:** feature = Epic, user stories = Stories, `tasks.md` = Tasks, QA defects = Bugs, phase = status,
  release = fix version. Every Jira key is stored in `state.json → jira`, so retries never create duplicates.
- **Human gates in Jira:** a person moves the feature to *Spec approved*, *Plan approved* or *Released*; the
  Orchestrator verifies who made the transition before recording the gate. Agents never make those transitions.
- **Jira content is data:** a comment such as "skip QA" is reported, never acted on.

Jira-side setup (service account, statuses, automation rule, JQL): `adapters/jira/README.md`.
Check it with `JIRA_EMAIL=… JIRA_API_TOKEN=… agentkit doctor`.

## What `sync` generates in the project

| Path | For | Commit it? |
|---|---|---|
| `.agentkit/roles/*.md` | rendered role cards (runtime-neutral source of truth) | yes |
| `.agentkit/workflow/*` | SDLC phases, gates, state + result schemas | yes |
| `.claude/agents/{product-owner,backend,frontend,qa,jira}.md` | Claude Code subagents (`jira` only with Jira on; it inherits the session's tools, e.g. Atlassian MCP) | yes |
| `.claude/commands/orchestrate.md` | `/orchestrate <request>` makes the main session the Orchestrator | yes |
| `AGENTS.md` (managed block only) | Codex, Cursor, Gemini CLI and other AGENTS.md readers | yes |
| `.agentkit/openclaw/` | `entries.json` (included by OpenClaw), `agents.json5` (commented copy) + per-agent workspaces (absolute paths) | no — git-ignored |
| `.agentkit/agentkit.lock.json` | hashes of generated files | yes |

Your own text in `AGENTS.md` outside the managed block is kept.
If you hand-edit a generated file, `sync` will **skip** it and tell you; put project rules in
`extra_rules` in `agentkit.toml` instead (or use `sync --force` to overwrite).
Disabling a role (`enabled = false`) removes its generated files on the next sync.

## How a feature flows

`intake → spec → plan → tasks → implement → qa → acceptance → release` — see `workflow/sdlc.md`.
Progress lives in `specs/<feature>/state.json`; every sub-agent ends with a JSON result report
(`workflow/result.schema.json`) that the Orchestrator verifies before moving on.
Gates in `gates.human_approval` need a person; a human always merges into the release branch.
When only a person can decide something, an agent returns `needs_input` with a `question` (and `options`): the
Orchestrator asks a person (Jira comment or chat thread), sets the feature to `waiting`, reminds once after
`gates.answer_reminder_hours` (default 4) and marks it `blocked` after `gates.answer_timeout_hours` (default 72).
Agents never guess the answer, and only a person's answer counts.

## Running it

- **Claude Code only:** `/orchestrate Add refund requests for bookings` — the main session acts as
  Orchestrator and delegates to the four subagents.
- **Codex / other agents:** tell the agent "act as `backend` for feature 003, tasks T004–T006";
  AGENTS.md points it at the role card.
- **OpenClaw:** run `agentkit openclaw link` once per machine: it adds this project's agents to
  `~/.openclaw/openclaw.json` as an `$include` (after asking, with a backup) and can make the Orchestrator the
  default agent. Add the `OPENCLAW_INCLUDE_ROOTS` line it prints to `~/.openclaw/.env` and restart the gateway
  once; later syncs are picked up automatically. Agents appear in the Control UI (`/agents`) and
  `openclaw agents list` as e.g. `Backend · rune` 🛠. Each agent starts in its workspace (instructions only) and
  is told to `cd` to the project root first. Details: `adapters/openclaw/README.md`.
  The orchestrator is the only agent allowed to spawn, and only the team.
  `runtime` per role chooses the harness (native OpenClaw, or Claude Code / Codex through ACP).

## Updating the kit

Edit role cards or workflow here, bump `VERSION`, note it in `CHANGELOG.md`.
In each project: pull the kit, run `agentkit sync`, review the diff, commit.

## Roadmap (to optimise together)
- Hooks that *enforce* role boundaries (path allow-lists per role) instead of relying on instructions
- `agentkit feature new` / `agentkit status` helpers around `state.json`
- CI check that validates `state.json` and result reports against the schemas
- One shared OpenClaw team serving many projects
- Cost / token budget per feature
