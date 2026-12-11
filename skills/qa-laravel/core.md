# QA for Laravel APIs

## What to test for every acceptance criterion
- The happy path (status code, JSON shape via `assertJsonPath` / `assertJsonStructure`, database state via `assertDatabaseHas`).
- Validation: each rule that the AC implies → `assertUnprocessable()` + `assertJsonValidationErrors(['field'])`.
- Authorisation: unauthenticated → 401; other user's resource → 403 (or 404 if the API hides existence); role restrictions.
- Not found and invalid state transitions (e.g. refund on a non-cancelled booking → 409/422 as the contract says).
- Side effects: `Queue::assertPushed`, `Mail::assertSent`, `Event::assertDispatched`, `Http::assertSent` — with `Queue::fake()` etc.

## How
- Feature tests in `tests/Feature/<Area>/` using `RefreshDatabase` and model factories with states.
- Reference the criterion in the test name or a comment: `it('AC-2: rejects a refund above the paid amount', ...)`.
- `Http::preventStrayRequests()` so no test reaches real external services.
- Time-dependent rules: `$this->travelTo(...)` / `Carbon::setTestNow()`.
- In multi-repo projects, also run API-level tests against the deployed preview URL when the assignment asks for it (contract test or HTTP smoke tests).

## Never
- Change application code or relax assertions to make tests pass. Report a defect instead.
- Depend on test order or on data created by another test.
