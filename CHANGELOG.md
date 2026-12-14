# Changelog

## 0.7.8 — 2026-12-14
- **OpenClaw agents work in the project, not in their workspace.** Every workspace `AGENTS.md` now starts with
  "Where you are — read first": the workspace holds only instructions, the code is in the project root, `cd` there
  before any file or shell work, and report `blocked` ("project root not reachable") if it can't be reached.
  Multi-repo workspaces name the agent's own repo and the coordination repo
- **Current OpenClaw format.** Agents are generated as `agents.entries` (keyed by id) instead of the legacy
  `agents.list`, which OpenClaw 2026.11.5 no longer loads; each gets a readable `identity`
  (`Backend · <project>` 🛠). New `.agentkit/openclaw/entries.json` (strict JSON) is what OpenClaw includes;
  `agents.json5` stays as the commented copy
- **New `agentkit openclaw link [--config PATH]`**, once per machine: shows the change, asks, writes
  `openclaw.json.bak`, adds `agents.entries.$include` → this project's `entries.json` (agents already there and all
  other settings stay), runs `openclaw config validate --json` when installed and restores the backup on failure,
  then offers to make the Orchestrator the default agent (`agents.defaults.systemAgent.agentId`). `--yes` doesn't
  skip the questions. A file it can't rewrite exactly (comments) gets the lines printed instead. It prints the
  `OPENCLAW_INCLUDE_ROOTS` line to add to `~/.openclaw/.env`, then restart the gateway once
- `agentkit sync` ends with `OpenClaw: linked ✓` or what to do. `agentkit doctor` ("This machine"): workspaces exist,
  paths match the project's folder (✗ after a move), OpenClaw knows the agents (linked / merged by hand / not linked /
  stale / include file missing / no OpenClaw), `OPENCLAW_INCLUDE_ROOTS`, Orchestrator as default
- **Agents can ask a person.** New result status `needs_input` with a required `question` (and `options`). The
  Orchestrator posts it (Jira comment or chat thread), sets the feature to `waiting` in `state.json`, reminds once
  after `gates.answer_reminder_hours` (default 4) and marks it `blocked` after `gates.answer_timeout_hours`
  (default 72). Only a person's answer counts. New `[gates]` keys in `init` and the template; older configs get the
  defaults. Example: `workflow/examples/result.needs_input.json`
- New `tests/smoke-openclaw.sh`; schemas checked in `tests/smoke.sh` with a small stdlib checker
  (`lib/agentkit_schema.py`)
- **Upgrading:** if you merged 0.7.7's `agents.list` into `openclaw.json` by hand, remove those agents (or run
  `openclaw doctor --fix`), then `agentkit sync` and `agentkit openclaw link`

## 0.7.7 — 2026-12-11
- **Jira setup explains the API token and checks the project live.** In the wizard's Jira step, without
  `JIRA_EMAIL` / `JIRA_API_TOKEN` set, it shows how to create a token for the agents' account (where, which
  option, expiry, permissions, Server/Data Center alternative) and offers to connect now. The token is typed hidden,
  used for that run only and never written anywhere; afterwards it prints the two `export` lines for `doctor`
- **Pick the project instead of typing it:** the projects the account can see are offered as a radio list; the
  intake status and issue types are checked right away (✓ / ! with what to add). Typing the key still works when
  you skip, have no token yet, or the token is rejected
- Jira calls work with classic and scoped tokens (fallback to `api.atlassian.com/ex/jira/<cloudId>`, basic then
  bearer) and report network errors instead of crashing
- `agentkit doctor` without credentials says where to create the token; `adapters/jira/README.md` has the steps

## 0.7.6 — 2026-12-10
- **The agent-kit setup must be committed.** Agents never commit `agentkit.toml`, `AGENTS.md`, `.agentkit/`,
  `.claude/` or the framework folder — they aren't part of any task — so the setup could stay untracked on one
  machine. Now:
  - `agentkit init` ends with numbered next steps, including the exact `git add … && git commit` for the release branch
  - `agentkit sync` reminds you to review and commit when it changed something
  - `agentkit doctor`: ✗ when setup files are untracked, ! when they have uncommitted changes, ✓ when committed
    (per repo in multi-repo projects; `.agentkit/openclaw/` stays git-ignored)
  - the Orchestrator's step 0 checks the setup is in the release branch (`git ls-tree`) and stops otherwise
