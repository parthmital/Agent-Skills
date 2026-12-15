# Local Launch

Provide **one cross-platform single-command launcher** at the repository root using the **repository's own native runtime or task runner**. Never add Node.js, Python, or any extra runtime solely to orchestrate startup, and delete redundant OS-specific `start.ps1` / `start.sh` pairs.

## Choosing the Native Launcher Command

- **JavaScript / TypeScript / Node.js already in the stack:** `npm run dev` (or `pnpm dev`, `bun run dev`, `yarn dev` matching the repo's lockfile) running a Node launcher script.
- **Python-only stack:** `uv run dev`, `python scripts/dev.py` (bootstrapping and invoking `.venv` automatically), `just dev`, or `make dev` backed by a cross-platform Python launcher script.
- **Go, Rust, JVM, .NET, Ruby, or polyglot without Node.js:** the stack's native command or task runner (`just dev`, `make dev`, `go run ./cmd/dev`, `cargo run`, etc.) backed by a single cross-platform script in the project's primary language.
- **Multi-process apps (for example Python backend + JS frontend):** use the primary orchestration runtime already required by the project (never introduce a brand-new runtime).

## Reliability Rules

- **Idempotent first-run setup:** first run creates `.env` from `.env.example`, provisions repo-local environments/dependencies (such as `.venv` or `node_modules`), and writes a Git-ignored lockfile-hash stamp under `.agent-local/` or `.cache/`. Repeat runs skip setup unless a lockfile hash changed or the environment is broken.
- **No manual activation required:** invoke repo-local interpreters and binaries directly (for example `.venv/bin/python` or `.venv/Scripts/python`, `node_modules/.bin/...`).
- **Resume after interruption:** write each stamp only after its step succeeds, handle `SIGINT` / `SIGBREAK` during setup so an interrupt prints `"Run Again to Resume"` cleanly, and rebuild a broken environment automatically.
- **Process supervision and clean teardown:**
  - Give each long-running process (frontend, backend, services, workers) a titled terminal window or clearly prefixed output in the main terminal.
  - Print service status, URLs, and crash diagnostics in the main terminal.
  - Register a shutdown handler after setup so `Ctrl+C` terminates every child process tree and frees every port cleanly.
- **Clean logs and fail-fast:** summarise noisy install output without hiding errors, fail fast on missing required runtimes or occupied ports, and open the browser once the frontend responds (skipping browser open in CI or headless environments).

## Stack-Specific Pitfalls

- **Python (`pip` / `.venv`):**
  - Never pass `--quiet` to blocking `pip install` calls: stream progress, print a ~20 s heartbeat during large wheel unpacks (such as PyTorch), and write `pip --log .cache/pip-install.log`.
  - If first setup hangs while a rerun completes, check for resolver backtracking from tight version caps: confirm `grep "looking at multiple versions" .cache/pip-install.log` is empty and `pip install --dry-run --ignore-installed -r <reqs>` resolves in one pass.
  - Note VS Code `python-envs.terminal.autoActivationType: "shellStartup"` avoids injected `Ctrl+C` signals when a new `.venv` appears.
- **Node.js (`npm`):**
  - Approve only reviewed lifecycle install scripts explicitly (`npm install-scripts approve <pkg>` or project `allowScripts`), never `--all`.
- **Cross-platform line endings:**
  - Keep `.gitattributes` with `* text=auto eol=lf` so Windows checkouts match formatters and CI.
