# Nuxt standards (Nuxt 3 / 4)

Nuxt 4 uses the `app/` directory as `srcDir` (pages, components, composables live under `app/`); Nuxt 3 projects keep them at the root unless configured. Follow the structure the project already has.

## SSR and hydration
- Code in `setup` runs on the **server and the client**. Never touch `window`, `document`, `localStorage` or other browser APIs at setup/module level: use `onMounted`, `<ClientOnly>`, or guard with `import.meta.client`.
- Rendered output must be identical on server and client: no `Date.now()`, `Math.random()`, locale-dependent formatting without a fixed locale/time zone, or user-agent checks in the initial render. Hydration mismatch warnings are bugs.
- Shared state that must survive SSR → `useState('key', () => init)` or Pinia — never module-level `ref`s (they leak between requests on the server).

## Data fetching
- Page/component data: `useFetch()` or `useAsyncData()` so it is fetched once on the server and transferred to the client (no double fetch). Give `useAsyncData` an explicit, unique key when the data depends on params.
- Handle `pending`/`status` and `error` in the template; use `watch`/reactive params or `refresh()` for re-fetching.
- `$fetch` only in event handlers, server routes, or code that runs client-only — not in `setup` for initial data.
- `lazy: true` for non-critical data; `pick`/`transform` to keep the payload small.

## Rendering modes and performance
- Choose per route with `routeRules` in `nuxt.config`: `prerender: true` for static pages, `swr`/`isr` for cached public pages, `ssr: false` only for app-like areas that need no SEO.
- `<NuxtLink>` for navigation, `<NuxtImg>` (`@nuxt/image`) for images, lazy components (`<LazyHeavyChart />`).

## SEO
- `useSeoMeta()` (title, description, og:*, twitter:*) and `useHead()` for canonical links and JSON-LD on every public page; `definePageMeta` for page-level settings.
- Sitemaps/robots via the official modules the project uses.
- Content that matters for SEO is server-rendered, never client-only.

## Server (Nitro)
- API routes in `server/api/*.ts` with `defineEventHandler`; validate input with `readValidatedBody(event, schema.parse)` / `getValidatedQuery`; throw `createError({ statusCode, statusMessage })`.
- Server-only secrets in `runtimeConfig` (top level, private); browser-visible values in `runtimeConfig.public`. Read with `useRuntimeConfig()`; never `process.env` in app code.
- Server utilities in `server/utils/` (auto-imported on the server only).

## Conventions
- Auto-imports for composables/components — don't fight them with manual imports of the same names.
- Route middleware in `middleware/` (`defineNuxtRouteMiddleware`) for auth/redirects; plugins in `plugins/` with `.client`/`.server` suffixes when environment-specific.
- Official modules over hand-rolled equivalents: `@nuxtjs/i18n`, `@nuxt/image`, `@pinia/nuxt`, `@nuxt/eslint`.

## Done means
- `nuxi typecheck`, lint and tests pass; no hydration warnings in the browser console; public pages have SEO meta.

More: `checklist.md`, `avoid.md`, `reference/ssr-and-data-fetching.md`, `reference/rendering-and-seo.md`, `reference/server-routes.md`.
