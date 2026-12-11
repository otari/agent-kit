# Accessibility essentials (WCAG 2.2 AA)
- One `h1` per page, headings in order; landmarks (`header`, `nav`, `main`, `footer`).
- Interactive elements are `button` (actions) or `a href` (navigation); never clickable `div`s.
- Every form control has a visible `label` (or `aria-label` when no visible text fits); errors are linked with `aria-describedby` and announced.
- Focus: visible focus style; focus moves into dialogs and returns afterwards; no keyboard traps.
- Contrast ≥ 4.5:1 for text; don't rely on colour alone (add icon/text).
- Images: meaningful `alt`, or `alt=""` for decorative ones.
- Motion: respect `prefers-reduced-motion`.
- Test with keyboard only, and with an automated checker (axe) in component or e2e tests.
