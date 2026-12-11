# TypeScript review checklist
- [ ] No new `any`, `@ts-ignore`, `@ts-expect-error` without a linked reason, or non-null `!`
- [ ] External data validated with a schema before use; types derived from schema or generated client
- [ ] UI/async states modelled explicitly (loading / empty / error / success)
- [ ] No floating promises; stale requests cancelled
- [ ] Exported functions have explicit types
- [ ] No untrusted HTML rendered unsanitised; no secrets in client code
- [ ] Accessible: semantic elements, labels, alt text, keyboard + focus
- [ ] User-facing text goes through i18n when the project uses it
- [ ] Type check, lint, tests clean
