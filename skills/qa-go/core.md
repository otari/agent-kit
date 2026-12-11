# QA for Go services

## What to test per acceptance criterion
- Handler-level tests with `httptest`: status, JSON body, headers, for success and each error case the AC implies (400/401/403/404/409/422).
- Integration tests against real dependencies (database, queue) — behind a build tag (`//go:build integration`) or skipped with `testing.Short()`; testcontainers where the project uses them.
- Concurrency-sensitive behaviour (double submit, parallel refunds) with parallel requests and `-race`.

## How
- Table-driven tests; sub-test names contain the AC id (`t.Run("AC-2 amount above paid", ...)`).
- Start the real router (`httptest.NewServer(app.Routes())`) for end-to-end handler tests.
- Assert JSON by decoding into structs, not by comparing strings.
- Run `go test -race ./...`; integration: `go test -tags=integration ./...`.

## Never
- Change service code to make tests pass, or add `t.Skip` to failing tests. File a defect.
