# Data model — agent-kit 0.7.8

## Agent entry (generated; in `entries.json` and `agents.json5`)

Key: `<prefix><role-id>` (prefix from `project.openclaw_prefix`, default `<project-slug>-`).

| Field | Value | Rule |
|---|---|---|
| `workspace` | absolute path `<coord root>/.agentkit/openclaw/workspaces/<id>` | must exist (doctor) |
| `identity.name` | `"<Role> · <project name>"` (Role: Orchestrator, Product Owner, Backend, Frontend, QA, Jira) | AC-32 |
| `identity.emoji` | fixed per role (research D-11) | AC-32 |
| `model` | only when set and runtime is `openclaw` | unchanged from 0.7.7 |
| `tools` | Orchestrator `{profile:"coding"}`; workers `{profile:"coding", deny:["sessions_spawn","subagents"]}` | unchanged |
| `subagents` | Orchestrator only: `{allowAgents:[team ids], requireAgentId:true}` | unchanged |

`agents.json5` = `{ agents: { entries: { <id>: {…} } } }` with comments (FR-003, model and ACP notes).
`entries.json` = `{ "<id>": {…} }` — the same entries, strict JSON, no comments; the include target (single include
replaces the containing `entries` object, inline siblings merged on top).

## OpenClaw config (`openclaw.json`, user-owned)

Touched paths only:
- `agents.entries.$include`: string or array of absolute paths. link adds `<coord root>/.agentkit/openclaw/entries.json`
  and replaces any include for this project that is stale or points to a missing file.
- `agents.defaults.systemAgent.agentId`: set to `<prefix>orchestrator` only on the second yes.
Everything else is read for detection and written back unchanged.

### Link status (derived; used by sync and doctor)

| Status | Condition | Doctor |
|---|---|---|
| `no-config` | config file missing | · info |
| `unreadable` | not strict-JSON round-trippable or invalid | ! + print lines to add |
| `linked` | an include equals this project's `entries.json` (resolved path) | ✓ |
| `merged` | no include; all generated ids inline with equal `workspace` | ✓ |
| `stale` | an include ending in `/.agentkit/openclaw/entries.json` that is not this project's and either (a) no longer exists, or (b) lists this prefix's ids; or inline ids with different workspaces | ✗ |
| `partial` | some generated ids inline, some missing or different | ✗ (treated as stale) |
| `not-linked` | none of the above | ✗ |

Include-roots check: `covered` (env or `~/.openclaw/.env` value has a dir containing `<coord root>/.agentkit/openclaw`;
single repo: coord root = project root) →
✓; `not-seen` → !.

Default agent: `orchestrator` (= `<prefix>orchestrator`) → nothing; other / unset → !.

## Result report (`workflow/result.schema.json`)

`status ∈ {done, blocked, needs_change, needs_input}`.
When `status = needs_input`: `question` (string, required, non-empty), `options` (array of strings, optional).

## Feature state (`workflow/state.schema.json`)

`phase` adds `waiting`. New optional object:

| Field | Type | Required when phase = waiting |
|---|---|---|
| `waiting.question` | string | yes |
| `waiting.options` | string[] | no |
| `waiting.asked_by` | role id | no |
| `waiting.asked_at` | ISO-8601 string | yes |
| `waiting.reminded_at` | ISO-8601 string \| null | no |
| `waiting.previous_phase` | phase (not `waiting`/`done`) | yes |
| `waiting.posted_to` | string (Jira key or thread ref) | no |

### Transitions (Orchestrator rules; agent-kit does not run timers)

```
<phase> --worker returns needs_input--> waiting   (post question; asked_at = now)
waiting --now - asked_at ≥ answer_reminder_hours, reminded_at null--> waiting (one reminder; reminded_at = now)
waiting --now - asked_at ≥ answer_timeout_hours--> blocked
waiting/blocked --answer from a person--> previous_phase   (answer passed to the worker; waiting cleared)
```
A reply from a bot, another agent or the agent itself never triggers the last transition.

## Gate settings (`agentkit.toml`)

`[gates] answer_reminder_hours = 4`, `answer_timeout_hours = 72` (positive integers; reminder < timeout, else sync
warns and uses defaults). Missing keys → defaults.
