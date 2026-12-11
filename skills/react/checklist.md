# React review checklist
- [ ] No effect that could be a derived value or an event handler
- [ ] Every subscription/fetch effect cleans up / aborts
- [ ] Server data loaded via the project's data layer (cache, loading, error states), not ad-hoc fetch-in-effect
- [ ] No state duplicated from props or other state
- [ ] Keys are stable ids
- [ ] Hooks lint (incl. exhaustive-deps) and jsx-a11y clean
- [ ] Loading, empty and error states rendered
- [ ] No `dangerouslySetInnerHTML` with unsanitised content
- [ ] Component tests cover interaction and error state
