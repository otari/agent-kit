# Rendering modes and SEO
```ts
// nuxt.config.ts
export default defineNuxtConfig({
  routeRules: {
    "/": { prerender: true },
    "/events/**": { swr: 300 },          // cached SSR, revalidated every 5 min
    "/routes/**": { swr: 3600 },         // public landing pages
    "/account/**": { ssr: false },       // app area, no SEO needed
    "/api/**": { cors: false },
  },
});
```
```ts
// in a page
useSeoMeta({
  title: () => event.value?.title,
  description: () => event.value?.summary,
  ogTitle: () => event.value?.title,
  ogImage: () => event.value?.imageUrl,
});
useHead({
  link: [{ rel: "canonical", href: `https://example.com/events/${id.value}` }],
  script: [{ type: "application/ld+json", innerHTML: JSON.stringify(eventJsonLd(event.value)) }],
});
```
- One canonical URL per page; localised pages with `hreflang` via `@nuxtjs/i18n`.
