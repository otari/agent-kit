# Plan — agent-kit 0.7.8 (agreed scope, not built yet)

Agreed on 2026-12-13. Source: the review of 0.7.7 ("agent-kit 0.7.7 — issues and solutions") plus the OpenClaw
discussion that followed. Build exactly this list; anything else goes to the roadmap first.

**In 0.7.8:** issue 1, issue 4, issue 8, items 9–12.
**Not in 0.7.8:** issue 2 (sandbox — parked), 5 (0.7.9), 6 (0.8.0), 3 and 7 (later, need input). See the bottom.

Before building: check the OpenClaw docs (installed version) for the exact shape of `$include` in `agents.list`,
whether `$include` can sit next to inline entries, `agents.list[].identity`, and
`agents.defaults.systemAgent.agentId`. If anything differs from this plan, say so before writing that part.

## Background (what we established)

- An OpenClaw **workspace** is the agent's home/cwd: OpenClaw reads `AGENTS.md` and `skills/` from it and file/shell
  tools start there. agent-kit makes one per agent under `.agentkit/openclaw/workspaces/<prefix>-<role>/`.
- The workspace holds **instructions only**; the code is in the project root. In 0.7.7 the project root is stated
  once, at the end of `AGENTS.md`, with no "cd there" instruction → agents may work in the wrong folder.
- OpenClaw doesn't discover workspaces by folder name: it uses the `workspace:` path from `agents.list` in
  `~/.openclaw/openclaw.json`. In 0.7.7 the user must merge `.agentkit/openclaw/agents.json5` into it by hand and
  restart the gateway; paths are absolute, so moving/re-cloning the project makes them stale.
- After the merge + restart, agents show in the Control UI (`/agents`) and `openclaw agents list`. Without
  `identity` they show as bare ids; with several agents none is default until `systemAgent.agentId` is set.
- OpenClaw config supports `$include` (e.g. `list: { $include: ["./…/agents.json5"] }`).

## 1. Workspace vs project root (issue 1)

**Now:** `## Project location` appended at the end of each workspace `AGENTS.md`; doctor has no OpenClaw checks.

**Change:**
- Every generated workspace `AGENTS.md` starts with:
  ```markdown
  ## Where you are — read first
  - This folder is your **workspace**: it holds only your instructions and skills.
    Never write code, specs or results here.
  - The project's code is in the **project root**: `<abs project root>`
  - Before any file or shell work, run `cd <abs project root>`
    (or into the worktree the Orchestrator gives you). Every path below is relative to it.
  - If the project root doesn't exist or you can't reach it, stop and report
    `blocked` with "project root not reachable". Don't search for it or work around it.
  ```
  Multi-repo: same block, with the agent's own repo root (and the coordination repo for specs).
  Remove the old trailing `## Project location` section (single repo); keep multi-repo location details.
- `agents.json5`: one comment per entry: `// workspace = instructions only; code lives in <root>`.
- Doctor, section "This machine" (only when `[targets] openclaw = true`):
  - ✓ `OpenClaw workspaces: N of N exist on this machine`
  - ✗ `OpenClaw paths point to <old>, but the project is at <now>` → `agentkit sync, then restart the OpenClaw gateway`

## 4. Waiting for an answer (issue 4)

**Now:** `workflow/result.schema.json` status is only `done | blocked | needs_change`. No way to say "I need a
person's answer".

**Change:**
- Add status `needs_input` with required `question` (string) and optional `options` (array of strings).
- Orchestrator role card: on `needs_input` → post the question to the human (Jira comment via the Jira agent, or the
  chat thread when that exists) and mark the feature `waiting` in `state.json`; after
  `gates.answer_reminder_hours` (default **4**) send one reminder; after `gates.answer_timeout_hours` (default **72**)
  mark the feature `blocked`. Never guess the answer; an answer counts only from a person.
- `state.schema.json`: allow the `waiting` state with `question`, `asked_at`, `reminded_at`.
- `agentkit.toml` / template / wizard: write the two `gates.*` settings with defaults.
- Example result file in `workflow/examples/`.