- `agentkit … | head` / `| grep -q` end quietly instead of a BrokenPipeError

## 0.7.5 — 2026-12-10
- **`agentkit doctor` report redesigned.** A header with project, layout and framework; sections (Project /
  Coordination and each repo, Skills, Jira, This machine last) with ✓ ✗ ! · markers and colours (plain with
  `NO_COLOR` or no terminal); every ✗ and ! has a "→ what to do" line; a summary at the end ("✗ 2 problems · ! 3
  warnings — fix the ✗ lines first", or "✓ all good")
- Commands are checked only for agents that exist: a frontend-only project no longer warns about backend `test`,
  `lint` and `static_analysis`; a missing e2e command is optional (·); missing tools say what to run
  (`composer install`, `npm install`)
- **Framework-aware source folders.** Nuxt 4 → `app/`, Nuxt 3 → the project root (or `srcDir` from
  `nuxt.config`), Next.js → `src/` or `app/`; nothing found → `.` instead of a non-existent `src`. When a role's
  folder is missing, `doctor` names the detected one: `set roles.frontend.path = "app"`
- New: `tests/smoke-doctor.sh`

## 0.7.4 — 2026-12-10
- **Project rules must be written before agents start.** A new check tells a written Spec Kit constitution / OpenSpec
  `config.yaml` apart from the framework's untouched template (Spec Kit `[PLACEHOLDERS]`; OpenSpec without
  `context:`/`rules:`) and from an unreviewed agentkit draft. `agentkit doctor` fails, `agentkit sync` warns, and the
  Orchestrator's role card now starts with a step 0: don't start a feature until the rules are written and reviewed
- **Draft from what was detected.** The wizard (and `agentkit setup`) offers: draft the rules from `agentkit.toml`
  (stack and versions, commands, release branch, branch pattern, feature numbering, human gates, QA loop limit,
  API contract, Jira) · write them yourself · skip. The draft holds only those facts plus open questions
  (architecture, domain, security and data, performance, out-of-bounds changes) — no invented principles, and none
  of Spec Kit's template examples. It starts with a `DRAFT — review before use` line and counts as not ready until a
  person deletes it. For OpenSpec, `context:` and `rules:` are added after `schema:`, keeping OpenSpec's comments
- New: `tests/smoke-rules.sh`

## 0.7.3 — 2026-12-09
- **Switching framework keeps the Product Owner's skill in step.** When `project.spec_framework` changes,
  `agentkit sync` swaps `spec-writing` ↔ `openspec-writing` in `roles.product_owner.skills` (that token only, in
  `agentkit.toml` too) and says so. Before, the old skill stayed and the PO wrote specs in the other framework's format
- `agentkit doctor` fails while the Product Owner's spec skill belongs to the other framework

