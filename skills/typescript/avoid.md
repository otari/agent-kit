# TypeScript / JavaScript: avoid → use instead
| Avoid | Use instead |
|---|---|
| `any` | `unknown` + narrowing, generics, or a real type |
| `response.json() as User` | Schema validation (`UserSchema.parse(await res.json())`) or generated client |
| `enum` | String-literal union or `as const` object |
| Many optional flags for state | Discriminated union |
| `var`, `==` | `const`/`let`, `===` |
| `moment` | `Intl`, date-fns |
| `lodash` for things the language has | `Array.prototype.*`, `Object.entries`, `structuredClone` |
| Default exports everywhere | Named exports |
| `div` with `onClick` | `button` |
