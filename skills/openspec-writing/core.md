# Writing OpenSpec changes that agents and people can build and test

OpenSpec keeps two things apart: `openspec/specs/` is the **current truth** of how the system behaves;
`openspec/changes/<change>/` is a **proposed change** to it. You write the change; archiving merges it into the truth.

## The change folder
```
openspec/changes/add-booking-refunds/
├── proposal.md          # why, what changes, impact
├── specs/
│   └── refunds/spec.md  # delta spec for the "refunds" capability
├── design.md            # technical approach (written by the developers in the plan phase)
└── tasks.md             # implementation checklist (plan → tasks phase)
```
- Change name: kebab-case, verb-led (`add-…`, `update-…`, `remove-…`), unique.
- One capability folder per area of behaviour (`refunds`, `bookings`, `auth`) — reuse existing capability names from `openspec/specs/`.

## proposal.md
1. **Why** — the problem, who has it, the measurable outcome.
2. **What changes** — bullet list of behaviour changes; mark breaking changes **BREAKING**.
3. **Impact** — affected capabilities (spec folders), and known affected areas.
4. **Out of scope**, **non-functional requirements** (performance, security, accessibility WCAG 2.2 AA, localisation, audit) and open questions as `[NEEDS CLARIFICATION: …]`.

## Delta specs (`specs/<capability>/spec.md`)
Use exactly these section headers, and only the ones you need:
```markdown
## ADDED Requirements
### Requirement: Customers can request a refund for a cancelled booking
The system SHALL let the booking owner request a refund of up to the paid amount within 30 days of cancellation.

#### Scenario: AC-1 Full refund within 30 days
- WHEN the owner requests 50 GEL on a cancelled booking paid 50 GEL, 3 days after cancellation
- THEN a refund request is created with status "pending"

#### Scenario: AC-2 Refund above the paid amount
- WHEN the owner requests 60 GEL on a booking paid 50 GEL
- THEN the request is rejected with "amount exceeds paid amount"

## MODIFIED Requirements
### Requirement: <exact existing requirement name>
<the FULL updated requirement text and ALL its scenarios — not only the changed lines>

## REMOVED Requirements
### Requirement: <exact existing requirement name>
**Reason**: … **Migration**: …

## RENAMED Requirements
- FROM: `### Requirement: Old name`
- TO: `### Requirement: New name`
```

## Rules
- Every requirement uses **SHALL** or **MUST** and has at least one `#### Scenario:` (exactly four `#`).
- **Prefix every scenario title with an acceptance-criterion id** (`AC-1`, `AC-2`, …), unique within the change. Tasks, tests, QA reports and Jira all reference these ids.
- Scenarios are concrete and observable: real values, one behaviour each, unhappy paths included (limits, permissions, duplicates, concurrency, partial failure).
- **MODIFIED** blocks contain the complete requirement — partial text loses detail when the change is archived.
- No implementation detail in requirements (no tables, endpoints, frameworks) — that belongs in `design.md`.
- Never guess business rules (money, legal, permissions, deadlines): ask, then record the answer.

## Checks before the spec gate
- `openspec validate <change> --strict` passes.
- `openspec show <change>` reads correctly; no `[NEEDS CLARIFICATION]` left.

## Acceptance and archive
- Accept only when every `AC-n` scenario is marked passed in the QA report with evidence, for the commits in the PR(s).
- After the human merge, the Orchestrator archives the change (`openspec archive <change>`), which merges the deltas into `openspec/specs/`.
