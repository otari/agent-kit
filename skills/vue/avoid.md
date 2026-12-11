# Vue: avoid → use instead
| Avoid (Vue 2 era) | Use instead |
|---|---|
| Options API + mixins in new code | `<script setup>` + composables |
| Vuex | Pinia |
| Filters (`{{ x \| currency }}`) — removed in Vue 3 | Functions or computed |
| Event bus (`$on`, `$off`, `$emit` on a global instance) | Props/emits, Pinia, or a typed emitter |
| `Vue.set` / `this.$set` | Normal assignment (Vue 3 reactivity) |
| `watch` to compute values | `computed` |
| Untyped `defineProps(['amount'])` | `defineProps<{ amount: number }>()` |
| `.sync` modifier | `v-model:prop` / `defineModel` |
