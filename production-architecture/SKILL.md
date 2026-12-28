---
name: production-architecture
description: Improves software structure and operational workflows. Use for modularisation, dependency cycles, dead code, deduplication, monorepo structure, startup tooling, CI, end-to-end tests, production readiness, or measured scaling work.
---

# Production Architecture

## Process

1. Select the affected workstream: structure, deduplication, local launch, CI, tests, or scaling. Inspect shared boundaries it can affect.
2. Identify the boundary or behaviour the change must preserve and the evidence that would show success.
   - Reuse existing tools and reports.
   - For evidence gaps, choose a check from [Architecture Workstream Tools](#architecture-workstream-tools).
3. Keep the stack and public contracts unless the user approves a change.
4. Validate affected boundaries and workflows. Reuse checks for unchanged inputs across phases.
5. Update architecture notes or commands when the change makes them stale.

## Zero Redundancy

- Give each rule, data shape, and config one home.
- Use `jscpd` for token-based copy/paste detection.
  - Run the fixed [clone scan](#clone-scans). Also check for:
  - Near clones and semantic duplicates (different code doing the same job)
  - Repeated schemas or types across layers (derive from one source of truth)
  - Repeated literals, limits, messages, regexes, config, Dockerfiles, and CI steps
  - Repeated UI components, styles, test fixtures, or multiple libraries for one job
  - Docs repeating other docs or code
- Merge into one named abstraction in the lowest valid dependency layer, parameterise real variation, and delete copies without forwarding wrappers.
- Remove every detected clone, however small, including in tests, config and docs. Never keep one as intentional, acceptable, readable or not worth merging.
- Only generated output, vendored code, applied migrations and notebooks that must run alone are out of scope.
- If removing a clone would break behaviour or a public contract, leave the task open, list the clone and ask the user.

## Modularity

- One reason to change per file, class, function, and module. Split mixed concerns or abstraction levels.
- Small explicit public API per module, keeping internals private.
- Acyclic dependencies pointing from volatile details (UI, transport, persistence, vendors) toward domain rules.
- Thin entry points with side effects (IO, network, time, env, globals) behind interfaces at the edges.
- Name per `naming-conventions`: no `utils`, `helpers`, `common`, or `misc` drawers, naming shared code by responsibility.
- Organise feature-first, domain-first, layer-first, or as packages, matching how changes flow.
- Keep modules extractable so services can be split when justified by the scale criteria below.

## Production Readiness, E2E Testing, and Scale

- **Tests and CI.** Cover critical user journeys and affected contracts with the lowest effective test layer.
- Use real builds for E2E, and persist test data when persistence is part of the contract.
- Keep supported screen, input, and platform coverage. Add browser or native UI automation only for material gaps. Capture failure diagnostics when useful.
- **Launch.** Follow [Local Launch](#local-launch) for startup tasks.
- **Resilience.** Address the relevant risk: startup validation, timeouts, retries, shutdown, structured logs, migrations, transactions, indexes, or health checks.
- **Scale.** Use measurements.
- Fix unbounded queries, N+1, or slow work at its source.
- Split services only when independent scaling, ownership, or fault isolation calls for it.

- Build and run every test target before refactoring. Targets that CI never builds are often broken, so record that baseline first.

## Rules

- Move and rename with language tooling, updating every import, config, script, CI file, and doc.
- Delete superseded code in the same phase. Add shims only for external consumers of a published API, marked deprecated.
- Update dependencies via the package manager, never by hand-editing lockfiles.
- Apply the shared Ask rule to API, URL, live schema and deployment changes.

## Local Launch

- Reuse the existing root command, runtime, and task runner. Support the platforms the project targets.
- Consolidate launchers when it removes an actual maintenance burden. Avoid adding a runtime solely for orchestration.
- Validate an existing Compose model with `docker compose config --quiet`.
- Start it with `docker compose up --wait` when the installed version supports it.
- Pair readiness with the project's health check. [Compose config](https://docs.docker.com/reference/cli/docker/compose/config/), [Compose up](https://docs.docker.com/reference/cli/docker/compose/up/).

### Choosing the Native Launcher Command

- Match the existing runtime and lockfile. Use the project's dev task (`npm run dev`, `pnpm dev`, `bun run dev` or `yarn dev`).
- For Python use `uv run dev`, `python scripts/dev.py`, `just dev` or `make dev`.
- Else use the native runner such as `go run ./cmd/dev` or `cargo run`.
- Reuse orchestration for multi-process apps or one cross-platform script in the primary language.

### Reliability Rules

- **Setup when required.** Reuse healthy local environments and existing config.
  - If provisioning is in scope, initialise missing config and dependencies and persist a success marker keyed to their inputs.
  - Repeat runs skip setup unless a lockfile hash changed or the environment is broken.
- **No manual activation required:** invoke repo-local interpreters and binaries directly (for example `.venv/bin/python` or `.venv/Scripts/python`, `node_modules/.bin/...`).
- Write each setup stamp only after its step succeeds.
- Handle `SIGINT` and `SIGBREAK` during setup. Print `"Run Again to Resume"` on interruption.
- Repair broken repo-local environments. Preserve user data and ask before destructive replacement.
- **Process supervision and clean teardown:**
  - Give each long-running process (frontend, backend, services, workers) a titled terminal window or clearly prefixed output in the main terminal.
  - Print service status, URLs, and crash diagnostics in the main terminal.
  - Register a shutdown handler after setup so `Ctrl+C` terminates every child process tree and frees every port cleanly.
- Summarise noisy installs while keeping errors visible.
- Fail early for missing runtimes or occupied ports.
- Open the browser only for an interactive launch that expects it.

### Stack-Specific Pitfalls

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

## Architecture Workstream Tools

- Start with the existing build, test, and CI commands.
- Select tools for the affected stack and evidence gap.
- Use `git ls-files` and `git grep` to inventory entry points, manifests, build files, and shared contracts. [Git command reference](https://git-scm.com/docs/git).

### Clone Scans

- Run the pinned, repo-local `jscpd` against the affected source and its likely peers, from the directory with the intended config.
- Exclude only the out-of-scope files listed in [Zero Redundancy](#zero-redundancy).
- Keep checked-in schemas, tests, configuration, and docs in scope. jscpd v5 respects `.gitignore` by default. [Installation options](https://jscpd.dev/start/installation), [configuration](https://jscpd.dev/reference/config-file), [migration guide](https://jscpd.dev/project/migration).
- Change only the path in this v5 scan. It exits 1 on any clone or an empty scan. [CLI options](https://jscpd.dev/reference/cli).

  ```text
  jscpd --min-lines 4 --min-tokens 30 --max-lines 1000000 --max-size 100mb --ignore-identifiers --exit-code=1 --fail-on-empty --reporters console,json --output .agent-local/output/clone-scan src
  ```

- Never loosen a scan to pass. Do not raise minimums or `--threshold`, lower size caps, or narrow paths or formats.
- Do not add ignores, baselines, skip flags or ignore comments.
- Keep stricter project limits. Remove looser limits and suppressions from the project's jscpd config and CI.
- Use `--similarity` for near-miss functions in supported languages.
- Confirm equivalent behaviour and input contracts when merging.
- Inspect repeated policies, schemas, and responsibilities manually. [jscpd similarity guide](https://jscpd.dev/guides/similarity).

### Structure, Readiness, and Scale

- **Dead code and boundaries.** Use Knip for unused JS/TS files, exports, and dependencies, or Vulture for Python candidates.
- Use dependency-cruiser for JS/TS import rules and cycles, or Import Linter for Python import boundaries.
- Confirm dynamic entry points and registrations against the build before removal. [Knip](https://knip.dev/), [Vulture](https://github.com/jendrikseipp/vulture), [dependency-cruiser](https://github.com/sverweij/dependency-cruiser), [Import Linter](https://import-linter.readthedocs.io/en/stable/).
- **Changes.** Use the naming skill's language-aware rename or the stack's existing codemod and package manager.
- Diff imports, callers, public schemas, and lockfiles.
- Run the project's type checker, build, and contract tests where affected.
- The interface owner decides whether a contract change is acceptable.
- **CI and user journeys.** Use actionlint for GitHub Actions workflow syntax and expressions.
- Use the existing E2E runner or Playwright for browsers.
- Use Playwright's experimental Electron API for Electron.
- For native apps, use Appium with a driver for the target platform.
- Use a real build and controlled fixtures. [actionlint](https://github.com/rhysd/actionlint), [Playwright](https://playwright.dev/docs/test-use-options), [Electron API](https://playwright.dev/docs/api/class-electron), [Appium](https://appium.io/docs/en/latest/).
- For startup and shutdown, use [Local Launch](#local-launch).
- Check health responses with a client such as curl. Use native probes on Kubernetes.
- Use the existing integration runner to assert readiness, failure, and teardown at the process or service boundary. [curl](https://curl.se/docs/manpage.html), [Kubernetes probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/).
- **Performance and capacity.** Use PostgreSQL `EXPLAIN` for query plans and `EXPLAIN ANALYZE` only where executing the statement is appropriate.
- Use k6 thresholds for repeatable load scenarios against an authorised test environment.
- Record the workload, environment, and variance before drawing scaling conclusions. [PostgreSQL EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html), [k6 thresholds](https://grafana.com/docs/k6/latest/using-k6/thresholds/).
- **Documentation.** Follow `project-docs` for changed commands, and module boundaries.

## Verification

- [ ] For deduplication, the fixed scan exits 0 with zero clones and no loosened setting. Otherwise report the task as incomplete.
- [ ] Record the affected boundary check, such as import rules, contract tests, clone scans, or same-workload measurements.
- [ ] For startup changes, verify readiness and the affected lifecycle paths. Check fresh and repeat runs if provisioning or teardown changed.
- [ ] Check affected CI configuration and architecture notes against the resulting workflow.
