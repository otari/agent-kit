# OpenSpec change checklist
- [ ] Change name is kebab-case and verb-led; capability folders reuse existing names
- [ ] proposal.md has Why, What changes (BREAKING marked), Impact, Out of scope, NFRs
- [ ] Every requirement uses SHALL/MUST and has ≥1 `#### Scenario: AC-n …` with WHEN/THEN
- [ ] AC ids are unique within the change; unhappy paths and permissions covered
- [ ] MODIFIED requirements contain the full requirement text and all scenarios
- [ ] No implementation detail in the specs
- [ ] `openspec validate <change> --strict` passes; no open clarification markers
