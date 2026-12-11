# Vue standards (Vue 3)

Base: the official Vue style guide (priority A and B rules are mandatory).

## Components
- Single-File Components with `<script setup lang="ts">` and the Composition API.
- Multi-word component names (`RefundForm.vue`, not `Form.vue`); PascalCase in SFC templates.
- Typed props and emits: `defineProps<{ amount: number; currency: string }>()`, `defineEmits<{ submit: [payload: RefundInput] }>()`. Defaults via props destructure with defaults (Vue 3.5+) or `withDefaults`.
- `v-model` on custom components with `defineModel()` (Vue 3.4+).
- Props are read-only: never mutate a prop; emit an event or use `defineModel`.
- Keep templates simple: move logic into `computed` or functions.

## Reactivity
- `ref()` for state (works for any type); `reactive()` only for objects you never reassign. Don't destructure reactive objects without `toRefs`.
- **Derived values are `computed`**, not `watch` + state.
- `watch` / `watchEffect` only for side effects (fetching on change, syncing with external systems); clean up with `onWatcherCleanup` (3.5+) or the cleanup callback.
- Avoid deep watchers on large objects; watch the specific source.

## Templates
- `v-for` always has a stable `:key`; never put `v-if` and `v-for` on the same element (use `computed` filtering or a wrapping `<template>`).
- Never `v-html` with untrusted content.
- Event handlers named `onX` / `handleX`; emits named in camelCase in script.

## Logic reuse and state
- Reusable stateful logic goes in composables (`useRefundStatus()` in `composables/`), returning refs.
- App-wide state in **Pinia** stores (setup-store style), one store per domain; server data via a fetching composable/library (TanStack Vue Query, or the framework's data layer), not copied into stores by hand.
- Provide/inject only for deep, cross-cutting dependencies, with typed `InjectionKey`s.

## Done means
- `vue-tsc --noEmit`, ESLint (plugin-vue recommended), and tests pass.

More: `checklist.md`, `avoid.md`, `reference/components-and-reactivity.md`.
