# Next.js review checklist
- [ ] `"use client"` only where needed, as low in the tree as possible
- [ ] No server-only code/secrets reachable from client components
- [ ] Every Server Action validates input and checks auth/authorisation
- [ ] Caching is explicit; mutations revalidate the affected tags/paths
- [ ] Next 15: `params`, `searchParams`, `cookies()`, `headers()` awaited
- [ ] `loading`, `error` and `not-found` states exist for new routes
- [ ] Metadata (title, description, canonical, OG) for public pages; JSON-LD where relevant
- [ ] `next/image` with sizes; no layout shift
- [ ] No `NEXT_PUBLIC_` secrets
