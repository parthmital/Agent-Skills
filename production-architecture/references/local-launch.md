# Local Launch

- Reuse the existing root command, runtime, and task runner. Support the platforms the project targets.
- Consolidate launchers when it removes an actual maintenance burden. Avoid adding a runtime solely for orchestration.
- For existing Compose projects, use `docker compose config --quiet` to check the resolved model and `docker compose up --wait` where the installed version supports it. Pair readiness with the project's health check. [Compose config](https://docs.docker.com/reference/cli/docker/compose/config/), [Compose up](https://docs.docker.com/reference/cli/docker/compose/up/).

## Choosing the Native Launcher Command

- **JavaScript / TypeScript / Node.js already in the stack:** `npm run dev` (or `pnpm dev`, `bun run dev`, `yarn dev` matching the repo's lockfile) running a Node launcher script.
- **Python-only stack:** `uv run dev`, `python scripts/dev.py`, `just dev`, or `make dev` backed by the existing launcher or a simple script.
- **Go, Rust, JVM, .NET, Ruby, or polyglot without Node.js:** the stack's native command or task runner (`just dev`, `make dev`, `go run ./cmd/dev`, `cargo run`, etc.) backed by a single cross-platform script in the project's primary language.
- **Multi-process apps (for example Python backend + JS frontend):** use the primary orchestration runtime already required by the project (never introduce a brand-new runtime).

## Reliability Rules

- **Setup when required.** Reuse healthy local environments and existing config. If provisioning is in scope, initialise missing config and dependencies and persist a success marker keyed to their inputs.
  - Repeat runs skip setup unless a lockfile hash changed or the environment is broken.
- **No manual activation required:** invoke repo-local interpreters and binaries directly (for example `.venv/bin/python` or `.venv/Scripts/python`, `node_modules/.bin/...`).
- **Resume after interruption:** write each stamp only after its step succeeds, handle `SIGINT` / `SIGBREAK` during setup so an interrupt prints `"Run Again to Resume"` cleanly, and rebuild a broken environment automatically.
- **Process supervision and clean teardown:**
  - Give each long-running process (frontend, backend, services, workers) a titled terminal window or clearly prefixed output in the main terminal.
  - Print service status, URLs, and crash diagnostics in the main terminal.
  - Register a shutdown handler after setup so `Ctrl+C` terminates every child process tree and frees every port cleanly.
- **Clean logs and fail-fast:** summarise noisy install output without hiding errors, fail fast on missing required runtimes or occupied ports, and open the browser only for an interactive launch that expects it.

## Stack-Specific Pitfalls

- **Python (`pip` / `.venv`):**
  - Never pass `--quiet` to blocking `pip install` calls: stream progress, print a ~20 s heartbeat during large wheel unpacks (such as PyTorch), and write `pip --log .cache/pip-install.log`.
  - If first setup hangs while a rerun completes, check for resolver backtracking from tight version caps: confirm `grep "looking at multiple versions" .cache/pip-install.log` is empty and `pip install --dry-run --ignore-installed -r <reqs>` resolves in one pass.
  - Note VS Code `python-envs.terminal.autoActivationType: "shellStartup"` avoids injected `Ctrl+C` signals when a new `.venv` appears.
- **Node.js (`npm`):**
  - Approve only reviewed lifecycle install scripts explicitly (`npm install-scripts approve <pkg>` or project `allowScripts`), never `--all`.
- **Cross-platform line endings:**
  - Keep `.gitattributes` with `* text=auto eol=lf` so Windows checkouts match formatters and CI.
