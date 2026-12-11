# Caching and Server Actions
```ts
// lib/events.ts
import "server-only";
export async function getEvent(id: string) {
  const res = await fetch(`${process.env.API_URL}/events/${id}`, {
    next: { revalidate: 300, tags: [`event-${id}`] },
  });
  if (res.status === 404) return null;
  if (!res.ok) throw new Error(`event ${id}: ${res.status}`);
  return EventSchema.parse(await res.json());
}

// app/events/[id]/actions.ts
"use server";
const Input = z.object({ eventId: z.string(), quantity: z.coerce.number().int().min(1).max(10) });

export async function reserveTickets(_: unknown, formData: FormData) {
  const session = await auth();
  if (!session) return { ok: false as const, error: "unauthenticated" };
  const parsed = Input.safeParse(Object.fromEntries(formData));
  if (!parsed.success) return { ok: false as const, errors: parsed.error.flatten().fieldErrors };
  await api.reserve(session.user.id, parsed.data);
  revalidateTag(`event-${parsed.data.eventId}`);
  return { ok: true as const };
}
```
- Server Actions are reachable by POST from anyone who finds them: auth + validation are mandatory.
