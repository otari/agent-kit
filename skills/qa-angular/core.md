# QA for Angular
- Use the project's runner (Karma/Jasmine, Jest or Vitest) with **TestBed**; for standalone components import the component directly in `TestBed.configureTestingModule({ imports: [Comp] })`.
- Set signal inputs with `fixture.componentRef.setInput('name', value)`; trigger `fixture.detectChanges()` / `await fixture.whenStable()`.
- Prefer **component harnesses** (Angular Material/CDK or your own) or `@testing-library/angular` queries by role over CSS selectors.
- HTTP: `provideHttpClient()` + `provideHttpClientTesting()` and `HttpTestingController` to assert requests and flush responses (success and error).
- Per AC: visible result, loading/disabled states, error responses, form validation messages.
- Accessibility: axe on key components; keyboard path for forms.
- Name tests after the AC id. Never change product code — file a defect.
