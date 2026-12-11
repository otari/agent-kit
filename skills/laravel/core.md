# Laravel standards (11+)

## Structure (Laravel 11+ skeleton)
- Middleware, exception handling and routing are configured in `bootstrap/app.php`; there is no `app/Http/Kernel.php` or `app/Console/Kernel.php` in the slim skeleton. Do not recreate them.
- Scheduled tasks go in `routes/console.php` (`Schedule::command(...)`).
- API routes live in `routes/api.php` (added by `php artisan install:api`).
- Generate classes with `php artisan make:*` so they land in the conventional place.

## HTTP layer
- **Controllers stay thin:** validate → authorise → call one action/service → return a response. No business logic, no queries beyond simple lookups.
- **Validation:** a Form Request for every write endpoint (`php artisan make:request`). Use `$request->validated()` — never `$request->all()` — when creating or updating models.
- **Authorisation:** policies for model actions (`$this->authorize()` / `Gate::authorize()` / `can` middleware). Never check permissions with ad-hoc `if` statements in controllers.
- **Responses:** API Resources (`JsonResource`, `ResourceCollection`) for every JSON response; never return Eloquent models directly. Paginate lists (`->paginate()` / `cursorPaginate()`).
- Route model binding instead of manual `findOrFail` in controllers; scoped bindings for nested resources.

## Domain logic
- Put business logic in action classes or services (`app/Actions/RefundBooking.php` with one `handle()` / `__invoke()`), injected via the container.
- Wrap multi-step writes in `DB::transaction()`.
- Dispatch domain events / jobs for side effects (mail, notifications, external calls) instead of doing them inline.

## Eloquent
- **No N+1:** eager-load relations (`with()`, `load()`, `withCount()`). Enable `Model::shouldBeStrict(! app()->isProduction())` (or at least `preventLazyLoading`) in `AppServiceProvider` if the project allows it.
- Define `$fillable` (or guard deliberately); never `Model::unguard()` in application code.
- Casts in the `casts()` method, including enum casts and `'encrypted'` for sensitive columns.
- Query scopes for reusable conditions; select only needed columns on large tables; `chunkById()` / `lazyById()` for batch work.
- Migrations: one change per migration, always reversible (`down()`), foreign keys with explicit `onDelete` behaviour, indexes for columns you filter or join on.

## Configuration
- `env()` is called **only** inside `config/*.php`. Everywhere else use `config('...')` (config caching breaks `env()` calls elsewhere).
- New settings go into a config file with a sensible default and a key in `.env.example`.

## Queues and jobs
- Jobs are idempotent (safe to run twice), small, and receive IDs or models (serialised by key), not large payloads.
- Set `$tries`, `$backoff`, and `$timeout`; implement `failed()` for cleanup/alerting; use `ShouldBeUnique` where duplicates are harmful.
- Wrap job dispatch after DB writes with `afterCommit()` (or `->afterCommit()` on dispatch) so jobs never see uncommitted data.

## Testing
- Feature tests for every endpoint (status, JSON shape, authorisation, validation errors) with `RefreshDatabase` and model factories.
- Fake external effects: `Http::fake()`, `Queue::fake()`, `Mail::fake()`, `Event::fake()`, `Storage::fake()`.
- Use the project's runner (Pest or PHPUnit) and its existing style.

## Done means
- `php artisan test`, Larastan and Pint are clean.
- New endpoints have a Form Request, a policy check, a Resource and feature tests.

More: `checklist.md`, `avoid.md`, `reference/eloquent.md`, `reference/api.md`, `reference/queues.md`, `reference/security.md`, `reference/testing.md`.
