# Svelte: avoid → use instead
| Avoid (Svelte 3/4 syntax) | Use instead (Svelte 5) |
|---|---|
| `export let amount` | `let { amount } = $props()` |
| `$: total = a + b` | `const total = $derived(a + b)` |
| `$: { sideEffect() }` | `$effect(() => { … })` |
| `on:click={…}` | `onclick={…}` |
| `createEventDispatcher` | Callback props (`onsubmit`) |
| `<slot />` / named slots | `{@render children()}` / snippets |
| `$$props`, `$$restProps` | `let { a, ...rest } = $props()` |
| Writable stores for component-local state | `$state` |
