# Load functions and form actions
```ts
// src/routes/bookings/[id]/refund/+page.server.ts
import { error, fail, redirect } from "@sveltejs/kit";
import { z } from "zod";
import { api } from "$lib/server/api";
import type { Actions, PageServerLoad } from "./$types";

export const load: PageServerLoad = async ({ params, locals }) => {
  if (!locals.user) redirect(303, `/login?next=/bookings/${params.id}/refund`);
  const booking = await api.getBooking(locals.user.token, params.id);
  if (!booking) error(404, "Booking not found");
  return { booking };
};

const Input = z.object({ amount: z.coerce.number().int().positive(), reason: z.string().min(1).max(500) });

export const actions: Actions = {
  default: async ({ request, params, locals }) => {
    if (!locals.user) return fail(401, { message: "Please log in" });
    const values = Object.fromEntries(await request.formData());
    const parsed = Input.safeParse(values);
    if (!parsed.success) return fail(400, { values, errors: parsed.error.flatten().fieldErrors });
    await api.requestRefund(locals.user.token, params.id, parsed.data);
    redirect(303, `/bookings/${params.id}`);
  },
};
```
```svelte
<!-- +page.svelte -->
<script lang="ts">
  import { enhance } from "$app/forms";
  let { data, form } = $props();
</script>
<form method="POST" use:enhance>
  <input name="amount" type="number" value={form?.values?.amount ?? data.booking.paid} />
  {#if form?.errors?.amount}<p role="alert">{form.errors.amount[0]}</p>{/if}
  <textarea name="reason">{form?.values?.reason ?? ""}</textarea>
  <button>Request refund</button>
</form>
```
