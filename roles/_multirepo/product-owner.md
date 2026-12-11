## Multi-repo rules

- Write specs only in the coordination repo, `{{repos.coordination.name}}`. Never write to the backend or frontend repos.
- For acceptance, the QA report names the backend and frontend commits that were tested. Accept only if those are the commits in the open PRs.
