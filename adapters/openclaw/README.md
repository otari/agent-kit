# OpenClaw adapter

`agentkit sync` (with `targets.openclaw = true`) writes, inside the project:

```
.agentkit/openclaw/
  agents.json5            # snippet to merge into your openclaw.json → agents.list
  workspaces/<agent-id>/AGENTS.md   # rendered role card per agent
```

This folder contains absolute paths for this machine, so it is git-ignored.

## How to wire it up
1. Merge the entries from `agents.json5` into `agents.list` in your OpenClaw config.
2. Only the orchestrator gets delegation tools (`sessions_spawn`, `subagents`) and an
   `allowAgents` list limited to the team; workers get no spawn rights.
3. Roles whose `runtime` is a coding harness (`claude-code`, `codex`, …) are emitted with a
   comment: run them through OpenClaw's ACP runtime (enable ACP and an ACP backend plugin,
   then set the agent's runtime as described in the OpenClaw docs for your version).
4. Sandbox the orchestrator — sub-agents spawned from a sandboxed session must also be sandboxed.
5. Restart the gateway and check with `agents_list` / `/subagents list`.

OpenClaw config keys change between releases — check the generated snippet against
the docs for your installed version (https://docs.openclaw.ai/tools/subagents).

## Agent ids
By default each project gets its own team, prefixed with the project name
(`rune-orchestrator`, `rune-backend`, …), so several projects can live in one gateway.
A single shared team serving many projects is on the roadmap (see the kit README).

## Multi-repo projects
The snippet and workspaces are generated only in the coordination repo. Each agent's workspace says which repo
it works in (absolute path on this machine): the orchestrator and product owner in the coordination repo,
backend and frontend in their own repos, QA in the repo that holds its tests. Make sure the gateway's sandbox
can reach all three checkouts. To trigger the `api-ready` check, deliver the backend's deploy event (a GitHub
webhook, or a final step in the deploy workflow that posts to the orchestrator's channel) to the orchestrator.
The orchestrator still verifies CI, `/version` and the contract test itself before passing the gate.
