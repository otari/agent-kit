# Laravel review checklist
**HTTP**
- [ ] Write endpoints use a Form Request; models are filled from `validated()` only
- [ ] Every action is authorised by a policy / gate (incl. index/show where data is user-scoped)
- [ ] JSON responses go through API Resources; lists are paginated
- [ ] Controller has no business logic and no complex queries

**Data**
- [ ] No N+1: relations used in loops/resources are eager-loaded (check Resources too)
- [ ] Multi-step writes are inside `DB::transaction()`
- [ ] Migrations are reversible, add indexes for new filter/join columns, define FK behaviour
- [ ] Money stored as integers in minor units; dates stored in UTC

**Config & jobs**
- [ ] No `env()` outside `config/`; new keys added to `.env.example`
- [ ] Jobs are idempotent, have tries/backoff/timeout, dispatched after commit
- [ ] Side effects (mail, HTTP, notifications) are queued, not inline in the request

**Tests**
- [ ] Feature tests cover success, validation failure, unauthorised (403) and not found (404)
- [ ] External services are faked; no real HTTP calls in tests
- [ ] `php artisan test`, Larastan, Pint clean
