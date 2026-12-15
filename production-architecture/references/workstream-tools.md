# Architecture Workstream Tools

- Start with the existing build, test, and CI commands.
- Select tools for the affected stack and evidence gap.
- Use `git ls-files` and `git grep` to inventory entry points, manifests, build files, and shared contracts. [Git command reference](https://git-scm.com/docs/git).

## Clone Scans

- Run the pinned, repo-local `jscpd` against the affected source and its likely peers, from the directory with the intended config.
- Exclude generated and vendored paths and build outputs using project rules.
- Keep checked-in schemas, tests, configuration, and docs in scope when relevant. jscpd v5 respects `.gitignore` by default. [Installation options](https://jscpd.dev/start/installation), [configuration](https://jscpd.dev/reference/config-file), [migration guide](https://jscpd.dev/project/migration).
- Example for a scoped v5 scan.
  - Adjust the path and both minimums to fit the code, then use the same inputs to verify the refactor. [CLI options](https://jscpd.dev/reference/cli).

  ```text
  jscpd --min-lines 4 --min-tokens 30 --reporters console,json --output .agent-local/output/clone-scan src
  ```

- For v5 releases that support them, use `--ignore-identifiers` for renamed clones and `--similarity` for near-miss functions in supported languages.
- Use PMD CPD when the project already runs PMD or its language coverage is a better fit.
- Confirm equivalent behaviour, input contracts, and justified exceptions before merging candidates.
- Inspect repeated policies, schemas, and responsibilities manually. [jscpd similarity guide](https://jscpd.dev/guides/similarity), [PMD CPD](https://pmd.github.io/pmd/pmd_userdocs_cpd.html).

## Structure, Readiness, and Scale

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
- For startup and shutdown, use [local-launch.md](local-launch.md).
- Check health responses with a client such as curl. Use native probes on Kubernetes.
- Use the existing integration runner to assert readiness, failure, and teardown at the process or service boundary. [curl](https://curl.se/docs/manpage.html), [Kubernetes probes](https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/).
- **Performance and capacity.** Use PostgreSQL `EXPLAIN` for query plans and `EXPLAIN ANALYZE` only where executing the statement is appropriate.
- Use k6 thresholds for repeatable load scenarios against an authorised test environment.
- Record the workload, environment, and variance before drawing scaling conclusions. [PostgreSQL EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html), [k6 thresholds](https://grafana.com/docs/k6/latest/using-k6/thresholds/).
- **Documentation.** Follow `project-docs` for changed commands, module boundaries, and recorded exceptions.
