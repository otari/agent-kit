# Node.js backend standards (20+)

## Modules and runtime
- ES modules (`"type": "module"` or `.mts`); import built-ins with the `node:` prefix (`import { readFile } from "node:fs/promises"`).
- Target the Node version in `engines` / `.nvmrc`; use built-ins before adding packages (`fetch`, `node:test`, `AbortController`, `crypto.randomUUID`).

## Async and errors
- `async`/`await` everywhere; no callback-style APIs in new code, no mixing `.then()` chains with `await`.
- No floating promises: every promise is awaited, returned, or explicitly handled (`void` + `.catch()` with logging).
- Throw `Error` subclasses with a `code`; map them to HTTP responses in **one** error-handling middleware.
- Process-level: log and exit on `uncaughtException`; log `unhandledRejection` — never keep running in an unknown state.

## Input and config
- Validate every request body, query and params with a schema (Zod / Valibot / the framework's validator) and use the parsed result, never the raw input.
- Read configuration once at startup, validate it with a schema, export a typed frozen object; fail fast if invalid. No `process.env` reads scattered across the code.

## The event loop
- Never block it: no sync fs/crypto (`readFileSync`, `pbkdf2Sync`) in request paths; move CPU-heavy work to worker threads or a queue.
- Set timeouts on outgoing requests (`AbortSignal.timeout(ms)`).
- Stream large payloads instead of buffering them.

## Operations
- Structured JSON logging (pino or the framework's logger) with request IDs; never `console.log` in services.
- Graceful shutdown on SIGTERM: stop accepting connections, finish in-flight requests, close DB pools, then exit.
- Health endpoints for liveness/readiness.

## Framework notes
- **NestJS:** modules per domain, DTOs with validation pipes (`ValidationPipe` with `whitelist: true`), guards for auth, providers injected via constructor.
- **Express:** async handlers wrapped so errors reach the error middleware (Express 5 does this natively); `helmet`, body-size limits.
- **Fastify:** JSON-schema validation on routes, plugins with encapsulation, `fastify.log`.

## Done means
- Type check, lint and tests pass; no floating promises; config validated at startup.

More: `checklist.md`, `avoid.md`, `reference/errors-and-shutdown.md`.
