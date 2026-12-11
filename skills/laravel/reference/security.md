# Laravel security
- **Mass assignment:** `$fillable` + `validated()`; never fill from `all()`.
- **Authorisation:** every route that touches user data checks a policy, including reads; test the 403 path.
- **IDOR:** route model binding with scoping (`->scopeBindings()`) for nested resources so users cannot reach other users' records.
- **Rate limiting:** `RateLimiter::for(...)` in `AppServiceProvider` + `throttle:` middleware on auth, payment and public write endpoints.
- **Raw SQL:** `DB::raw`, `whereRaw`, `orderByRaw` only with bindings (`whereRaw('x = ?', [$v])`); never interpolate input.
- **Secrets:** in `.env` → `config/*.php`; `encrypted` casts for sensitive columns; never log tokens, card data or passwords.
- **Files:** `Storage` with validated MIME types and size; private disks for user documents; signed URLs (`temporaryUrl`) for downloads.
- **Webhooks:** verify signatures before processing; process asynchronously and idempotently.
- **Dependencies:** `composer audit` in CI.
