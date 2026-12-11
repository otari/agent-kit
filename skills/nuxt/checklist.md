# Nuxt review checklist
- [ ] No browser APIs during SSR (setup/module level); `onMounted` / `<ClientOnly>` / `import.meta.client` used
- [ ] No hydration-mismatch sources (random, now, unfixed locale/time zone) in the initial render
- [ ] Initial data via `useFetch`/`useAsyncData` with unique keys; no `$fetch` in setup; no double fetching
- [ ] `pending` and `error` states handled
- [ ] No module-level refs holding request data; shared SSR state via `useState`/Pinia
- [ ] `routeRules` fit the page (prerender/swr/ssr:false) — public SEO pages are server-rendered
- [ ] `useSeoMeta` + canonical (+ JSON-LD where relevant) on public pages
- [ ] Server routes validate input and use `createError`; secrets only in private `runtimeConfig`
- [ ] No hydration warnings; typecheck, lint, tests clean
