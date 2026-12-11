# End-to-end tests with Playwright

## Locators and assertions
- Locate like a user: `page.getByRole('button', { name: 'Request refund' })`, `getByLabel`, `getByText`; `getByTestId` only when nothing user-visible fits.
- **Web-first assertions** that wait automatically: `await expect(locator).toBeVisible()`, `toHaveText`, `toHaveURL`. Never `page.waitForTimeout()` and never manual sleeps.
- One user journey per test; each test is independent and creates its own data (via API calls in `beforeEach`/fixtures, not via the UI).

## Structure
- Tests in the QA tests folder named in your role card, one file per feature/AC group; test titles contain the AC id (`test('AC-1 customer requests a refund', ...)`).
- Page objects or fixtures for repeated flows; authentication via `storageState` created once in a setup project.
- Base URL from config/env (`use.baseURL`), never hard-coded — in multi-repo projects this is the preview URL from the assignment.

## Network
- Prefer real backends for e2e; use `page.route()` only to simulate failures (500, timeouts) that the AC requires.
- Assert API side effects through the API or UI, not by peeking into the database.

## Reliability and evidence
- `trace: 'on-first-retry'`, screenshots/videos on failure; `retries` only in CI and never to hide flakiness — a flaky test is a defect to report.
- Accessibility: `@axe-core/playwright` scan on key pages for each feature.
- SSR/SEO checks where relevant: `await page.request.get(url)` and assert server HTML contains the content and meta tags.
- Run in CI headless across the browsers the project supports.

## Never
- Change product code or loosen assertions to get green; file a defect with the trace attached.
