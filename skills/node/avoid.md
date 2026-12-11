# Node.js: avoid → use instead
| Avoid | Use instead |
|---|---|
| `require()` / CommonJS in new code | ES modules |
| `request`, `axios` only for simple calls | Built-in `fetch` with `AbortSignal.timeout()` |
| Callback APIs (`fs.readFile(cb)`) | `node:fs/promises` |
| `console.log` logging | pino / framework logger |
| `process.env.X` all over the code | One validated config module |
| `moment` | `Intl`, `Temporal` polyfill, or date-fns |
| `body-parser` package with Express 4.16+ | `express.json()` with a size limit |
