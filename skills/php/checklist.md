# PHP review checklist
- [ ] `declare(strict_types=1);` present in every new/changed file
- [ ] All parameters, returns and properties are typed; no `mixed` without a reason
- [ ] Enums instead of magic strings/ints for fixed sets of values
- [ ] No `@` suppression, no empty `catch`, no `die`/`exit` in application code
- [ ] No SQL string concatenation; no raw output of user input
- [ ] No `eval`, no `unserialize` of untrusted input
- [ ] Dependencies injected, not created inside methods
- [ ] Static analysis and formatter clean; no new baseline entries
- [ ] Tests cover the new behaviour, including an error case
