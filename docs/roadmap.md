# Roadmap

What's agreed, proposed or parked, with the shape already discussed. Status: **next** (agreed, ready to build),
**proposed** (designed, needs decisions), **parked** (deliberately postponed), **idea**.

## Next

### Smoke tests on macOS — next
The suites assume Linux tools: eight places use GNU `sed -i` (BSD `sed` needs `-i ''`), and `smoke-setup.sh` sets
`PATH=…:/usr/bin:/bin`, so it runs macOS's Python 3.9, which has no `tomllib`. Fix: a portable in-place edit (a small
`python3` or `perl -pi` helper), keep the Python 3.11+ found first on `PATH`, and replace `! cmd` negative checks
(they never stop a `set -e` script) with a helper like `nope` in `smoke-openclaw.sh`. Make the suites ignore the
developer's real `~/.openclaw` (`OPENCLAW_CONFIG_PATH` / `HOME` in a temp folder). Then 0.7.8's "all suites pass"
holds on macOS too; CI on Linux + macOS stays an idea below.

### Command names in role cards (command-ownership fix) — next
The newest framework releases renamed their Claude Code commands: Spec Kit `/speckit-plan` (was `/speckit.plan`),
OpenSpec `/openspec-propose` (was `/opsx:propose`; the 2.3 core set is propose, explore, apply, archive, sync,
update — new, continue, ff, verify, bulk-archive, onboard need `openspec config profile`). Agreed ownership changes
(from the "framework commands — solutions" workbook):
- Spec Kit: checklist → Product Owner; analyze → Orchestrator at the tasks gate; converge → Orchestrator before QA;
  plan → also Frontend; tasks → Orchestrator.
- OpenSpec: core-profile instructions with expanded-only extras and fallbacks; `validate --strict` at the tasks gate
  and before archive; list/status for the Orchestrator; `/opsx:sync` forbidden.
- Ideally read installed command names at sync time; add a test that each command appears in its owner's card.

### `agentkit init` "Update it" mode — next (agreed shape)
When `agentkit.toml` exists: ◉ Update it (keep settings, ask only what's new or different) ○ Start over ○ Cancel.
Keep keys the wizard doesn't ask about (`extra_rules`, Jira statuses, contract details) and comments; show
detection differences next to current values; offer newly detected stacks; show a diff before writing; write
nothing when nothing changes.

## Proposed

### Chat + Jira intake and chat updates — proposed (see `docs/design/chat-jira-intake.md`)
Chat is a door, Jira is the record, the Orchestrator starts work. Request in Slack/Discord → Jira agent creates a
Draft issue → start approved (allowed requester automatically, otherwise a verified Start button or Jira) → normal
Jira intake. Clarifications and progress go to the same thread and are mirrored to Jira. Needs OpenClaw connected
to Slack/Discord. Five open decisions listed in the design note.

### Notifications (`agentkit notify`) — proposed
Fixed-format messages from `state.json` (started, waiting for a person, phase changed, blocked, QA result, release
PR, done) to Slack/Discord. Order: 1) webhooks (any runtime), 2) OpenClaw route with one status message per feature
edited in place + threads, 3) later: approval buttons with identity checks, daily digest. Approvals never count from
a plain chat reply. Built together with chat intake (same connection).

### Wizard: Jira project picker for MCP / acli access — idea
0.7.7 lists projects via the REST API with a token; with `access = atlassian-mcp` the agents use MCP and the token
is only for checks. Consider a check path that doesn't need a token.

## Shipped

- **0.7.8** — OpenClaw workspaces ("Where you are", project root first), `agents.entries` + `entries.json`,
  `agentkit openclaw link` (include, backup, validate, default agent), doctor link checks, readable names;
  `needs_input` + `waiting` (reminder 4 h, timeout 72 h). Spec: `specs/20261213-191822-openclaw-link-needs-input/`.

## Parked

### OpenClaw sandbox support — parked (2026-12-13)
OpenClaw can run an agent's tools in a container. Then the project root must be mounted read-write, the stack's tools
(PHP/Composer, Go, Node, specify/openspec, git) must be in the image, network and secrets must be available. Without
kit support those failures look like agent mistakes. Parked: nobody uses the sandbox yet; running without it on a
local machine with a trusted team is acceptable. Revisit with cloud OpenClaw / `agentkit image` (sandbox matters there:
hosts hold deploy keys, chat intake is less trusted). Minimal version when revisited: config note, doctor warning,
role-card line "report blocked: project root not reachable (sandbox?)".

### Engineering-practice skills adapted from obra/superpowers — parked
Take only what doesn't collide, rewritten as agent-kit packs (MIT notice travels with them; packs live in the kit,
no clone at init):
- merge: `tdd@1` (tests name their AC-n), `debugging@1` (root cause in the report), `verification@1` (required
  `evidence` field in result reports), receiving-code-review folded into debugging; writing-skills as the method for
  testing our own packs.
- with workflow changes (later): code-review gate (`review` phase + Reviewer agent); worktrees per role (single repo).
- omitted: brainstorming, writing-plans, executing-plans, subagent-driven-development, dispatching-parallel-agents,
  finishing-a-development-branch, using/diagnosing-superpowers (they duplicate the spec framework, the Orchestrator
  or the human merge).
Not a third spec framework: no AC ids, no spec check, no rules file, no init CLI.

### Imported stack skills from Jeffallan/claude-skills — parked
Use as an extra pack source, not a plugin (plugin = no per-agent scoping, Claude Code only). An
`agentkit skills import` at a pinned commit would turn chosen skills into packs (`SKILL.md` → `core.md`,
`references/` → `reference/`). Take: Laravel Specialist, PHP Pro, Go Pro, TypeScript Pro, Vue Expert, Angular
Architect, Next.js Developer, React Expert, NestJS Expert, Playwright Expert, Test Master, (optional) Secure Code
Guardian, Debugging Wizard. Leave: Feature Forge, workflow commands, Fullstack Guardian, Atlassian MCP skill. No Nuxt,
SvelteKit or Cypress there — keep ours. Decide together with superpowers as one "external skill sources" design.

## Ideas
- **Cloud OpenClaw per developer**: clone the repo on the host, git is the sync channel, run `agentkit sync` +
  `agentkit openclaw link` there; secrets only at runtime.
- **Assignee-based Jira intake** for per-developer hosts: each host picks up issues assigned to its developer.
- **`agentkit image`**: a Docker image generated from detection (OpenClaw + PHP/Go/Node versions + tools); pairs
  with sandbox support.

### From the technical review
- Enforce role boundaries by tooling: per-role path allow-lists (Claude Code hooks, OpenClaw tool policy) and a CI
  check that validates `state.json` and result reports.
- CI: smoke tests on Linux, macOS, Windows; pytest for detection and rendering.
- Split `bin/agentkit` into modules (sync, doctor, render, jira).
- Verify the OpenClaw config snippet against a running gateway; record the tested OpenClaw version.
- Small evals per skill pack before bumping its version.
- `agentkit feature new`, `agentkit status`; OpenClaw cron/hooks generation (`agentkit openclaw apply`).
- Vue SSR detection; a Reviewer agent.
