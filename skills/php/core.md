# PHP standards (8.2+)

Apply these to every PHP file you write or change. The project's constitution and framework skill take precedence where they say otherwise.

## Language
- Start every file with `declare(strict_types=1);`.
- Type everything: parameters, return types (including `void`, `never`, `static`), and properties. Use union / nullable types (`?Foo`, `int|string`) instead of untyped values.
- Prefer `readonly` properties and constructor property promotion for value objects and DTOs; prefer immutable objects.
- Use native enums (backed enums for anything stored or sent) instead of class constants or magic strings.
- Use `match` instead of `switch` when mapping values; it is strict and must be exhaustive.
- Use `final` by default for classes that are not designed for extension.
- Null-safe operator `?->` and null coalescing `??` instead of nested `isset` checks.
- Named arguments only where they make a call clearer (many booleans or optional parameters).

## Style and structure
- Follow PER Coding Style (the successor of PSR-12) via the project's formatter; never hand-format against it.
- PSR-4 autoloading via Composer; one class per file, namespace matches the folder.
- Small classes with one responsibility; inject dependencies through the constructor, never `new` services inside business logic.
- No global state, no static mutable properties, no `global`.

## Errors
- Throw exceptions for exceptional cases; never return `false`/`null` to signal an error from new code.
- Create specific exception classes per domain error; catch the narrowest type.
- Never use the `@` error-suppression operator. Never swallow exceptions silently: log with context or rethrow.

## Security basics
- Never build SQL with string concatenation; use bound parameters (the framework's query builder or PDO prepared statements).
- Escape output for its context (HTML, attribute, JS, URL). Never echo user input raw.
- Use `password_hash()` / `password_verify()` (or the framework's hasher); never md5/sha1 for passwords.
- Never `unserialize()` untrusted data; never `eval()`.
- Secrets come from environment/config, never from code.

## Done means
- Static analysis passes at the project's level with no new baseline entries.
- The formatter reports no changes.
- New code has tests.

More: `checklist.md` (review), `avoid.md` (outdated patterns), `reference/` (details).
