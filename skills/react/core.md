# React standards (18/19)

## Components
- Function components only; one component per file for anything non-trivial; PascalCase names.
- Components are pure: same props/state → same output; no side effects during render.
- Props are typed; keep them small and specific. Pass callbacks, not setters, across component boundaries.
- Lists have stable `key`s from the data (ids), never array indexes for reorderable/filterable lists.
- In React 19, `ref` is a normal prop for function components; `forwardRef` is not needed in new code.

## Hooks
- Follow the Rules of Hooks (top level only, only in components/custom hooks); keep `eslint-plugin-react-hooks` errors at zero, including exhaustive deps.
- Extract reusable logic into custom hooks named `useX`.

## State
- Keep state minimal; **derive** values during render instead of copying props into state or syncing with effects.
- State lives in the lowest common owner; lift it only when siblings need it. Use context for app-wide concerns (theme, auth, locale), not as a general store.
- Complex local state → `useReducer`. App-wide client state → the project's store (Zustand, Redux Toolkit…) only when context is not enough.
- **Server data is not client state:** fetch with the project's data layer (TanStack Query, SWR, RTK Query, or framework loaders/Server Components) — with caching, deduplication and loading/error states — not with hand-written `useEffect` + `useState`.

## Effects
- Effects are only for synchronising with something outside React (subscriptions, DOM APIs, non-React widgets). If there's no external system, you don't need an effect.
- Every effect that subscribes or starts work cleans up (return a cleanup; abort fetches).
- Don't chain effects that set state to trigger other effects; compute in render or in the event handler.

## Events and forms
- Do work in event handlers, not in effects reacting to state changes.
- Forms: controlled inputs or the project's form library (React Hook Form + schema resolver); validate with the same schema as the API where possible. In React 19 `useActionState` / form actions are available — use them where the project does.
- Optimistic UI only with rollback on error (`useOptimistic` in React 19 or the data library's mechanism).

## Performance
- Measure before memoising. `memo`/`useMemo`/`useCallback` only for proven costs or stable identities required by dependencies (the React Compiler, if enabled, handles most of this).
- Code-split routes and heavy components with `lazy` + `Suspense`.

## Accessibility
- Semantic elements; `eslint-plugin-jsx-a11y` clean; labels for inputs; focus management for dialogs.

## Done means
- Type check, lint (hooks + a11y rules), and tests pass; no new effects that only sync state.

More: `checklist.md`, `avoid.md`, `reference/state-and-effects.md`.
