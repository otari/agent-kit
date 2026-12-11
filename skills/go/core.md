# Go standards (1.22+)

Sources: Effective Go, Go Code Review Comments, Google and Uber Go style guides. The project's own conventions win where they differ.

## Errors
- Handle every error; never `_ =` an error unless a comment says why it is safe.
- Wrap with context: `fmt.Errorf("load booking %d: %w", id, err)`. Messages are lower-case, no trailing punctuation, no "failed to".
- Compare with `errors.Is` / `errors.As`, never by string. Define sentinel errors (`var ErrNotFound = errors.New("not found")`) or typed errors for cases callers handle.
- Handle an error once: either log it or return it, not both.
- `panic` only for programmer errors at startup; never in request handling.

## Context
- `ctx context.Context` is the first parameter of anything that does I/O or may block; pass it through, never store it in a struct.
- Respect cancellation: pass `ctx` to DB, HTTP and queue calls; set timeouts at the edges (`context.WithTimeout`) and always `defer cancel()`.
- Never pass `nil` context; use `context.TODO()` only temporarily.

## Design
- Accept interfaces, return concrete types. Define small interfaces where they are **used** (consumer side), not next to the implementation.
- Packages by domain (`booking`, `refund`), not by layer (`models`, `utils`). No package named `util`/`common`/`helpers`.
- Zero values should be useful; constructors (`NewService(deps...)`) for types that need dependencies.
- Exported identifiers have doc comments starting with the name.
- No global mutable state; dependencies are passed explicitly (`main` wires everything).

## Concurrency
- Every goroutine has a clear owner and a way to stop (context cancellation or closed channel). No fire-and-forget goroutines in request paths.
- Use `golang.org/x/sync/errgroup` for parallel work that can fail; `sync.WaitGroup` only when errors cannot happen.
- Protect shared state with a mutex or confine it to one goroutine; run tests with `-race`.
- Prefer synchronous APIs; let callers add concurrency.

## HTTP services
- Since Go 1.22 the standard `http.ServeMux` supports methods and path parameters (`mux.HandleFunc("GET /bookings/{id}", h)` + `r.PathValue("id")`). Use the project's router (chi, Gin, Echo…) if it has one; don't mix.
- Configure server timeouts (`ReadHeaderTimeout`, `ReadTimeout`, `WriteTimeout`, `IdleTimeout`); never use `http.ListenAndServe` with a zero-timeout default server in production.
- Graceful shutdown on SIGTERM/SIGINT with `server.Shutdown(ctx)`.
- Outgoing HTTP: a shared `http.Client` with a `Timeout`; always close response bodies.
- Validate input at the handler; return consistent JSON errors; never leak internal errors to clients.

## Logging and config
- Structured logging with `log/slog` (or the project's logger): key-value attributes, request IDs, no `fmt.Println`.
- Configuration from environment variables, parsed and validated once at startup into a typed struct; fail fast on invalid config.

## Testing
- Table-driven tests with `t.Run` sub-tests; `t.Parallel()` where safe.
- `net/http/httptest` for handlers; fakes via small interfaces rather than mocking frameworks where possible.
- Tests run with `go test -race ./...`.

## Done means
- `go build ./...`, `go vet ./...`, `golangci-lint run`, `go test -race ./...` all pass; `govulncheck ./...` clean.

More: `checklist.md`, `avoid.md`, `reference/errors-and-context.md`, `reference/concurrency.md`, `reference/http-services.md`, `reference/testing.md`.
