# Nuxt: avoid → use instead
| Avoid (Nuxt 2 era / risky) | Use instead |
|---|---|
| `asyncData()` / `fetch()` component options (Nuxt 2) | `useAsyncData()` / `useFetch()` |
| `@nuxtjs/axios` / axios in components | `useFetch` / `$fetch` (ofetch) |
| `process.client` / `process.server` | `import.meta.client` / `import.meta.server` |
| `this.$store` (Vuex) | Pinia via `@pinia/nuxt` |
| `head()` option / `nuxt.config` head for per-page meta | `useSeoMeta()` / `useHead()` |
| `process.env.X` in app code | `useRuntimeConfig()` |
| `$fetch` in `setup` for initial data | `useFetch` (avoids double fetch) |
| Module-level `const state = ref()` | `useState()` |
| `ssr: false` for the whole app to dodge hydration bugs | Fix the mismatch; `ssr: false` only per route via `routeRules` |
