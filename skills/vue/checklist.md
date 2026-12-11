# Vue review checklist
- [ ] `<script setup lang="ts">`; props and emits typed
- [ ] No prop mutation; two-way binding via `defineModel`
- [ ] Derived values are `computed`; watchers only for side effects and they clean up
- [ ] `v-for` has stable keys; no `v-if` + `v-for` on one element
- [ ] No `v-html` with untrusted content
- [ ] Reusable logic in composables; shared state in Pinia
- [ ] Loading / empty / error states rendered
- [ ] `vue-tsc`, ESLint and tests clean