## 0.7.2 — 2026-12-09
- **Feature numbering without clashes (Spec Kit).** New `project.feature_numbering`: `timestamp`
  (`20261209-143022-name`, default without Jira), `jira-key` (`RUNE-412-name`, default with Jira) or `sequential`
  (Spec Kit's default; kept for configs from before 0.7.2). The wizard asks; role cards, the workflow and the Jira
  branch example follow it; `sync` keeps `.specify/init-options.json → feature_numbering` in step (that key only).
  With `jira-key` the Product Owner runs `/speckit.specify` with `SPECIFY_FEATURE_DIRECTORY=specs/<id>`, and the
  wizard no longer adds `{jira_key}` to the branch pattern (it would appear twice)
- `agentkit doctor` fails when two Spec Kit folders share a sequential number, warns about `sequential`, about
  Spec Kit's setting differing from `agentkit.toml`, and about `{jira_key}` twice in branch names
- **Joining a project:** `agentkit setup` (and the wizard) now install a missing Spec Kit / OpenSpec CLI when the
  project folder already came from git — install only, never `init`, so committed files are never overwritten
- **Version check:** the version that set the project up is recorded in `.agentkit/framework-version.json`
  (Spec Kit's `init-options.json` is used too); `setup` and `doctor` warn when your CLI's major version differs and
  print the command to install the matching one
- **`agentkit doctor` has a "this machine" section** for what each developer fixes on their own (framework CLI and
  version, Node.js, command executables, models, OpenClaw files, Jira credentials); the rest is about the project
- New: `tests/smoke-numbering.sh`; `tests/smoke-setup.sh` covers joining a project

## 0.7.1 — 2026-12-09
- **The wizard can install and initialise Spec Kit or OpenSpec.** When the chosen framework isn't set up, the
  last step shows the commands, checks prerequisites (`uv`; Node.js 20.19+ and npm) and asks once. Yes installs
  the CLI if it's missing (`uv tool install specify-cli …` / `npm install -g @fission-ai/openspec@latest`) and runs
  its init with every answer passed as flags, without a terminal and with a 5-minute limit, so it can't hang
- Init flags follow the installed version (`--help`): Spec Kit `--force --ignore-agent-tools` (and `--ai` for old
  releases); OpenSpec 2.x `--scope project --no-copilot-cloud`; `--tools` always given and includes `openclaw`
  when that target is on
- New command `agentkit setup` runs the same step later; outside a terminal it only prints the commands.
  `--yes` never installs. `agentkit doctor` points to `agentkit setup` when the framework is missing
- New: `tests/smoke-setup.sh` (fake CLIs, nothing downloaded)

## 0.7.0 — 2026-12-09
- **Choose the spec-driven framework: GitHub Spec Kit or OpenSpec.** `agentkit init` asks right after the
  repository layout (radio list), or detects it: `.specify/` → Spec Kit, `openspec/` → OpenSpec. Stored as
  `project.spec_framework = "speckit" | "openspec"`; configs from before 0.7 keep working as Spec Kit
- Framework profiles in `frameworks/speckit.toml` and `frameworks/openspec.toml` hold everything that differs:
  folders (`specs/<feature>/` vs `openspec/changes/<change>/`), artifacts (spec/plan/tasks vs
  proposal + delta specs/design/tasks), commands per phase (`/speckit.*` vs `/opsx:*`), acceptance-criteria
  format (Given/When/Then `AC-n` vs SHALL requirements with `#### Scenario: AC-n` WHEN/THEN), project rules
  (constitution vs `openspec/config.yaml`), spec checks (`/speckit.analyze` vs `openspec validate --strict`)
  and the finish step (none vs `openspec archive <change>` after the human merge)
- Role cards, the workflow (`.agentkit/workflow/sdlc.md`, now rendered per project) and the AGENTS.md block use
  the chosen framework's terms; the SDLC gains a `done` phase for the finish step
- New Product Owner skill `openspec-writing` (proposal, delta specs, scenarios with `AC-n` ids, validation,
  archive); the PO gets it automatically for OpenSpec projects, `spec-writing` for Spec Kit
- `agentkit doctor` checks the chosen framework: initialised folder, CLI installed, project rules file, Node.js
  20.19+ for OpenSpec, and warns when the other framework's folder also exists
- New: `tests/smoke-openspec.sh`

## 0.6.0 — 2026-11-26
- **Model per agent, owned by its runtime.** Right after an agent's runtime, `agentkit init` asks for its model as
  a radio list with the role's recommendation preselected (Enter accepts):
  - **Claude Code:** `opus` / `sonnet` / `haiku` / `inherit` / other — preselected `opus` for Orchestrator and
    Product Owner, `sonnet` for Backend, Frontend and QA, `haiku` for the Jira agent
  - **OpenClaw:** "OpenClaw's default" (your gateway's primary + fallbacks) preselected, plus the models found in
    **your** OpenClaw setup (`openclaw models list`, or the allowlist in `~/.openclaw/openclaw.json`) — never a
    hard-coded list. Without OpenClaw on the machine, only its default and "other" are offered
  - **Codex:** Codex's configured default (read from `~/.codex/config.toml`) or other
- A model is written only where its runtime reads it: Claude Code agent files get `model:` only for `claude-code`
  agents; OpenClaw entries get `model:` only for `openclaw` agents (others get an explanatory comment)
- `agentkit doctor` checks every agent's model against its runtime: Claude Code aliases/ids, and OpenClaw models
  against your OpenClaw allowlist (so you see the problem before OpenClaw refuses the model or silently falls back)
- The model question is part of the normal flow now (it was `--ask-all` only); `--yes` uses the recommendations

## 0.5.3 — 2026-11-26
- Fix: the last prompts of `agentkit init` — "Write agentkit.toml?", "Run `agentkit sync` now?" and
  "agentkit.toml already exists. Overwrite it?" — now use the Yes / No toggle too (they still asked for y/n text)

## 0.5.2 — 2026-11-26
- `agentkit init` uses **arrow-key prompts**: choices are a radio list (↑/↓ or j/k to move, Enter to choose, a
  number to jump straight to an option), yes/no questions are a Yes / No toggle (←/→ to switch, Enter to confirm,
  or press y / n). After answering, the question collapses to one line with the answer
- Standard library only (termios on macOS/Linux, msvcrt on Windows); keys typed ahead are discarded so one
  Enter never answers two questions; Ctrl-C / Esc cancels without writing anything
- Falls back to the numbered prompts when input is piped, in CI, with `TERM=dumb`, or with `AGENTKIT_PLAIN=1`;
  `NO_COLOR` turns colours off

## 0.5.1 — 2026-11-26
- **Stack detection decides which developer agents exist** (single repo): a detected backend stack turns the
  Backend agent on with its skills, a detected frontend stack turns the Frontend agent on with its skills, and a
  role whose stack is not detected is turned off — no "Does this project have a backend/frontend?" questions.
  Shown as `✓ Backend agent: on — Laravel (PHP) detected in app` / `✗ Frontend agent: off — no frontend stack detected`
- Only when **nothing** is detected (an empty repo) does the wizard ask which agents and stacks the project will have;
  `agentkit init --yes` on an empty repo creates no developer agents and says so
- `--ask-all` still asks for every agent, with detection as the default, to override the decision
- Stack questions show examples for the role (backend vs frontend); skills lines say whether they came from the
  detected stack or a typed one

## 0.5.0 — 2026-11-25
- **Stack skills per agent.** 23 skill packs in `skills/`, each with `core.md` (always read), `checklist.md`
  (before reporting done), `avoid.md` (outdated patterns) and `reference/` (on demand), grounded in official
  style guides and current framework versions:
  - backend: `php`, `laravel` (11+), `go` (1.22+), `node` (20+)
  - frontend: `typescript`, `react` (18/19), `next` (14/15 App Router), `vue` (3), `nuxt` (3/4), `svelte` (5),
    `sveltekit` (2), `angular` (17+)
  - qa: `qa-laravel`, `qa-go`, `qa-node`, `qa-react`, `qa-vue`, `qa-svelte`, `qa-angular`, `qa-playwright`, `qa-cypress`
  - product owner: `spec-writing`; jira agent: `jira-workflow`
- `agentkit init` picks each agent's skills from the detected stack (✓ shown, editable with `--ask-all`) and
  stores them as `skills = ["laravel@1", …]` per role; dependencies are added automatically (next → react → typescript)
- Detection: SvelteKit (`@sveltejs/kit`), Go routers (chi, Gin, Echo, Fiber), framework major versions
  (composer.lock/composer.json, package.json, go.mod, engines) stored as `framework_version`
- `agentkit sync` generates role-scoped skills, so an agent never loads another role's skills:
  `.agentkit/skills/<role>/<skill>/` (source, committed), `.claude/skills/<role>-<skill>/SKILL.md` (+ subagent
  `skills:` frontmatter), OpenClaw workspace `skills/`, and recommended tool configs in `.agentkit/tooling/`.
  Role cards get a "Your skills" section. Multi-repo: each repo gets only its agents' skills
- `agentkit doctor` checks skills (unknown names, version pins, framework version covered, recommended tools)
- New command: `agentkit skills` (available skills) and `agentkit skills --project-view` (skills per agent here)
- Configs without a `skills` key get the defaults for their stack, so 0.4 projects work after `sync`
- New: `tests/smoke-skills.sh`

## 0.4.0 — 2026-11-25
- **Jira agent** (`roles/jira.md`): the only agent that talks to Jira. It verifies and claims intake issues,
  mirrors features/stories/tasks/bugs, statuses and fix versions, relays questions, and reports human
  transitions. It never decides workflow and never makes human-gate transitions. Off unless `jira.enabled`
- `agentkit init` asks "Use a Jira agent?", then: site, project key, access (Atlassian MCP / REST API / acli),
  intake status, allowed groups, intake issue types, max features in progress, and whether branch names carry
  the Jira key (`feature/{jira_key}-{id}`). Phase statuses and issue types use kit defaults (`--ask-all` to change)
- Orchestrator rules for Jira (`roles/_jira/orchestrator.md`): intake via Jira event + safety-net JQL check,
  claim-before-start, WIP limit, human gates approved by a person's transition in Jira, pause/cancel
- All other agents get a short Jira rule (`roles/_jira/common.md`): never call Jira, Jira key in commit bodies
- `agentkit doctor` checks the Jira config, and — with `JIRA_EMAIL` + `JIRA_API_TOKEN` set — checks live that the
  project, issue types, phase/intake statuses and groups exist and the service account has the needed permissions
- `state.json → jira` (feature, stories, tasks, bugs, fix version); result report `jira` block
- Jira setup guide: `adapters/jira/README.md` (service account, statuses, automation webhook, poll JQL)
- Fix: Claude Code agent `description` values are now quoted, so descriptions containing ":" are valid YAML
- New: `examples/laravel-vue-jira.toml`, `tests/smoke-jira.sh`, `tests/mock_jira.py`

## 0.3.0 — 2026-11-23
- **Multi-repo projects.** `agentkit init` first asks whether the project is single-repo or multi-repo
  (backend and frontend in separate repositories) and continues accordingly:
  - where specs/state live (a dedicated coordination repo, or the backend repo), paths to the other repos
    (sibling folders are suggested), remotes, and stack detection **inside each repo**
  - the API contract (OpenAPI file, detected in the backend repo), preview URL per feature, contract test
    against the deployed API, and when the Frontend agent may start: `after-deploy` or `mock-first`
  - which repo holds the QA tests
- New `api-ready` gate (backend → frontend), checked by the Orchestrator from evidence: contract tagged,
  backend checks green, deployed + `/version` matches, contract test against the deployed URL passed
- Multi-repo role rules (`roles/_multirepo/`): repo map, same-name branches, contract versions in every
  assignment, contract change requests, release order (backend first)
- `sync` writes into every repo: the coordination repo gets all roles, the orchestrator command and OpenClaw;
  backend/frontend repos get only the roles that work there, plus an AGENTS.md block that points to the specs
- `doctor` checks each repo (git, release branch, role folders, commands in the repo they run in, contract)
- `state.json`: `repos`, `dependencies.api-contract`, `dependencies.api-ready`, `repo` per task;
  result report: `repo`, `contract_version`, `deploy`, `contract_change_request`
- New: `examples/multi-repo.toml`, `workflow/state.example.multirepo.json`, `tests/smoke-multirepo.sh`

## 0.2.2 — 2026-11-22
- `init` no longer asks about things it detected: backend/frontend (stack + folder), release branch,
  QA tests folder and commands are accepted and shown with ✓. Only undetected values are asked
- Model per role, Spec Kit folder and constitution path are only asked with `--ask-all`
- New `agentkit init --ask-all`: ask everything, with detected values as defaults

## 0.2.1 — 2026-11-22
- Fix: `init` crashed with UnicodeEncodeError when an answer contained a half-deleted multi-byte
  character (e.g. Georgian letters). Line editing (readline) is now enabled for prompts, and an answer
  with unreadable bytes is rejected and asked again
- All files are read and written as UTF-8 regardless of the system locale
- Branch names and folder paths are checked for spaces

## 0.2.0 — 2026-11-22
- `agentkit init` is interactive: detects the stack (Laravel/PHP, Go, Node, Vue/React/Next/Nuxt/Angular/Svelte,
  npm/pnpm/yarn/bun, Playwright/Cypress, release branch) and asks about project, team, runtimes, commands,
  generated files and gates; shows a summary before writing and offers to run `sync`
- `agentkit init --yes` (or non-terminal stdin) accepts the detected defaults without questions
- 'release' is always a human gate

## 0.1.0 — 2026-11-22
- First version: orchestrator + product-owner, backend, frontend, qa role cards
- SDLC workflow with gates, `state.json` and result-report schemas
- `agentkit init | sync | doctor | version`
- Adapters: Claude Code (subagents + /orchestrate), AGENTS.md managed block, OpenClaw snippet + workspaces
