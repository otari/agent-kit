## Multi-repo coordination

This project spans several repositories. Specs, plans, tasks and `state.json` live **only** in the coordination repo; code lives in the backend and frontend repos.

{{repo_map}}

### Branches
For every feature, create a branch with the **same name** (`{{project.feature_branch_pattern}}`) in each repo the feature touches. Record every branch in `state.json → repos`.

### The API contract
- The contract is `{{contract.file}}` in the backend repo. Each approved version is tagged `{{contract.version_tag}}`.
- The plan gate approves a **specific contract version**. Record it in `state.json → dependencies.api-contract.version`.
- Every Frontend and QA assignment names the exact contract version and the API base URL. Never "the latest".

### Gate `api-ready` (backend → frontend)
Before the Frontend agent may **integrate** against the real API, all of these must be true, and you must have checked each one yourself (never on a worker's word, never on a channel message alone):
1. The contract version from the plan is tagged and unchanged.
2. The backend feature branch has green checks (tests, lint, static analysis).
3. The backend is deployed: the deploy run for that branch succeeded, and `GET <base URL>{{contract.version_endpoint}}` reports the expected commit and contract version.
   Preview base URL pattern: `{{contract.preview_url}}` (`{id}` = feature id).
4. The contract test against the **deployed** URL passed: `{{contract.test_command}}`.
5. Backend QA passed the API-level acceptance criteria, if QA covers them.

Record the result in `state.json → dependencies.api-ready` with `contract_version`, `backend_commit`, `environment`, the evidence (run ids or links) and the time. A deploy event, webhook or chat message only **triggers** your check; it is not evidence.

### When the Frontend agent starts: `{{contract.frontend_start}}`
- `after-deploy`: assign frontend implementation tasks only after `api-ready` has passed.
- `mock-first`: assign frontend tasks as soon as the plan gate passes. The Frontend agent works against a mock generated from the contract (`{{contract.mock_command}}`). After `api-ready`, send a follow-up assignment to switch to the real base URL, then run end-to-end QA.

### Contract change requests
If the Frontend (or QA) agent returns `needs_change` for the API:
1. Move the feature back to `plan` for the contract part only (re-approval if `plan` is a human gate).
2. Assign the change to Backend. The result is a **new** contract version.
3. Set `dependencies.api-ready.passed = false` until the new version passes the gate again.
4. Re-assign the frontend work with the new contract version.

### Release order
Open one PR per repo. A human merges **backend first** (its API changes must be additive or behind a feature flag), then frontend, once frontend has been tested against the deployed backend.
