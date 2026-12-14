# OpenClaw adapter

`agentkit sync` (with `targets.openclaw = true`) writes, inside the project:

```
.agentkit/openclaw/
  entries.json                      # the agents, in OpenClaw's agents.entries format — OpenClaw includes this file
  agents.json5                      # the same agents with comments, to read (or to merge by hand)
  workspaces/<agent-id>/AGENTS.md   # rendered role card per agent, starting with "Where you are"
  workspaces/<agent-id>/skills/     # the agent's skill packs
```

This folder contains absolute paths for this machine, so it is git-ignored.

## What a workspace is
OpenClaw starts every agent in its **workspace** and reads `AGENTS.md` and `skills/` from there. The workspace holds
**instructions only**; the code is in the project root. Each workspace `AGENTS.md` therefore starts with a
"Where you are — read first" section: the project root, "run `cd <project root>` before any file or shell work",
and "if you can't reach it, report `blocked` with 'project root not reachable'". Agents never write code, specs or
results into the workspace.

## Connect the agents to OpenClaw (once per machine)

```bash
agentkit sync
agentkit openclaw link            # or: agentkit openclaw link --config /path/to/openclaw.json
```

`link` shows the change and asks **"Add this include to ~/.openclaw/openclaw.json?"** (`--yes` doesn't skip this:
the file isn't part of the project). On yes it:
- writes `openclaw.json.bak` (an exact copy) first;
- adds this project's `entries.json` to `agents.entries.$include` — agents already there (for example `main`) and
  other projects' includes stay as they are; nothing else in the file changes (tokens, channels, models…);
- runs `openclaw config validate --json` when the `openclaw` command is installed, and restores the backup if the
  check fails;
- then asks **"Make the Orchestrator (<project>-orchestrator) the default agent?"**
  (`agents.defaults.systemAgent.agentId`; if another default is set, it shows it and asks before replacing it).

If `openclaw.json` has comments or formatting `link` can't reproduce, it prints the lines to add instead and
changes nothing. Running `link` again says "already linked". A project that moved to another folder: run
`agentkit sync`, then `agentkit openclaw link` — it replaces the old include.

### Allow the include folder (once per machine)
OpenClaw only reads `$include` files inside `~/.openclaw` unless `OPENCLAW_INCLUDE_ROOTS` allows more. `link` prints
the line; add it to `~/.openclaw/.env` (or the gateway service's environment) and **restart the gateway once**:

```bash
OPENCLAW_INCLUDE_ROOTS=/abs/path/to/project/.agentkit/openclaw     # several projects: join with ":" (";" on Windows)
```

agent-kit doesn't edit `~/.openclaw/.env` itself: it holds your API keys.

### After that
OpenClaw watches the config and included files, so later `agentkit sync` runs are picked up automatically (it can
take a few minutes); restart the gateway if the agents don't appear. The agents show in the Control UI (`/agents`)
and in `openclaw agents list` with readable names such as `Backend · ticketing-web` 🛠.

`agentkit sync` ends with one line: `OpenClaw: linked ✓`, or what to do. `agentkit doctor` ("This machine") checks:
workspaces exist, paths match the project's folder, OpenClaw knows the agents (linked or merged by hand), the
include file still exists, `OPENCLAW_INCLUDE_ROOTS` (in this shell or `~/.openclaw/.env`), and that the
Orchestrator is the default agent.

### Merging by hand instead
Copy the entries from `agents.json5` into `agents.entries` in your `openclaw.json`. `doctor` reports "merged by
hand" while ids and workspace paths match; re-merge after the project moves.

### Upgrading from 0.7.7
0.7.7 generated the old `agents.list` array, which current OpenClaw no longer loads. Remove the agents you merged
from it (or run `openclaw doctor --fix`), then run `agentkit sync` and `agentkit openclaw link`.

## Team rules in the generated entries
1. Only the orchestrator gets delegation tools (`sessions_spawn`, `subagents`) and an `allowAgents` list limited to
   the team (`requireAgentId: true`); workers get no spawn rights.
2. Roles whose `runtime` is a coding harness (`claude-code`, `codex`, …) are emitted with a comment: run them
   through OpenClaw's ACP runtime (enable ACP and an ACP backend plugin, then set the agent's runtime as described
   in the OpenClaw docs for your version).
3. Sandboxing isn't covered by the kit yet (see the roadmap). If you sandbox agents, the project root must be
   mounted read-write and the stack's tools must be in the image.

OpenClaw config keys change between releases — checked against OpenClaw 2026.11.5
(https://docs.openclaw.ai/gateway/config-agents).

## Agent ids
By default each project gets its own team, prefixed with the project name
(`rune-orchestrator`, `rune-backend`, …), so several projects can live in one gateway.
A single shared team serving many projects is on the roadmap (see the kit README).

## Multi-repo projects
`entries.json`, `agents.json5` and the workspaces are generated only in the coordination repo; `link` and
`OPENCLAW_INCLUDE_ROOTS` use the coordination repo's `.agentkit/openclaw`. Each workspace's "Where you are" names
the repo the agent works in (absolute path on this machine) and the coordination repo for specs: the orchestrator
and product owner in the coordination repo, backend and frontend in their own repos, QA in the repo that holds its
tests. To trigger the `api-ready` check, deliver the backend's deploy event (a GitHub webhook, or a final step in
the deploy workflow that posts to the orchestrator's channel) to the orchestrator. The orchestrator still verifies
CI, `/version` and the contract test itself before passing the gate.
