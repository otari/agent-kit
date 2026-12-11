## Jira
- Work is tracked in Jira project `{{jira.project}}`, but **only the `jira` agent talks to Jira**. Never call Jira yourself.
- Put the feature's Jira key in every commit body (`Jira: RUNE-120`) so Jira links your commits and PRs. Branch names already contain it.
- If you need a decision from a person, put the question in `open_questions` in your result report; the Orchestrator has it asked in Jira.
