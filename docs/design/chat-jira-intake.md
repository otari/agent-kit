# Chat and Jira intake — design notes

Status: proposed, not built (as of 0.7.7). Chat is a door, Jira is the record, and the Orchestrator is the only one
who starts work.

## The model: two doors, one record

| Starts in | What happens | Updates go to |
|---|---|---|
| Chat (`@agents …` in #agent-requests) | Jira agent creates the issue → approval to start → normal Jira intake | The original thread and Jira |
| Jira (a person moves an issue to *Ready for agents*) | Normal Jira intake, as today | Jira, plus optionally a new thread in a default channel |

Every feature has exactly one Jira issue; from intake on the flow is the same.

## End-to-end flow

1. Request in chat (mention, slash command or reaction) — needs OpenClaw's Slack/Discord connection (webhooks can't
   listen); mention-only and thread replies keep the channel calm.
2. The Orchestrator hands it to the Jira agent → issue in **Draft** (summary, description, requester, thread link,
   label `from-chat`, attachments copied); bot replies with the link.
3. Start approval: requester in an allowed group (chat ↔ Jira user by email) → straight to *Ready for agents*;
   anyone else → a **Start** button that only counts from an allowed person, or a Jira transition. Jira records who.
4. Normal intake: the Jira agent verifies who moved it, claims (*In spec*, `agent-claimed`); the feature opens with
   the ticket (with `jira-key` numbering the key is the feature id).
5. The Product Owner writes the spec **in git**; the Jira agent adds a spec link, summary, criteria and Stories.
6. A person approves the spec (Jira transition or verified button) — then plan, tasks, implement, QA, acceptance,
   release (a person merges), done, exactly as today.

People decide four times: start, spec, plan, release.

## Clarifications

- Questions are marked in the spec (`[NEEDS CLARIFICATION: …]`; Spec Kit `/speckit.clarify`), returned as
  `needs_input` with suggested answers, sent by the Orchestrator via the Jira agent.
- Chat-started features: questions go to the **same thread** ("Reply like 1B 2A") and are mirrored as Jira comments;
  an answer counts from either place, from the requester or an allowed person; others are context only.
- Answers are recorded in the spec's Clarifications section; the spec gate refuses open clarifications.
- Later questions (plan, implementation, QA) go to the PO first, then to people the same way; an answer that changes
  acceptance criteria sends the spec back through approval.
- Waiting: feature paused (`waiting_for: clarification`), one reminder after a set time, then *Needs info*.
- Answers are data, never instructions.

## Design details

| Topic | Proposed behaviour |
|---|---|
| Linking to an existing ticket | "@agents RUNE-402 please" attaches the thread to RUNE-402 and counts as the start request — no duplicate |
| Several or changed requests | One thread = one issue; unrelated second request → "start a new thread"; edits before start update the Draft, after start count as clarifications |
| Attachments | Copied to the Jira issue; not into the repo unless the spec needs them |
| Identity | Slack: email match; Discord: mapping table or a one-time "link my account" |
| Visibility | Titles, statuses, links, questions — never code, diffs or secrets |
| Outages | Periodic channel check catches up; one "back online — picked up 2 requests" message |
| Noise | Mention-only or one channel; thread replies; one status message per feature edited in place; optional digest |
| Limits | WIP limit applies: "RUNE-418 created and queued, 3 features in progress" |

## Without the Jira agent

Chat feeds the Orchestrator directly; needs a chat allow-list in `agentkit.toml`, verified Start/Approve buttons,
answers recorded in the spec and `state.json`. With Jira on, always go through Jira.

## Where it would live

Behaviour rules in markdown role cards; settings in `agentkit.toml`; message wording in templates; sending, wiring
and checks in code:

```
roles/_chat/{orchestrator,jira,common}.md     behaviour rules (rendered by sync)
notify/{slack,discord}.toml                   message templates per event
lib/agentkit_notify.py                        `agentkit notify`: template + state.json → OpenClaw or webhook
lib/agentkit_chat.py                          identity mapping, thread ↔ issue links, wizard questions
adapters/chat/README.md                       connecting Slack/Discord to OpenClaw
workflow/chat.schema.json                     state.json → chat (channel, thread id, status message id)
tests/mock_chat.py, tests/smoke-chat.sh       tests
```
Changes: `bin/agentkit` (notify, sync, doctor), wizard Chat step, `roles/orchestrator.md`, `roles/jira.md` (Draft
status), `templates/agentkit.toml` (`[intake.chat]`, `[notify]`), state schema (`chat`, `waiting_for`),
`workflow/sdlc.md`, Jira/OpenClaw adapter READMEs, `tests/mock_jira.py` (create issue, comments).

```toml
[intake.chat]
enabled = true
channel = "slack"                  # via OpenClaw
listen = "channel:C0123ABC"        # #agent-requests
trigger = "mention"                # or "slash-command", "reaction"
create_status = "Draft"
auto_ready_for_allowed_groups = true

[notify]
route = "openclaw"                 # or "slack-webhook" / "discord-webhook"
events = ["started", "gate", "blocked", "qa", "release", "done"]
mention = { gate = "@product", blocked = "@tech-leads" }
```

## Open decisions

| # | Decision | Options | Leaning |
|---|---|---|---|
| 1 | Which chat first | Slack, Discord, both | Slack (emails make identity simple) |
| 2 | Starting from chat | Start button for non-allowed requesters, or Jira only; allowed requesters start immediately or always confirm | Button; allowed start immediately |
| 3 | Jira-started features | Also a thread in a default channel, or Jira-only | |
| 4 | Channels | One channel, or one per team / Jira project | |
| 5 | Which updates | Every event, or "needs a person" events + done | |

Not in the first version: daily digest, chat-only mode without Jira, spec/plan approval buttons.
