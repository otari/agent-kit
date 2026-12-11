# Jira setup for the agent team

What `agentkit` cannot do for you: the Jira-side configuration. Do these once per Jira project;
`agentkit doctor` then checks the result (with `JIRA_EMAIL` + `JIRA_API_TOKEN` set, it checks live).

## 1. Service account
- Create a dedicated Jira user for the agents (e.g. `agents@yourcompany`), with access to the project only.
- Permissions it needs: browse, create issues, edit issues, transition issues, add comments, link issues, manage versions (for fix versions).
- It must **not** be allowed to make the human-gate transitions (see 3). Restrict those transitions to your groups.
- Create an API token for it, signed in **as the service account**:
  1. Open https://id.atlassian.com/manage-profile/security/api-tokens (profile picture → Account settings →
     Security → Create and manage API tokens).
  2. **Create API token** (or **Create API token with scopes**, with Jira read and write scopes).
  3. Name it (e.g. `agent-kit (rune)`) and pick an expiry — at most 365 days. Put the date in your calendar.
  4. Copy it immediately (it's shown once) into a password manager.
  Agents and `agentkit doctor` read it from the environment (`JIRA_EMAIL`, `JIRA_API_TOKEN`), never from files.
  agentkit handles classic and scoped tokens (scoped ones go through `api.atlassian.com` with the site's cloud id).
  Jira Server / Data Center: use a personal access token (profile → Personal access tokens).

## 2. How agents reach Jira (`jira.access`)
- `atlassian-mcp` (recommended): Atlassian's remote MCP server, connected to the runtime the Jira agent runs on
  (OpenClaw, or Claude Code via `.mcp.json` / `claude mcp add`). Sign in with the service account.
- `rest-api`: the Jira Cloud REST API v3 with the service account's email + token.
- `acli`: Atlassian's command-line tool, logged in as the service account.

## 3. Workflow statuses
Add these to the project's workflow (names must match `[jira.statuses]` in `agentkit.toml`):

| Status | Set by | Meaning |
|---|---|---|
| Ready for agents | people (`allowed_groups`) | intake: the agent team may pick this up |
| Needs info | Jira agent | intake check failed; reporter must add details |
| In spec | Jira agent | claimed; Product Owner writes the spec |
| Spec review | Jira agent | waiting for human approval of the spec |
| Spec approved | **people only** | human gate `spec` |
| In planning / Plan review | Jira agent | plan being written / waiting for approval |
| Plan approved | **people only** | human gate `plan` |
| In development · In QA · Acceptance | Jira agent | phases |
| Ready for release | Jira agent | PR(s) open, waiting for the human merge |
| Released | **people only** (or your release automation) | human gate `release` |

Use transition conditions ("user is in group") so that only your groups can make the "people only" transitions,
and only the allowed groups can move an issue to *Ready for agents*.

## 4. Intake event (push)
Jira Automation rule:
- **Trigger:** Issue transitioned → to *Ready for agents* (project = your project).
- **Action:** Send web request → `POST` to the orchestrator's webhook URL (your OpenClaw gateway's webhook
  endpoint, or a small relay that posts into the orchestrator's channel).
  - Header: `X-Agentkit-Token: <secret>` (store the secret in Jira automation secrets).
  - Body: `{"event": "jira.intake", "key": "{{issue.key}}", "by": "{{initiator.accountId}}", "at": "{{now}}"}`
Add similar rules for the approval transitions (*Spec approved*, *Plan approved*, *Released*) with
`"event": "jira.transition"` and the target status, so gates are picked up immediately.

The orchestrator treats every event as a **trigger only**: the Jira agent re-reads the issue and its
history from the API before anything happens, so a forged or stale webhook cannot start or approve work.

## 5. Safety-net check (poll)
Webhooks can be lost. Run the intake JQL every `jira.poll_minutes` minutes (an OpenClaw scheduled task or cron
that wakes the orchestrator); anything found that is not yet claimed is handled like a webhook:
```
project = RUNE AND status = "Ready for agents" AND (labels IS EMPTY OR labels != agent-claimed) ORDER BY priority DESC, created ASC
```

## 6. Development panel
With the GitHub (or GitLab/Bitbucket) for Jira integration, branches, commits and PRs that contain the issue key
appear on the issue. Keep `{jira_key}` in `project.feature_branch_pattern` and `Jira: <key>` in commit bodies.
