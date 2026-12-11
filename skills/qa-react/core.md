# QA for React / Next.js
- Component tests with Vitest/Jest + **React Testing Library**: query like a user (`getByRole`, `getByLabelText`, `findByText`), interact with `@testing-library/user-event`, never assert on implementation details or internal state.
- Mock the API at the network level with **MSW**, using the contract's response shapes (generated types/fixtures).
- For each AC: the visible result, loading state, error state (API 4xx/5xx), and empty state.
- Accessibility: `jest-axe`/`vitest-axe` on key components; keyboard-only interaction for forms and dialogs.
- **Next.js:** async Server Components are not supported by component test tools — cover them with end-to-end tests (Playwright/Cypress); test Client Components and Server Action results in isolation.
- Name tests after the AC (`test("AC-1 shows the refund as pending after submit", ...)`).
- Never change product code to make tests pass — file a defect.
