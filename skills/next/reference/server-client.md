# Server vs Client Components
```tsx
// app/events/[id]/page.tsx  (Server Component, Next 15)
export async function generateMetadata({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const event = await getEvent(id);
  return { title: event.title, description: event.summary, alternates: { canonical: `/events/${id}` } };
}

export default async function EventPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const event = await getEvent(id);          // server-side, can use secrets
  if (!event) notFound();
  return (
    <main>
      <h1>{event.title}</h1>
      <TicketPicker eventId={event.id} prices={event.prices} />  {/* client leaf */}
    </main>
  );
}

// app/events/[id]/ticket-picker.tsx
"use client";
export function TicketPicker({ eventId, prices }: Props) { /* state + handlers */ }
```
- Shared server data loaders go in `lib/` modules with `import "server-only"`; wrap repeated calls in React `cache()` to deduplicate per request.
