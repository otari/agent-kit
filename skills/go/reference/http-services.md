# HTTP services
```go
srv := &http.Server{
    Addr:              cfg.Addr,
    Handler:           mux,
    ReadHeaderTimeout: 5 * time.Second,
    ReadTimeout:       15 * time.Second,
    WriteTimeout:      15 * time.Second,
    IdleTimeout:       60 * time.Second,
}
go func() {
    if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
        slog.Error("server", "err", err)
        os.Exit(1)
    }
}()
ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
defer stop()
<-ctx.Done()
shutdownCtx, cancel := context.WithTimeout(context.Background(), 20*time.Second)
defer cancel()
_ = srv.Shutdown(shutdownCtx) // drains in-flight requests
```
- Health endpoints: `/healthz` (process up) and `/readyz` (dependencies ready); in multi-repo projects also `/version` (commit + contract version).
- Decode JSON with `json.NewDecoder(r.Body)` + `DisallowUnknownFields()` and a size limit (`http.MaxBytesReader`).
- Middleware: request ID, structured access log, panic recovery, timeouts.
- Notes per router: chi — `chi.URLParam(r, "id")`; Gin — `c.Param("id")`, use `c.ShouldBindJSON`; Echo — `c.Param`, bind + validate. Keep handlers thin: decode → validate → call service → encode.
