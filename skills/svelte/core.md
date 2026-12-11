# Svelte standards (Svelte 5, runes)

## Runes
- State: `let count = $state(0)`; deep state for objects/arrays is reactive; `$state.raw` for large data you replace rather than mutate.
- **Derived values: `$derived(expr)` / `$derived.by(() => …)`** — never `$effect` that sets state.
- `$effect` only for side effects that touch the outside world (DOM APIs, subscriptions, logging, non-Svelte libraries); return a cleanup function. Effects don't run during SSR.
- Props: `let { amount, currency = "GEL", onsubmit }: Props = $props();` with a `Props` type. Two-way binding only with `$bindable()` where the parent really needs it.

## Components and templates
- Events are attributes: `onclick={handler}`; component events are callback props (`onsubmit`), not `createEventDispatcher`.
- Content composition with snippets: `{#snippet row(item)}…{/snippet}` and `{@render row(item)}`; `children` is the default snippet.
- `{#each items as item (item.id)}` — always keyed.
- Never `{@html}` with untrusted content.
- Keep components small; move logic to `.svelte.ts` / `.ts` modules.

## Shared state
- Shared reactive state in `.svelte.ts` modules exporting objects/classes that use runes (e.g. `export const cart = new CartState()`). In SvelteKit, never keep per-user data in module-level state on the server — use `context` or load data.
- Stores (`writable`, `readable`) remain valid for interop and streams, but prefer runes for new state.

## Done means
- `svelte-check`, lint and tests pass; no legacy reactive syntax in new or touched components.

More: `checklist.md`, `avoid.md`, `reference/runes.md`.
