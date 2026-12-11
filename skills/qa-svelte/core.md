# QA for Svelte / SvelteKit
- Component tests with **Vitest** + `@testing-library/svelte` (browser-like environment); query by role/label, use user-event.
- **SvelteKit:** unit-test `load` functions and form `actions` directly (call them with a fake `event`: `params`, `locals`, `request` with `FormData`); assert returned data, `fail()` payloads and redirects.
- E2E: forms must also work **without JavaScript** (progressive enhancement) — run the key form flow with JS disabled in Playwright.
- Per AC: visible result, validation errors returned by actions, unauthorised redirect, error page.
- Name tests after the AC id. Never change product code — file a defect.
