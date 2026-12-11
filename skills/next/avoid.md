# Next.js: avoid → use instead
| Avoid (Pages Router era / risky) | Use instead |
|---|---|
| `pages/` + `getServerSideProps` / `getStaticProps` in new code | App Router Server Components, `generateStaticParams` |
| `next/head` | Metadata API (`metadata`, `generateMetadata`) |
| API routes in `pages/api` for new code | Route handlers `app/**/route.ts` or Server Actions |
| Fetching in `useEffect` for page data | Fetch in Server Components |
| `"use client"` at the top of page/layout files | Small client leaf components |
| Assuming `fetch` is cached (Next 14 habit) | Explicit `revalidate` / tags / `"use cache"` |
| Sync `params.id` in Next 15 | `const { id } = await params` |
| Trusting the client in Server Actions | Schema validation + auth check in the action |
| `<img>` | `next/image` |
