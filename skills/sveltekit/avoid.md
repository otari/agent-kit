# SvelteKit: avoid → use instead
| Avoid | Use instead |
|---|---|
| `throw error(404)` / `throw redirect()` (SvelteKit 1 style) | `error(404)` / `redirect(303, …)` — they throw themselves in v2 |
| Fetching page data in `onMount` | `load` functions |
| Global `fetch` inside `load` | The `fetch` argument of `load` |
| Secrets in `+page.ts` or `$env/*/public` | `+page.server.ts` and `$env/*/private` |
| `$app/stores` (`$page`) in new code on 2.12+ | `$app/state` (`page`) |
| JS-only form submission with `fetch` | Form actions + `use:enhance` |
| Module-level `let user` on the server | `event.locals` |
