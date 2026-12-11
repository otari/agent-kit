# Angular: avoid → use instead
| Avoid | Use instead |
|---|---|
| New `NgModule`s | Standalone components, `provide*()` functions |
| `*ngIf`, `*ngFor`, `[ngSwitch]` in new templates | `@if`, `@for (…; track …)`, `@switch` |
| `@Input()` / `@Output()` decorators (v17.1+) | `input()`, `output()`, `model()` |
| Constructor injection everywhere | `inject()` |
| `subscribe()` without teardown | `toSignal`, `async` pipe, `takeUntilDestroyed()` |
| Class-based guards/resolvers/interceptors | Functional `CanActivateFn`, `ResolveFn`, `HttpInterceptorFn` |
| `ChangeDetectionStrategy.Default` | `OnPush` |
| Untyped `FormGroup` / `UntypedFormControl` | Typed reactive forms |
| `HttpClientModule` | `provideHttpClient()` |
