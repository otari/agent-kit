## Multi-repo rules

- You work only in the frontend repo, `{{repos.frontend.name}}`. Specs, plan and tasks are in the coordination repo `{{repos.coordination.name}}`; the Orchestrator gives you the exact files. Never write to the coordination or backend repos.
- Build **only against the contract version named in your assignment** (`{{contract.file}}` in the backend repo, tag `{{contract.version_tag}}`). If your assignment names no version, return `blocked`.
- Use the API base URL from your assignment. Never hard-code a preview URL; take it from configuration.
- If the assignment says you are working **before** the API is deployed, work against the mock (`{{contract.mock_command}}`). When the Orchestrator switches you to the real base URL, rerun your checks against it.
- If the API does not offer what the UI needs, do not work around it. Return `needs_change` with a **contract change request**: endpoint, field, and why.
- In your result report, include the `contract_version` you built against.
