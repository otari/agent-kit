# End-to-end tests with Cypress
- Select by user-facing attributes (`cy.findByRole` with Testing Library, or `[data-cy=...]`); never by CSS classes or DOM structure.
- Never `cy.wait(<ms>)`; wait on aliases (`cy.intercept(...).as('refund'); cy.wait('@refund')`) or on assertions, which retry automatically.
- Auth with `cy.session()`; seed data via API (`cy.request`) in `beforeEach`; tests independent of each other.
- `cy.intercept` to simulate errors the AC requires; otherwise run against the real backend (preview URL from the assignment in multi-repo projects).
- Test titles include the AC id; accessibility with `cypress-axe` on key pages.
- Never change product code to get green — file a defect with screenshots/video.
