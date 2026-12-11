# Writing specs that agents and people can build and test

## Structure of spec.md
1. **Problem and goal** — who has the problem, why it matters, how we'll know it's solved (a measurable outcome).
2. **User stories** — "As a <role>, I want <capability>, so that <benefit>", prioritised (P1 must-have, P2, P3).
3. **Acceptance criteria** per story, each with an id (`AC-1`…), in Given/When/Then:
   `AC-3 Given a cancelled booking paid 50 GEL, when the customer requests a 60 GEL refund, then the request is rejected with "amount exceeds paid amount".`
4. **Edge cases and errors** — empty, limits, duplicates, concurrency, permissions, partial failure.
5. **Out of scope** — what this feature deliberately does not do.
6. **Non-functional requirements** — performance (e.g. p95 < 300 ms), security/privacy, accessibility (WCAG 2.2 AA), localisation (languages, currency, time zone), audit/logging.
7. **Open questions** — `[NEEDS CLARIFICATION: …]` markers until answered.

## Rules for good acceptance criteria
- **Testable:** concrete values and observable results; no "fast", "easy", "user-friendly" without a number or example.
- **One behaviour per criterion;** independent of implementation (no tables, endpoints, frameworks).
- Cover the unhappy paths, not just the happy one.
- Use the business's language consistently (define terms in a short glossary if needed).

## Clarifying
- Never guess business rules (money, legal, permissions, deadlines). Ask, and record the answer in the spec.
- Split a feature that has more than ~7 P1 stories or touches unrelated areas; propose the split.

## Acceptance
- Accept only when every AC is marked passed in the QA report with evidence, and the tested commits are the ones in the PR(s).
