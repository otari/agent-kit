# Types and validation
```ts
import { z } from "zod";

export const RefundRequestSchema = z.object({
  id: z.number().int(),
  amount: z.number().int().positive(),   // minor units
  status: z.enum(["pending", "approved", "rejected"]),
  createdAt: z.string().datetime(),
});
export type RefundRequest = z.infer<typeof RefundRequestSchema>;

export async function fetchRefund(id: number, signal?: AbortSignal): Promise<RefundRequest> {
  const res = await fetch(`/api/refund-requests/${id}`, { signal });
  if (!res.ok) throw new ApiError(res.status, await res.text());
  return RefundRequestSchema.parse(await res.json());
}

type LoadState<T> =
  | { status: "idle" | "loading" }
  | { status: "success"; data: T }
  | { status: "error"; error: Error };

function assertNever(x: never): never { throw new Error(`Unexpected: ${JSON.stringify(x)}`); }
```
- `satisfies` checks a value against a type while keeping its literal types: `const routes = { home: "/" } satisfies Record<string, string>`.
