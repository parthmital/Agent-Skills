# Production Checklist

Read for step 3 (what is missing) and before the final report (what is done). Mark each item done, not applicable, or open, with its evidence.

- Config from environment, validated at startup, with an example file.
- Errors handled consistently at boundaries, nothing swallowed, user messages separate from internals.
- Structured logs with correlation IDs, plus metrics, tracing, and health checks for services.
- Timeouts on external calls, retries with backoff only when idempotent, graceful shutdown, idempotent jobs.
- Versioned migrations, transactions for multi-step writes, indexes for real queries.
- Persist primary state, sessions, job queues, and dev or test stores to a real database or disk with structured logs, never solely in process memory (such as module-level maps or SQLite `:memory:`). In-memory caches are allowed only as logged read-through caches backed by persistent state with explicit invalidation.
- Formatter, linter, type checker, focused high-signal tests, and build runnable with one command and enforced in a lean CI workflow. Pinned runtime, committed lockfile, README setup works from a clean clone.
- Fix only limits the code actually has: stateless handlers, no N+1 or unbounded queries, pagination and batching, background jobs for slow or bursty work, pooling, caching with explicit invalidation, back-pressure, suitable algorithms on hot paths. Adding a feature means adding a module, not editing many files.
