# SvelteKit review checklist
- [ ] Secret/DB/private-API data loaded in `*.server.ts` only; `load` uses the provided `fetch`
- [ ] Actions validate input, check `locals.user`/permissions, return `fail()` with errors
- [ ] Forms work without JS (`method="POST"` + `use:enhance`)
- [ ] Route protection in server load/actions, not just UI
- [ ] Private env only via `$env/*/private` in server modules; `$lib/server` for server-only code
- [ ] No browser APIs or per-user module state during SSR
- [ ] `<svelte:head>` meta for public pages; prerender where possible
- [ ] `svelte-check`, lint, tests clean
