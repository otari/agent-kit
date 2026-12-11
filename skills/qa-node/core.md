# QA for Node.js APIs
- API tests with the project's runner (Vitest, Jest or `node:test`) + `supertest` (or `fetch` against a started server).
- Per AC: success, validation errors, 401/403, not found, conflicting state; assert status and parsed JSON.
- Mock outbound HTTP with `nock`/`msw` (node) or the framework's testing module; a real test database for integration tests.
- Test names contain the AC id; no shared mutable state between tests; no arbitrary timeouts.
- Never change application code to make tests pass — file a defect.
