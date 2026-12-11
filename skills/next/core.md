# Next.js standards (App Router, 14/15)

## Server and Client Components
- Components in `app/` are **Server Components by default**. Add `"use client"` only to the smallest components that need state, effects, event handlers or browser APIs — push it down the tree.
- Fetch data in Server Components (directly from the backend/DB layer) instead of fetching in client effects.
- Never import server-only code (DB clients, secrets) into client components; mark such modules with `import "server-only"`.
- Pass only serialisable props from server to client components.

## Data, caching, revalidation
- Be explicit about caching: in Next.js 15, `fetch` requests and GET route handlers are **not cached by default** (in 14 they were). Opt in deliberately (`fetch(url, { next: { revalidate: 60, tags: ["event-42"] } })`, `export const revalidate = 60`, or `"use cache"` where the project enables it).
- After mutations, revalidate what changed: `revalidateTag()` / `revalidatePath()`.
- In Next.js 15, request APIs are **async**: `await params`, `await searchParams`, `await cookies()`, `await headers()`.
- Use `loading.tsx` / `Suspense` for streaming and `error.tsx` / `not-found.tsx` (`notFound()`) for failure states.

## Mutations: Server Actions
- Server Actions (`"use server"`) are public endpoints: **validate input with a schema and check authentication/authorisation inside every action**, even if the UI hides the button.
- Return typed results (`{ ok: true } | { ok: false; errors }`) for form state (`useActionState`); redirect with `redirect()` after success where appropriate.
- Use route handlers (`app/api/.../route.ts`) for webhooks, third-party callers and non-form APIs.

## Routing and SEO
- Metadata via `export const metadata` or `generateMetadata()` — title, description, canonical URL, Open Graph. Add `sitemap.ts` and `robots.ts` for public sites.
- `generateStaticParams` for known dynamic pages that can be prerendered.
- Structured data (JSON-LD) in a `<script type="application/ld+json">` for public content pages (events, organisations, breadcrumbs).
- `next/link` for navigation, `next/image` with sizes for images, `next/font` for fonts.

## Config and secrets
- Only `NEXT_PUBLIC_*` env vars reach the browser — never put secrets there. Read server env vars only in server code.
- Middleware (`middleware.ts`) for cross-cutting concerns (auth redirects, locale), kept fast; not for heavy logic.

## Done means
- `next build` succeeds (type check + lint), tests pass, no client component that could be a server component, every Server Action validates and authorises.

More: `checklist.md`, `avoid.md`, `reference/server-client.md`, `reference/caching-and-actions.md`.
