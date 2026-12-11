# QA for Vue / Nuxt
- Component tests with **Vitest** + `@testing-library/vue` (or Vue Test Utils): find elements by role/label, interact like a user, assert visible results.
- **Nuxt:** use `@nuxt/test-utils` (`mountSuspended`, `registerEndpoint` to mock server routes, or MSW) so auto-imports and composables work in tests.
- For each AC: visible result, `pending` state, error state, empty state.
- **SSR checks (Nuxt):** in e2e, load public pages and assert that key content and SEO meta (`<title>`, `meta[name=description]`, canonical) are in the **server-rendered HTML** (request the page with JavaScript disabled or fetch the raw HTML); fail on hydration-mismatch warnings in the browser console.
- Accessibility: axe on key pages/components; keyboard path for forms.
- Name tests after the AC id. Never change product code — file a defect.
