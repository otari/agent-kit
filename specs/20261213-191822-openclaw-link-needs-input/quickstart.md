# Quickstart — validating agent-kit 0.7.8

Everything runs in temp folders; never against the real `~/.openclaw/openclaw.json`.

## Prerequisites

- Python 3.11+, bash; kit checked out on branch `0.7.8-openclaw-link-needs-input`.
- `export KIT=$PWD; T=$(mktemp -d)`; a sample project in `$T/proj` with `agentkit init --yes` and
  `[targets] openclaw = true`.
- Fake OpenClaw: `$T/oc/openclaw.json` = `{"agents":{"entries":{"main":{"identity":{"emoji":"🦞"}}}},"channels":{"x":{"token":"SECRET"}}}`
  and, for AC-40, a fake `openclaw` script on `PATH` printing `{"valid": false, "issues": [...]}`.

## Scenarios

| # | Do | Expect | ACs |
|---|---|---|---|
| 1 | `agentkit sync` in `$T/proj` | every `workspaces/*/AGENTS.md` starts with `## Where you are — read first` and the abs project root; no `## Project location`; `entries.json` is strict JSON with identity; `agents.json5` has the per-entry comment | AC-1, 2, 4, 26, 32 |
| 2 | `agentkit sync` again | no files written | Principle IV |
| 3 | `agentkit doctor` (OPENCLAW_CONFIG_PATH unset, HOME=$T) | `· OpenClaw config not found` | AC-31 |
| 4 | `agentkit openclaw link --config $T/oc/openclaw.json </dev/null` (also with `--yes`) | refuses, file unchanged, no `.bak` | AC-20 |
| 5 | link, answer no | no change | AC-18 |
| 6 | link, answer yes, yes | `.bak` written; `entries.$include` added; `main` and `channels.x.token` unchanged; `systemAgent.agentId` set; output never contains `SECRET`; include-roots line printed | AC-17, 23, 33, 39 |
| 7 | link again | `already linked` | AC-19 |
| 8 | doctor with `OPENCLAW_CONFIG_PATH=$T/oc/openclaw.json` | ✓ linked, ✓ workspaces N of N, ! include roots (unless set) | AC-5, 27, 39 |
| 9 | set `defaults.systemAgent.agentId` to `other`, link | asks to replace showing `other`; no → stays | AC-34; doctor ! AC-35 |
| 10 | `mv $T/proj $T/moved`; doctor there | ✗ paths point to old; ✗ agents differ | AC-6, 30 |
| 11 | config with a `//` comment | link prints lines, changes nothing | AC-21 |
| 12 | fake `openclaw` returns `valid:false` | link restores from `.bak`, exit 1 | AC-40 |
| 13 | hand-merged inline entries matching | ✓ merged by hand | AC-28 |
| 14 | `python3 -c` validate example `needs_input` result; same without `question` | valid; invalid | AC-8, 9, 16 |
| 15 | validate a `waiting` state example | valid | AC-14 |
| 16 | grep `agentkit.toml` from `init --yes` | both `answer_*_hours` keys with 4 / 72 | AC-15 |
| 17 | OpenClaw off, doctor | no OpenClaw lines | AC-7 |

## Run all

```bash
for t in tests/smoke*.sh; do bash "$t" || echo "FAIL $t"; done   # 10 suites, all pass (AC-38)
```
