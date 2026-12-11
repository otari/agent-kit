# Errors and graceful shutdown
```ts
export class AppError extends Error {
  constructor(public code: string, public status: number, message: string) { super(message); }
}

// central handler (Express-style)
app.use((err: unknown, req: Request, res: Response, _next: NextFunction) => {
  if (err instanceof AppError) return res.status(err.status).json({ error: err.code });
  req.log.error({ err }, "unhandled error");
  res.status(500).json({ error: "internal" });
});

const server = app.listen(config.port);
const shutdown = async (signal: string) => {
  logger.info({ signal }, "shutting down");
  server.close(async () => {
    await db.end();
    process.exit(0);
  });
  setTimeout(() => process.exit(1), 20_000).unref(); // hard stop
};
process.on("SIGTERM", shutdown);
process.on("SIGINT", shutdown);
```
