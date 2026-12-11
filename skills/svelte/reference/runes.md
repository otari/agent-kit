# Runes in practice
```svelte
<script lang="ts">
  type Props = { maxAmount: number; onsubmitted?: (id: number) => void };
  let { maxAmount, onsubmitted }: Props = $props();

  let amount = $state(maxAmount);
  let reason = $state("");
  let pending = $state(false);
  let error = $state<string | null>(null);

  const isValid = $derived(amount > 0 && amount <= maxAmount && reason.trim().length > 0);

  async function submit(e: SubmitEvent) {
    e.preventDefault();
    if (!isValid) return;
    pending = true; error = null;
    try {
      const res = await fetch("/api/refund-requests", { method: "POST", body: JSON.stringify({ amount, reason }) });
      if (!res.ok) throw new Error(await res.text());
      onsubmitted?.((await res.json()).id);
    } catch (err) {
      error = err instanceof Error ? err.message : "Unknown error";
    } finally {
      pending = false;
    }
  }
</script>

<form onsubmit={submit}>
  <label>Amount <input type="number" bind:value={amount} min="1" max={maxAmount} /></label>
  <label>Reason <textarea bind:value={reason}></textarea></label>
  {#if error}<p role="alert">{error}</p>{/if}
  <button disabled={!isValid || pending}>Request refund</button>
</form>
```
```ts
// cart.svelte.ts — shared state
export class CartState {
  items = $state<Item[]>([]);
  total = $derived(this.items.reduce((s, i) => s + i.price * i.qty, 0));
  add(item: Item) { this.items.push(item); }
}
```
