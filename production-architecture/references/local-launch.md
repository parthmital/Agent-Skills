# Local Launch

- Reuse the existing root command, runtime, and task runner. Support the platforms the project targets.
- Consolidate launchers when it removes an actual maintenance burden. Avoid adding a runtime solely for orchestration.
- Validate an existing Compose model with `docker compose config --quiet`.
- Start it with `docker compose up --wait` when the installed version supports it.
- Pair readiness with the project's health check. [Compose config](https://docs.docker.com/reference/cli/docker/compose/config/), [Compose up](https://docs.docker.com/reference/cli/docker/compose/up/).

## Choosing the Native Launcher Command

- With Node.js already in the stack, run a Node launcher via `npm run dev`.
- Match the lockfile if it calls for `pnpm dev`, `bun run dev`, or `yarn dev`.
- **Python-only stack:** `uv run dev`, `python scripts/dev.py`, `just dev`, or `make dev` backed by the existing launcher or a simple script.
- For Go, Rust, JVM, .NET, Ruby, or polyglot projects without Node.js, use the native runner.
- Back it with one cross-platform script in the project's primary language.
- Use commands such as `just dev`, `make dev`, `go run ./cmd/dev`, or `cargo run` as appropriate.
- For multi-process apps, reuse the orchestration runtime the project already requires.

## Reliability Rules

- **Setup when required.** Reuse healthy local environments and existing config.
  - If provisioning is in scope, initialise missing config and dependencies and persist a success marker keyed to their inputs.
  - Repeat runs skip setup unless a lockfile hash changed or the environment is broken.
- **No manual activation required:** invoke repo-local interpreters and binaries directly (for example `.venv/bin/python` or `.venv/Scripts/python`, `node_modules/.bin/...`).
- Write each setup stamp only after its step succeeds.
- Handle `SIGINT` and `SIGBREAK` during setup. Print `"Run Again to Resume"` on interruption.
- Rebuild broken environments automatically.
- **Process supervision and clean teardown:**
  - Give each long-running process (frontend, backend, services, workers) a titled terminal window or clearly prefixed output in the main terminal.
  - Print service status, URLs, and crash diagnostics in the main terminal.
  - Register a shutdown handler after setup so `Ctrl+C` terminates every child process tree and frees every port cleanly.
- Summarise noisy installs while keeping errors visible.
- Fail early for missing runtimes or occupied ports.
- Open the browser only for an interactive launch that expects it.

## Stack-Specific Pitfalls

- **Python (`pip` / `.venv`):**
  - Stream progress from blocking `pip install` calls without `--quiet`.
  - Print a heartbeat about every 20 seconds during large wheel unpacks, such as PyTorch.
  - Send detailed output to `pip --log .cache/pip-install.log`.
  - If initial setup hangs and a rerun completes, check for resolver backtracking from tight version caps.
  - Confirm `grep "looking at multiple versions" .cache/pip-install.log` returns nothing.
  - Confirm `pip install --dry-run --ignore-installed -r <reqs>` resolves in one pass.
  - Note VS Code `python-envs.terminal.autoActivationType: "shellStartup"` avoids injected `Ctrl+C` signals when a new `.venv` appears.
- **Node.js (`npm`):**
  - Approve only reviewed lifecycle install scripts explicitly (`npm install-scripts approve <pkg>` or project `allowScripts`), never `--all`.
- **Cross-platform line endings:**
  - Keep `.gitattributes` with `* text=auto eol=lf` so Windows checkouts match formatters and CI.
