# Local Launch

One command at the root starts the whole app, on every OS, and is the only launcher. Delete `start.ps1`, `start.sh`, and similar.

## Choose the Command

| Repository                                                               | Command                                                           | Why                                                        |
| ------------------------------------------------------------------------ | ----------------------------------------------------------------- | ---------------------------------------------------------- |
| Has Node.js anywhere, such as a web frontend with a Python or Go backend | `npm run dev`, through one Node script                            | Node.js is already required and runs the same on every OS. |
| Python only                                                              | `uv run dev` (a `[project.scripts]` entry) or the existing runner | Adding Node.js only to launch is a needless dependency.    |
| Go, Rust, or JVM only                                                    | `make dev`, `just dev`, `cargo run`, Gradle                       | The stack's own runner is already installed.               |

Prefer a runner the repository already has. `make` is not installed on Windows by default, so for Windows developers choose one that is. Record the command and the reason in `ARCHITECTURE.md`. The rules below apply to every launcher.

## Set Up and Resume

- First run installs everything (Node deps, `.venv` with Python deps, `.env` from the example). Later runs skip setup unless a lockfile hash (Git-ignored stamp) changed or an environment is broken.
- Run Python via the `.venv` interpreter, no activation.
- Interrupted setup must resume: write each stamp only after its step succeeds, run installs asynchronously with a SIGINT/SIGBREAK listener so an interrupt prints "Run Again to Resume" instead of dying silently, and delete and rebuild a `.venv` whose interpreter or pip does not run. VS Code's Python auto-activation sends Ctrl+C into the terminal when a new `.venv` appears (`python-envs.terminal.autoActivationType: "shellStartup"` keeps auto-activation without it).
- npm `allowScripts`: approve only reviewed install scripts, pinned (`npm install-scripts approve <pkg>`), never `--all`.
- `.gitattributes` uses `* text=auto eol=lf` so Windows checkouts match the formatters and CI.

## Run

- One titled terminal window per long-running process (frontend, backend, services, workers), else prefixed output in the main terminal.
- Open the browser once the frontend responds, except in CI.
- The main terminal shows status, URLs, and crashes, and Ctrl+C kills every process tree and window.
- Clean logs: summarise install noise, never hide errors. Fail fast on missing runtimes or busy ports. Never run pip `--quiet` in a blocking call: stream it, log large downloads and the install phase, print a heartbeat every ~20 s (unpacking PyTorch is silent for minutes), and keep `pip --log .cache/pip-install.log`. Register the launcher's own Ctrl+C handler only after setup, or it pre-empts setup's resume message.

## Fixes

- **First setup "hangs" downloading PyTorch, a rerun completes**: often resolver backtracking from a version cap that conflicts with a transitive dependency (for example `websockets<14` against `langsmith`, which needs `>=15`), hidden by `--quiet`. Fix: remove or widen the cap. Check: `grep "looking at multiple versions" .cache/pip-install.log` is empty, and `pip install --dry-run --ignore-installed -r <reqs>` resolves in one pass.
