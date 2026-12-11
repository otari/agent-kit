# SvelteKit standards (SvelteKit 2)

## Loading data
- `+page.server.ts` / `+layout.server.ts` `load` for anything using secrets, the database, or private APIs (runs only on the server).
- `+page.ts` universal `load` only for public data that can be fetched from the browser too.
- Use the `fetch` passed to `load` (it forwards cookies, works during SSR and avoids double requests).
- Return plain serialisable data; throw `error(404, "…")` / `redirect(303, "/login")` from `@sveltejs/kit` (in SvelteKit 2 they throw by themselves — call them, don't `throw` them).
- Use `depends()` / `invalidate()` / `invalidateAll()` to re-run loads after changes.

## Mutations
- Form actions in `+page.server.ts` (`export const actions = { default: async ({ request, locals }) => … }`): validate `formData` with a schema, check `locals.user` / permissions, return `fail(400, { errors, values })` on invalid input.
- Progressive enhancement with `use:enhance` on `<form method="POST">`; forms must work without JavaScript.
- `+server.ts` endpoints for JSON APIs, webhooks and non-form clients; validate and authorise there too.

## Hooks and auth
- `src/hooks.server.ts` `handle` for sessions/auth: resolve the user once and put it on `event.locals` (typed in `src/app.d.ts`).
- Protect routes in server `load`/actions (or a group layout's server load), not only in the UI.

## Environment
- Secrets via `$env/static/private` or `$env/dynamic/private` (server-only modules); browser values only via `$env/static/public` (`PUBLIC_` prefix).
- Server-only code in `$lib/server/` — SvelteKit prevents importing it into client code.

## SSR safety
- No browser APIs at module level or during SSR; use `onMount`/`$effect`, or `browser` from `$app/environment`.
- No per-user data in module-level variables on the server (shared between requests).
- Page state/navigation: `$app/state` (SvelteKit 2.12+) in new code, `$app/stores` in older projects.

## SEO and performance
- `<svelte:head>` with title, description, canonical and JSON-LD on public pages; prerender static pages (`export const prerender = true`).
- Pick the adapter that matches the deployment (`adapter-node`, `adapter-static`, platform adapters).

## Done means
- `svelte-kit sync && svelte-check`, lint and tests pass; forms work without JS; secrets only in server modules.

More: `checklist.md`, `avoid.md`, `reference/load-and-actions.md`.
