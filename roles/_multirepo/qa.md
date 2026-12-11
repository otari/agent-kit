## Multi-repo rules

- Your tests live in `{{roles.qa.tests_path}}` in the `{{roles.qa.repo}}` repo. Specs and acceptance criteria are in the coordination repo `{{repos.coordination.name}}`.
- Test against the environments named in your assignment: the backend preview URL (`{{contract.preview_url}}`) and the frontend build or preview. Record in `qa-report.md` which contract version, backend commit and frontend commit you tested.
- API-level criteria can be checked as soon as the backend is deployed. End-to-end criteria are checked only after the frontend has switched to the real API.
- A defect caused by a mismatch between the contract and the deployed API is a **backend** defect. A defect where the UI uses the API differently from the contract is a **frontend** defect.
