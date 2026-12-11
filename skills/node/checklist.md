# Node.js review checklist
- [ ] All input validated with a schema; handlers use the parsed value
- [ ] No floating promises; errors reach the central error handler
- [ ] No sync I/O or heavy CPU work in request paths
- [ ] Outgoing calls have timeouts; large data is streamed
- [ ] Config read and validated once at startup; no scattered `process.env`
- [ ] Structured logging with request IDs; no secrets logged
- [ ] Graceful shutdown closes servers and pools
- [ ] Tests cover success, validation error and failure paths
