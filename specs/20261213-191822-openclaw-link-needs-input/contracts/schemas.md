# Contract — schemas and config keys

## `workflow/result.schema.json`

- `status.enum` += `"needs_input"`.
- `properties.question: {type: string}`, `properties.options: {type: array, items: {type: string}}`.
- `allOf: [{ if: {properties: {status: {const: "needs_input"}}, required: ["status"]}, then: {required: ["question"]} }]`.

Example `workflow/examples/result.needs_input.json` (AC-16):
```json
{ "role": "backend", "feature": "RUNE-142", "status": "needs_input",
  "summary": "Refund rule unclear for partly used tickets.",
  "question": "Refund partly used multi-day tickets pro rata, or not at all?",
  "options": ["pro rata", "no refund"] }
```

## `workflow/state.schema.json`

- `phase.enum` += `"waiting"`; `properties.waiting` per data-model; `allOf: [{ if: phase const waiting, then:
  required ["waiting"] and waiting.required ["question","asked_at","previous_phase"] }]`.

## Validator `lib/agentkit_schema.py`

`validate(instance, schema) -> list[str]` (empty = valid). Supports: `type` (incl. list of types), `enum`, `const`,
`required`, `properties`, `additionalProperties` (bool or schema), `items`, `minimum`, `allOf`, `if`/`then`/`else`.
Unknown keywords are ignored. Messages: `<json.path>: <problem>`.

## `agentkit.toml` `[gates]`

```toml
[gates]
human_approval = ["spec", "plan", "release"]
max_qa_loops = 3
answer_reminder_hours = 4    # remind once if an agent's question has no answer after this long
answer_timeout_hours = 72    # then mark the feature blocked
```
