# Research — agent-kit 0.7.8

Status: **complete**. The OpenClaw docs check required by `docs/plan-0.7.8.md` found differences from the plan;
the user chose D-1 – D-3 on 2026-12-13.

## Sources

- Installed OpenClaw: `meta.lastTouchedVersion = 2026.11.5` in `~/.openclaw/openclaw.json` (only the key structure was
  read, never values). The `openclaw` CLI is not on `PATH` in the dev shell.
- Local config shape: strict JSON (no comments), `agents.defaults` + `agents.entries` (map keyed by id; one inline
  agent `main` with `identity.emoji`), no `$include`.
- Docs read 2026-12-13 (they don't say which release they describe): `gateway/configuration`,
  `gateway/configuration/common-tasks`, `gateway/configuration/hot-reload`, `gateway/config-secrets-env`,
  `gateway/config-agents/entries-and-multi-agent`, `concepts/multi-agent`, `tools/subagents`, `cli/config`,
  `cli/doctor`, `cli/doctor/lint`, `help/environment`.

## Findings vs `docs/plan-0.7.8.md`

| # | Plan says | Docs / installed version say |
|---|---|---|
| F-1 | Agents in `agents.list` (array) | Current format: `agents.entries`, map keyed by id. `agents.list` is legacy; "runtime admission requires the current roster format". `default: true` is retired. |
| F-2 | `list: { $include: ["<abs>/…/agents.json5"] }` | Include paths resolve relative to the including file and must stay inside the folder holding `openclaw.json`, unless `OPENCLAW_INCLUDE_ROOTS` (absolute dirs, `:` / `;` separated, tilde-expanded) allows more. |
| F-3 | Include next to inline entries: to check | Single include "replaces the containing object"; array includes deep-merge in order; sibling keys "merged after includes (override included values)". Shown at section level; inside `agents.entries` not documented. |
| F-4 | Included file = commented `agents.json5` | Comments in included files: not documented. |
| F-5 | "Restart the OpenClaw gateway" | Gateway watches config **and included files**; `agents` changes hot-apply (up to ~5 min without a file event). `OPENCLAW_*` variables are restart-class. Invalid reloads are skipped; last good config stays. |
| F-6 | `identity: { name, emoji }` | Confirmed (`name`, `theme`, `emoji`, `avatar`). |
| F-7 | `agents.defaults.systemAgent.agentId` | Confirmed. Without it, unbound messages in a multi-agent fleet are not dispatched. |
| F-8 | `tools.profile/deny`, `subagents.allowAgents/requireAgentId` | Confirmed per entry. |
| F-9 | — | Read-only check: `openclaw config validate --json` (no gateway needed; `valid`, `error`, `issues[].path`); exit code not documented → read `valid`. |
| F-10 | — | `OPENCLAW_INCLUDE_ROOTS` is read from the process env (service/launchd env) or `~/.openclaw/.env`; a workspace `.env` drops `OPENCLAW_*`; `env.vars` in the config is not reliable for it. |

## Decisions

### D-1 — Generate `agents.entries` (F-1) — user: yes
- **Decision**: `agents.json5` and the include file use the keyed `entries` map. No `default: true`.
- **Rationale**: the legacy list does not load on the installed version.
- **Alternatives**: keep `list` and tell users to run `openclaw doctor --fix` (rejected: agents wouldn't load).

### D-2 — Include the project file directly; user sets `OPENCLAW_INCLUDE_ROOTS` (F-2, F-10) — user's choice
- **Decision**: `link` includes `<project>/.agentkit/openclaw/entries.json` by absolute path. It does **not** set the
  variable (it can't reach the gateway's service env, and `~/.openclaw/.env` holds API keys — the kit doesn't edit
  credential files). It prints the exact line to add, with both places:
  `OPENCLAW_INCLUDE_ROOTS=<project>/.agentkit/openclaw` in `~/.openclaw/.env` or the gateway service environment,
  joined with `:` if a value already exists, then "restart the gateway once".
- **Doctor**: reads `OPENCLAW_INCLUDE_ROOTS` from its own process env and the single matching line from
  `~/.openclaw/.env` (other lines are skipped unparsed and never printed). Found and covering the folder → ✓;
  not found → ! (warning, not ✗: it may be set in the service env, which doctor can't see).
- **Alternatives**: kit-owned copy in `~/.openclaw/agentkit/` (recommended, not chosen); merging into
  `openclaw.json` (avoided by the plan).

### D-3 — Include inside `agents.entries`, next to inline agents; validate when possible (F-3, F-9) — user: yes
- **Decision**: `agents.entries.$include` holds the project's file (string for one, array once there are several
  projects; an existing string is turned into an array, keeping it first). Inline entries such as `main` stay
  where they are, as siblings. After writing, if `openclaw` is on `PATH`, run `openclaw config validate --json`;
  `valid: false` → restore from `openclaw.json.bak` and show the `issues`. Not on `PATH` → "couldn't verify; run
  `openclaw config validate` yourself".
- **Rationale**: sibling-merge rule makes inline + include coexist; validation plus rollback covers the
  undocumented part. Doctor on the gateway side keeps the last good config if a reload is invalid.
- **Alternatives**: stop and ask every time (plan default; rejected by user); user tests by hand first.

### D-4 — A separate strict-JSON include file (F-4, AC-26)
- **Decision**: sync writes two files: `agents.json5` (commented, for reading / hand merge, AC-4, AC-32) and
  `entries.json` (strict JSON: the same entries map, no comments; the include target). Both are hash-locked and
  git-ignored like the rest of `.agentkit/openclaw/`.
- **Rationale**: comments in included files are undocumented; strict JSON is valid JSON5 and safe.

### D-5 — Messages about reload (F-5)
- **Decision**: first link: "set OPENCLAW_INCLUDE_ROOTS (see above), then restart the gateway once". Later changes
  (sync, re-link): "OpenClaw picks up changes automatically (can take a few minutes); restart the gateway if the
  agents don't appear." Doctor's stale-path fix: "agentkit sync — OpenClaw reloads it; restart the gateway if not".

### D-6 — Editing `openclaw.json` safely with the standard library (FR-013)
- **Decision**: edit only when the file round-trips: `json.loads` succeeds **and** `json.dumps(data, indent=N,
  ensure_ascii=False)` (N detected from the file) reproduces the original text apart from a trailing newline.
  Otherwise print the exact JSON to add and change nothing. Key order is preserved (dicts keep order).
- **Rationale**: no JSON5 parser in the stdlib; round-trip equality proves no comment or formatting is lost.
- **Alternatives**: a hand-written JSON5 parser (more code, still can't keep comments on rewrite).
- **Secrets**: the parsed config is held in memory only; nothing from it is printed except agent ids, workspace
  paths, include paths and the default agent id. `.bak` is written with the original file's mode (and never
  wider than 0600 if the original is).

### D-7 — Detecting "linked" vs "merged by hand" (AC-27 – AC-31)
- Linked: an `agents.entries.$include` (string or array item) resolves to this project's `entries.json`.
- Merged by hand: no include, but every generated id is an inline key with the same `workspace`.
- Stale: an include points to `<old>/.agentkit/openclaw/entries.json` for this project's prefix, or inline ids
  match but workspaces differ, or `entries.json` workspaces differ from the current project path.
- Config path: `--config` for link; doctor uses `$OPENCLAW_CONFIG_PATH` if set, else `~/.openclaw/openclaw.json`.

### D-8 — Validating result and state files (AC-8, AC-9, AC-14, AC-16)
- **Decision**: add `lib/agentkit_schema.py`, a small stdlib validator for the JSON Schema subset the kit uses
  (`type`, `enum`, `required`, `properties`, `items`, `minimum`, `additionalProperties` as schema, `allOf` +
  `if`/`then`). Schemas use `allOf: [{ if: { properties: { status: { const: "needs_input" } } }, then: { required:
  ["question"] } }]`, so `const` is supported too. No new CLI command (not in scope); tests call it with
  `python3 -c`.
- **Alternatives**: `jsonschema` package (violates Principle II); checking `question` with ad-hoc test code
  (doesn't prove the schema itself is right).

### D-9 — `waiting` in the state file
- **Decision**: add `waiting` to `phase`, plus a top-level optional `waiting` object `{question, asked_by, options,
  asked_at, reminded_at, previous_phase}`; required `question`, `asked_at`, `previous_phase` when `phase` is
  `waiting`. `previous_phase` lets the Orchestrator resume where it stopped.
- **Rationale**: keeps one phase field; the extra object holds what the plan lists.

### D-10 — Gate settings
- **Decision**: `[gates] answer_reminder_hours = 4`, `answer_timeout_hours = 72`, written by init (wizard asks no
  new questions; defaults only) and the template; sync fills missing keys with defaults when rendering the
  Orchestrator card (`{{gates.answer_reminder_hours}}`). The upgrade path keeps existing keys and comments.

### D-11 — Role emojis (AC-32)
- Orchestrator 🧭, Product Owner 📋, Backend 🛠, Frontend 🎨, QA 🔍, Jira 🎫. Fixed in code next to `ROLES`.
