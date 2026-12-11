# Concurrency
```go
g, ctx := errgroup.WithContext(ctx)
g.SetLimit(8) // bounded parallelism
for _, id := range ids {
    g.Go(func() error {           // Go 1.22+: id is per-iteration
        return s.syncOne(ctx, id)
    })
}
if err := g.Wait(); err != nil {
    return fmt.Errorf("sync: %w", err)
}
```
- Workers stop on `<-ctx.Done()`; producers close channels they own; consumers never close.
- Buffered channels only with a reason (bounded queue); unbuffered by default.
- `sync.Once` for lazy init; `atomic` types for simple counters.
- Background loops (`time.Ticker`) are started by `main`, stopped on shutdown, and `ticker.Stop()` is deferred.
