# Go: avoid → use instead
| Avoid | Use instead |
|---|---|
| `if err != nil { return err }` without context everywhere | `return fmt.Errorf("doing x: %w", err)` |
| `err.Error() == "..."` | `errors.Is` / `errors.As` |
| `ioutil.*` (deprecated) | `io` / `os` equivalents |
| `log.Printf` everywhere | `log/slog` structured logging |
| Copying the loop variable (`v := v`) | Not needed since Go 1.22 (per-iteration loop variables) |
| `for i := 0; i < n; i++` for simple counts | `for i := range n` (Go 1.22+) where it reads better |
| Third-party router only for method/path params | `http.ServeMux` patterns (Go 1.22+), unless the project uses a router |
| `interface{}` | `any`, or better: a concrete type / generics |
| Big interfaces next to the implementation | Small consumer-side interfaces |
| `init()` with side effects / globals | Explicit wiring in `main` |
| `time.Sleep` in tests for synchronisation | Channels, `sync` primitives, or polling with deadline |