## 9. `agentkit openclaw link` (one-time per machine)

- New command `agentkit openclaw link [--config PATH]` (default `~/.openclaw/openclaw.json`).
- Shows the change, asks **"Add this include to <path>?"** (radio yes/no). `--yes` does **not** skip this question.
- On yes: write `openclaw.json.bak`, add `agents.list: { $include: ["<abs>/.agentkit/openclaw/agents.json5"] }`,
  keep any agents already there, then print "restart the OpenClaw gateway".
- If an include for this project already exists → "already linked", change nothing.
- If `$include` can't sit next to inline entries (per the docs check) → stop, explain, ask the user to choose; never
  move existing agents on its own.
- Never touches tokens, channels or other settings. JSON5 parsing: stdlib only — if the file can't be edited safely
  (comments/format the editor can't preserve), print the exact lines to add instead of rewriting.
- `agentkit sync`: when OpenClaw target is on, say "linked ✓" or print the lines + `agentkit openclaw link`.
- The generated `agents.json5` must have the shape `$include` expects (adjust if needed, or write a separate small
  include file).

## 10. Doctor: does OpenClaw know the agents?

"This machine" section, OpenClaw target only:
- ✓ `OpenClaw: linked (include in ~/.openclaw/openclaw.json)` or ✓ `merged by hand, ids and paths match`
- ✗ not linked / not merged → `agentkit openclaw link`
- ✗ ids or paths differ from the generated file → `agentkit sync`, then re-link or re-merge, restart the gateway
- · `openclaw.json` not found (OpenClaw not on this machine) — info only

## 11. Readable names

Each agent entry gets `identity: { name: "<Role> · <project>", emoji: "<role emoji>" }`
(e.g. `Backend · ticketing-web`, 🛠). Shown in the Control UI instead of `ticketing-web-backend`.

## 12. Orchestrator as default agent

`agentkit openclaw link` asks a second yes/no: "Make the Orchestrator the default agent?" → sets
`agents.defaults.systemAgent.agentId = "<prefix>orchestrator"`. If another default is already set, show it and ask
before replacing. Doctor: ! when the Orchestrator isn't the default (info + fix line).

## 8. Roadmap and docs

- `docs/roadmap.md`: cloud OpenClaw per developer; assignee-based Jira intake; `agentkit image` (Docker image built
  from detection); sandbox support (parked, with the Docker work). — **done in the hand-off**
- README + `docs/overview.md` + `adapters/openclaw.md`: what a workspace is, the one-time `link`, gateway restart,
  where agents appear (Control UI `/agents`, `openclaw agents list`).
- `CHANGELOG.md` 0.7.8 entry.

## Tests

- New `tests/smoke-openclaw.sh`: "Where you are" block present and first; comment in agents.json5; identity entries;
  `link` on a temp `openclaw.json` (adds include, writes .bak, keeps existing agents, decline = no change, second run
  = "already linked", `--yes` still asks / refuses non-interactively); doctor ✓/✗ cases (moved project, not linked).
- Existing smoke: a `needs_input` result validates; one without `question` fails.
- All suites green (10 with the new one). Then VERSION 0.7.8, deliver `agent-kit-0.7.8.zip`.

## Not in 0.7.8

| # | Item | When | Waiting on |
|---|---|---|---|
| 2 | Sandbox note/check (OpenClaw runs tools in a container: project root must be mounted rw, stack tools in the image, network, secrets) | parked → with cloud/Docker work | decision to use the sandbox |
| 5 | New command names (`/speckit-plan`, `/openspec-propose`) + ownership fix | 0.7.9 | — |
| 6 | `init` "Update it" mode | 0.8.0 | — |
| 3 | Mixed runtimes inside OpenClaw via ACP (today a TODO comment) | later | Oto: OpenClaw version / install method |
| 7 | Jira check without a REST token (MCP path) | later | Oto: Jira access path (MCP / REST / CLI) |
