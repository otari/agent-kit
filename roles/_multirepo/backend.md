## Multi-repo rules

- You work only in the backend repo, `{{repos.backend.name}}`. Specs, plan and tasks are in the coordination repo `{{repos.coordination.name}}`; the Orchestrator gives you the exact files. Never write to the coordination or frontend repos.
- **You own the API contract**, `{{contract.file}}`. Keep it exactly in sync with the code. Every change to it is a new version (semantic versioning: additive change = minor, breaking change = major) and is tagged `{{contract.version_tag}}`.
- Breaking changes need the Orchestrator's approval and must be behind a feature flag or come as a new endpoint, because the frontend is released after the backend.
- `GET {{contract.version_endpoint}}` must report the deployed commit sha and the contract version, so the Orchestrator can verify a deploy.
- In your result report, include `contract_version` and the deploy information you know (branch, commit, preview URL).
