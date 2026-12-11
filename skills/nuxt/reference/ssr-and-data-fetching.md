# SSR-safe data fetching
```vue
<script setup lang="ts">
const route = useRoute();
const id = computed(() => String(route.params.id));

const { data: event, status, error, refresh } = await useFetch(() => `/api/events/${id.value}`, {
  key: () => `event-${id.value}`,
  pick: ["id", "title", "startsAt", "venue", "prices"],
});

if (error.value?.statusCode === 404) {
  throw createError({ statusCode: 404, statusMessage: "Event not found", fatal: true });
}

// browser-only code
const isOnline = ref(true);
onMounted(() => { isOnline.value = navigator.onLine; });

// formatting identical on server and client: fixed locale + time zone
const startsAt = computed(() =>
  event.value ? new Intl.DateTimeFormat("ka-GE", { dateStyle: "medium", timeStyle: "short", timeZone: "Asia/Tbilisi" })
    .format(new Date(event.value.startsAt)) : "");
</script>
```
- Mutations in handlers: `await $fetch('/api/refunds', { method: 'POST', body })`, then `refresh()` or `refreshNuxtData('key')`.
- Auth headers/cookies on the server: `useRequestHeaders(['cookie'])` or a configured `$fetch` instance via a plugin.
