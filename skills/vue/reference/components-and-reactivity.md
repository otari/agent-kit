# Components and reactivity
```vue
<script setup lang="ts">
const props = defineProps<{ bookingId: number; maxAmount: number }>();
const emit = defineEmits<{ submitted: [refundId: number] }>();
const reason = defineModel<string>("reason", { default: "" });

const amount = ref(props.maxAmount);
const isValid = computed(() => amount.value > 0 && amount.value <= props.maxAmount && reason.value.trim() !== "");

const { submit, pending, error } = useRefundRequest();   // composable

async function onSubmit() {
  if (!isValid.value) return;
  const id = await submit(props.bookingId, { amount: amount.value, reason: reason.value });
  if (id) emit("submitted", id);
}
</script>

<template>
  <form @submit.prevent="onSubmit">
    <label for="amount">{{ $t("refund.amount") }}</label>
    <input id="amount" v-model.number="amount" type="number" min="1" :max="maxAmount" />
    <label for="reason">{{ $t("refund.reason") }}</label>
    <textarea id="reason" v-model="reason" />
    <p v-if="error" role="alert">{{ error.message }}</p>
    <button type="submit" :disabled="!isValid || pending">{{ $t("refund.submit") }}</button>
  </form>
</template>
```
- Composables: accept refs/getters as input (`toValue()`), return refs, clean up listeners in `onUnmounted` / scope disposal.
