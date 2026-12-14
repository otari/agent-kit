# agent-kit — notes for whoever works on this repo (people and AI agents)

agent-kit is a generator for a spec-driven, multi-agent SDLC workflow. One Orchestrator delegates to Product Owner,
Backend, Frontend, QA and (optional) Jira agents. The kit lives in its own repo; projects use it through one CLI,
`agentkit`, which turns a project's `agentkit.toml` into role cards, workflow rules, skills and runtime files for
Claude Code, Codex/AGENTS.md and OpenClaw. **It is a generator, not a runtime**: agents run inside those tools.

Built for rune.ge (Laravel, Go, Nuxt and more; Jira-based; short-lived feature branches into the release branch).

## How we work: Spec Kit
The kit is developed spec-first with GitHub Spec Kit. The rules are in `.specify/memory/constitution.md`
and override this file if the two ever disagree.
- Every feature or behaviour change starts with `/speckit-specify`. Its spec goes in `specs/<timestamp>-<name>/`
  on its own feature branch. Typo fixes and doc-only edits may skip the spec.
- Order: specify → (clarify) → a person approves the spec → plan → a person approves the plan → tasks →
  (analyze) → implement → smoke tests → docs.
- A roadmap item or a note in `docs/design/` is the input for its spec. Once a spec exists, the roadmap entry
  links to it.

## Current state (2026-12-14)
Released: **0.7.7**. **0.7.8 is built** on branch `0.7.8-openclaw-link-needs-input` (spec, plan and tasks in
`specs/20261213-191822-openclaw-link-needs-input/`); waiting for the user to review, commit, tag and push.
Next on the roadmap: macOS smoke-test fixes, then 0.7.9 (command names). The user decides what gets built: discuss
first, build only after an explicit "yes".

## Read first
- `.specify/memory/constitution.md` — the project's principles and workflow (every change starts as a spec)
- `specs/` — specs for features in progress and shipped (0.7.8: `specs/20261213-191822-openclaw-link-needs-input/`)
- `README.md` — user-facing documentation
- `CHANGELOG.md` — every release, newest first
- `docs/decisions.md` — why things are the way they are (read before changing a design)
- `docs/roadmap.md` — what's pending, parked or proposed, with the agreed shape of each
- `docs/design/` — design notes for features not built yet

## Layout
```
bin/agentkit              CLI: init | sync | doctor | setup | skills | openclaw link | version (Python 3.11+, stdlib only)
lib/agentkit_init.py      wizard + stack detection + TOML writer
lib/agentkit_setup.py     install/init Spec Kit or OpenSpec; framework version check
lib/agentkit_rules.py     project-rules readiness (missing/template/draft/ready) + draft from agentkit.toml
lib/agentkit_jira.py      Jira Cloud client (classic + scoped tokens), token help, project picker
lib/agentkit_skills.py    skill packs: load, resolve, pin
lib/agentkit_models.py    models per runtime (Claude Code aliases, OpenClaw config, Codex default)
lib/agentkit_tui.py       arrow-key radio lists / toggles (termios/msvcrt), plain fallback
lib/agentkit_openclaw.py  openclaw.json: read, link status, include + default agent edits, include-roots check
lib/agentkit_schema.py    small JSON Schema checker for the kit's workflow schemas
roles/                    role card templates ({{…}} placeholders); _jira/, _multirepo/ partials
frameworks/*.toml         Spec Kit / OpenSpec profiles: folders, files, commands per phase
workflow/                 sdlc.md (rendered), state/result JSON schemas, examples
skills/                   24 role-scoped skill packs (core.md, checklist.md, avoid.md, reference/)
adapters/                 per-runtime / Jira setup guides
templates/agentkit.toml   reference config with comments
tests/                    bash smoke tests (10 suites, incl. smoke-openclaw.sh) + mock_jira.py
```

## Conventions
- **Standard library only.** No pip dependencies; the kit must work after `git clone` + symlink.
- **Never commit for the user; never install without asking; never use sudo.** `--yes` never installs.
- **Credentials are never written to files.** Tokens are typed hidden or read from the environment.
- **Generated files are hash-locked** (`.agentkit/agentkit.lock.json`); hand edits are skipped unless `--force`.
- **Framework-specific text belongs in `frameworks/*.toml`**, not in role cards (cards use `{{sdd.*}}`).
- **Agents are told what, tools decide how**: anything that must be identical every time (messages, checks,
  file formats) is code or templates, not prompt text.
- **People hold the gates**: spec, plan and release approvals; agents never record an approval themselves.
- Tests: run all with `for t in tests/smoke*.sh; do bash "$t" || echo "FAIL $t"; done`. In tests, capture command
  output into a variable before `grep -q` (a closed pipe ends the command early).

## Releasing
1. Bump `VERSION` and `kit_version` in `templates/agentkit.toml`.
2. Add a `## x.y.z — date` entry at the top of `CHANGELOG.md`.
3. Update `README.md` (and `docs/roadmap.md` if a roadmap item shipped).
4. Run all smoke tests.
5. Commit, tag `vx.y.z`, push.
