# Nitro server routes
```ts
// server/api/refund-requests.post.ts
import { z } from "zod";
const Body = z.object({ bookingId: z.number().int(), amount: z.number().int().positive(), reason: z.string().max(500) });

export default defineEventHandler(async (event) => {
  const session = await requireUserSession(event);           // your auth util
  const body = await readValidatedBody(event, Body.parse);
  const config = useRuntimeConfig(event);                    // private keys available here
  return await $fetch(`${config.apiBaseUrl}/refund-requests`, {
    method: "POST",
    body,
    headers: { Authorization: `Bearer ${session.token}` },
  }).catch((e) => {
    throw createError({ statusCode: e.statusCode ?? 502, statusMessage: "Refund request failed" });
  });
});
```
- File suffixes select the method (`.get.ts`, `.post.ts`); keep handlers thin; shared logic in `server/utils/`.
