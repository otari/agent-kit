# Laravel: avoid → use instead
| Avoid (old / risky) | Use instead |
|---|---|
| Creating `app/Http/Kernel.php` / `app/Console/Kernel.php` (Laravel 10 and older) | `bootstrap/app.php` (`->withMiddleware()`, `->withExceptions()`), `routes/console.php` for schedules |
| `protected $casts = [...]` in new models | `protected function casts(): array` |
| `$request->all()` into `create()` / `update()` | Form Request + `$request->validated()` |
| `validate()` calls scattered in controllers | Form Request classes |
| Returning models / arrays as JSON | API Resources |
| `env('X')` in app code | `config('x')` |
| Lazy loading in loops | `with()` / `load()` / `withCount()` |
| Facades deep inside domain classes | Constructor injection of the underlying contract |
| `Model::unguard()` | `$fillable` |
| Fat controllers / models with business logic | Action classes or services |
| `sleep()` / long work in requests | Queued jobs |
