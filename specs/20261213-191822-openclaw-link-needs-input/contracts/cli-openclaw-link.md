# Contract — `agentkit openclaw link`

```
agentkit [--project DIR] openclaw link [--config PATH] [--yes]
```

- `--config`: OpenClaw config; default `$OPENCLAW_CONFIG_PATH`, else `~/.openclaw/openclaw.json`.
- `--yes`: accepted for consistency but **never answers the questions below** (AC-20).
- Needs a prior `agentkit sync` with `[targets] openclaw = true` (else exit 1: "run agentkit sync first").

## Flow

1. Config missing → `OpenClaw config not found at <path> — is OpenClaw set up on this machine?` exit 1, nothing written.
2. Not round-trippable / unparsable → `Can't edit <path> safely (comments or formatting would be lost). Add this
   yourself:` + JSON snippet; exit 1, nothing written (AC-21).
3. Already linked → `already linked (<path>)`; then go to step 6 (default agent) — exit 0 if nothing else asked.
4. Show the change:
   ```
   In <path>, agents.entries will get:
     "$include": "<coord root>/.agentkit/openclaw/entries.json"  (or added to the existing list)
   Agents already there stay: main, …
   ```
   Stale include for this project (another folder, or a path that no longer exists) → shown as "replace <old> with
   <new>". Agents already in the config are never moved, renamed or changed (AC-22).
5. Radio yes/no: **`Add this include to <path>?`** Default no. No answer can be read (input
   ends / EOF) → `link needs an answer; run it in a terminal` exit 1, nothing written (AC-20). Answers may come
   from a terminal or a pipe (tests); `--yes` never supplies one. No / Ctrl-C → `no change` exit 0 (AC-18).
   Yes → write `<path>.bak` (copy of the current file), write the new file (same indent, key order, trailing
   newline), then validate (step 7).
6. Default agent: if `agents.defaults.systemAgent.agentId` ≠ `<prefix>orchestrator`, radio yes/no:
   - unset: **`Make the Orchestrator (<id>) the default agent?`**
   - set to X: **`The default agent is X. Replace it with the Orchestrator (<id>)?`** (AC-34)
   Yes → backup (if not written this run) + write. No → unchanged.
7. Validate: if `openclaw` on `PATH` → print `running: openclaw config validate --json`; `valid: false` → restore
   `.bak`, print `issues[].path: message`, `restored <path> from backup`, exit 1 (AC-40). Not on `PATH` →
   `couldn't verify — run: openclaw config validate`.
8. Include roots: if not covered (data-model) → print
   ```
   OpenClaw only reads includes from allowed folders. Add this to ~/.openclaw/.env
   (or the gateway service environment), then restart the gateway once:
     OPENCLAW_INCLUDE_ROOTS=<coord root>/.agentkit/openclaw    (append with ":" — ";" on Windows — if it has a value)
   ```
   Covered → `OpenClaw picks up changes automatically (can take a few minutes); restart the gateway if the agents
   don't appear.` (AC-39)

## Guarantees

- Only `agents.entries.$include` and `agents.defaults.systemAgent.agentId` change; existing inline entries, other
  includes, tokens, channels and all other keys keep their values and order (AC-23).
- Nothing from the config is printed except agent ids, include paths, workspace paths and the default agent id.
- Exit codes: 0 done / no change / already linked; 1 refused, unsafe, missing, validation failed.

## `agentkit sync` line (AC-25)

With OpenClaw on, after writing: `OpenClaw: linked ✓` | `OpenClaw: not linked — run agentkit openclaw link` (+ the
include line) | `OpenClaw: linked to an old folder — run agentkit openclaw link` | silent when no config exists
(info: `OpenClaw not found on this machine`).
