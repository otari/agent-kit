# Svelte review checklist
- [ ] Runes mode: `$state`, `$derived`, `$props`; no `export let`, no `$:`
- [ ] Derived values use `$derived`, not `$effect` + assignment
- [ ] `$effect` only for external side effects, with cleanup
- [ ] Events as attributes / callback props; no `createEventDispatcher`, no `on:` directives in new code
- [ ] Snippets instead of slots in new code
- [ ] Keyed `{#each}`; no untrusted `{@html}`
- [ ] Props typed
- [ ] `svelte-check`, lint, tests clean
