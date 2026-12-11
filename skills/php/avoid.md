# PHP: avoid → use instead
| Avoid | Use instead |
|---|---|
| Untyped properties / docblock-only types | Native types (`private readonly int $id`) |
| `switch` for value mapping | `match` |
| Class constants as enums (`const STATUS_ACTIVE = 1`) | `enum Status: int { case Active = 1; }` |
| `array` as a data structure for domain objects | Small readonly classes / DTOs |
| Returning `false` on failure | Throwing a specific exception |
| `md5()` / `sha1()` for passwords | `password_hash()` |
| PSR-2 rules | PER Coding Style |
