# TypeScript standards (5+)

If the project is plain JavaScript, apply the non-type rules and add JSDoc types where they help.

## Types
- `strict: true` (and ideally `noUncheckedIndexedAccess`). Never turn strictness off to make code compile.
- No `any`. Use `unknown` for untrusted values and narrow it; use generics for reusable code.
- No non-null assertions (`!`) or `as` casts to silence errors; fix the type or narrow properly. `as const` and `satisfies` are fine.
- Model states with discriminated unions (`{ status: "loading" } | { status: "ok"; data: T } | { status: "error"; error: E }`) instead of many optional fields.
- Prefer string-literal unions or `as const` objects over `enum`.
- Exported functions have explicit parameter and return types; internals can rely on inference.
- `type` for unions/compositions, `interface` for object shapes that are extended — follow the project's existing choice.

## Boundaries
- Data from the network, storage, URL or forms is `unknown` until validated with a schema (Zod, Valibot, the framework's validator). Derive types from schemas (`z.infer`) or from the generated API client — never hand-write a type and cast to it.
- When the project has an OpenAPI contract, use a generated client/types for API calls.

## Async
- No floating promises: await, return, or handle every promise.
- Handle errors where you can act on them; show users a meaningful state, never swallow errors.
- Cancel stale requests (AbortController) when inputs change or components unmount.

## Code
- ES modules, named exports (default exports only where the framework requires them, e.g. route files).
- `const` by default; no `var`; strict equality `===`.
- Small pure functions; no hidden mutation of arguments.
- Dates: store/send ISO 8601 UTC; format with `Intl.DateTimeFormat` in the user's locale. Money as integer minor units.

## Web basics (frontend)
- **Accessibility:** semantic HTML first (`button`, `a`, `label`, landmarks); every input has a label; images have `alt`; keyboard works everywhere; visible focus; colour is never the only signal. Target WCAG 2.2 AA.
- **Performance:** lazy-load routes and heavy components; optimised images with dimensions; avoid layout shift; watch bundle size.
- **Security:** never render untrusted HTML (`innerHTML`, `v-html`, `dangerouslySetInnerHTML`, `{@html}`) without sanitising; never put secrets in client code or public env vars; tokens in httpOnly cookies rather than localStorage where the backend supports it.
- **i18n:** no hard-coded user-facing strings when the project uses translations.

## Done means
- `tsc --noEmit` (or the framework's type check), lint and tests pass with no new `any`/`@ts-ignore`.

More: `checklist.md`, `avoid.md`, `reference/types-and-validation.md`, `reference/accessibility.md`.
