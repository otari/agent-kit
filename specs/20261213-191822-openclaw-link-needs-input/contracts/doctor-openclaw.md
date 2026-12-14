# Contract — doctor, "This machine" section (only when `[targets] openclaw = true`)

| Case | Line | Fix line | AC |
|---|---|---|---|
| all workspaces exist | ✓ `OpenClaw workspaces: N of N exist on this machine` | — | AC-5 |
| some missing | ✗ `OpenClaw workspaces: M of N exist on this machine` | `agentkit sync` | AC-5 |
| generated paths ≠ project location | ✗ `OpenClaw paths point to <old>, but the project is at <now>` | `agentkit sync — OpenClaw reloads it; restart the gateway if not` | AC-6 |
| linked | ✓ `OpenClaw: linked (include in <config>)` | — | AC-27 |
| merged by hand, matching | ✓ `OpenClaw: merged by hand, ids and paths match` | — | AC-28 |
| not linked | ✗ `OpenClaw doesn't know this project's agents` | `agentkit openclaw link` | AC-29 |
| include file missing | ✗ `OpenClaw includes a file that no longer exists: <path>` | `agentkit openclaw link` (replaces it) | edge case (AC-30) |
| stale / partial | ✗ `OpenClaw agents differ from the generated file (<what>)` | `agentkit sync, then agentkit openclaw link (or re-merge); restart the gateway if they don't appear` | AC-30 |
| no config | · `OpenClaw config not found (OpenClaw not on this machine?)` | — | AC-31 |
| can't parse config | ! `Can't read <config>` | `openclaw config validate` | — |
| include roots not seen (linked only) | ! `OPENCLAW_INCLUDE_ROOTS doesn't include <coord root>/.agentkit/openclaw (checked this shell and ~/.openclaw/.env)` | `add it, then restart the gateway once; ignore if set in the gateway service` | AC-39 |
| Orchestrator not default (linked/merged only) | ! `Default agent is <X or none>, not the Orchestrator` | `agentkit openclaw link` | AC-35 |

OpenClaw off → none of these lines (AC-7). Paths in messages use `~` for the home folder.
