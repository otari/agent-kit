# Angular standards (17+)

Base: the official Angular style guide. Use the Angular CLI (`ng generate`) to create code.

## Components
- **Standalone components** (the default since v19; explicit `standalone: true` before) — no new NgModules.
- `changeDetection: ChangeDetectionStrategy.OnPush` for every component.
- Signal-based APIs: `input()` / `input.required()`, `output()`, `model()` for two-way binding, `viewChild()` / `contentChild()` queries (v17.1+ / v17.2+). Use decorators (`@Input`, `@Output`) only where the project's Angular version lacks the signal API.
- Dependencies via `inject()` in field initialisers.
- Smart (container) components talk to services; presentational components only take inputs and emit outputs.

## State with signals
- Component state in `signal()`; derived values in `computed()`; `effect()` only for side effects (logging, syncing with non-Angular APIs) — never to set other signals.
- Bridge RxJS and signals with `toSignal()` / `toObservable()` (`@angular/core/rxjs-interop`).
- Shared state in injectable services (`providedIn: 'root'`) exposing read-only signals (`asReadonly()`), or the project's store (NgRx SignalStore / NgRx).

## Templates
- Built-in control flow: `@if`, `@for (item of items; track item.id)` (track is required), `@switch`, `@empty`.
- `@defer` blocks for heavy, below-the-fold or rarely used parts.
- No function calls with heavy work in templates; use `computed` signals or pure pipes.
- Never bypass sanitisation (`bypassSecurityTrust*`) for untrusted content.

## HTTP and RxJS
- `provideHttpClient(withInterceptors([...]))` with functional interceptors for auth, errors, and base URLs.
- Typed responses (`http.get<EventDto>(…)`) plus runtime validation where data is untrusted; services own HTTP calls, components don't.
- Subscriptions are cleaned up: prefer `toSignal`, the `async` pipe, or `takeUntilDestroyed()` — never manual subscribe without teardown.
- Flatten with the right operator (`switchMap` for search/navigation, `concatMap` for ordered writes, `exhaustMap` for submit buttons).

## Forms
- Typed reactive forms (`FormBuilder.nonNullable`, `FormGroup<{…}>`); validators mirror the API rules; show errors accessibly.

## Routing
- Lazy-load feature routes (`loadComponent` / `loadChildren`); functional guards and resolvers (`CanActivateFn`); `withComponentInputBinding()` to receive route params as inputs.

## SSR (when used)
- With `@angular/ssr`: no direct `window`/`document` access (use `inject(DOCUMENT)`, `isPlatformBrowser`, `afterNextRender`); hydration enabled via `provideClientHydration()`.

## Done means
- `ng build`, `ng lint` and `ng test` pass; components are standalone + OnPush; no unmanaged subscriptions.

More: `checklist.md`, `avoid.md`, `reference/signals-and-control-flow.md`.
