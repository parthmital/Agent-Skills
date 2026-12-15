---
name: production-architecture
description: Re-architects a whole repository to be production ready, scalable, modular, and free of redundancy, with complete end-to-end (E2E) tests in CI and a stack-native single-command local launcher. Use when the user asks to make a codebase production ready, scalable, modular, or maintainable, restructure or re-architect a repo, deduplicate, split god files, fix circular imports or spaghetti code, organise a monorepo, add E2E tests to CI, or set up or fix local startup. Broad and structural, not surgical. Vulnerabilities belong to `security-hardening`.
---

# Production Architecture

## Overview

The scope is the whole repository: moving, merging, splitting, renaming, and deleting anywhere is in scope, proving intended behaviour rather than preserving flawed legacy structure or stale tests. Every run re-checks whether the architecture fits the repo's size and growth, enforces boundaries and complete E2E tests in CI, and provides one stack-native local startup command without introducing extraneous runtimes.

## When to Use

- Whole-repo restructuring, deduplication, modularisation, or production readiness.
- Adding complete end-to-end (E2E) verification to the repository check command and CI pipeline.
- Setting up or fixing single-command local launch (using the repository's existing stack, never adding Node.js just for startup).
- Not for single-file fixes or security audits (`security-hardening`).
- Read [references/local-launch.md](references/local-launch.md) before creating or changing local startup tooling.

## Process

1. **Map:** manifests, entry points, runtime model, dependency graph, data stores, tests, CI, docs, and change hotspots (`git log --stat`). For large repositories, `subagent-delegation` decides whether workers map areas and return findings with `path:line`. Decide the architecture yourself.
2. **Decide** the target architecture for current and next-stage growth, researching current stack patterns and tooling with `internet-research`. List misfits with file evidence.
3. **Inventory with deterministic tools first:**
   - Run clone detectors (`jscpd`, PMD CPD, `pylint --enable=duplicate-code`).
   - Run dead-code and unused-dependency detectors (`knip`, `vulture`, `cargo-udeps`, `go vet` / `staticcheck`) and boundary/cycle analysers.
   - Record monoliths, cycles, boundary leaks, production gaps, scaling limits, and dead files/dependencies/docs. Leave Git-ignored work areas such as `.agent-local/` alone.
4. **Design the target:** single-responsibility modules with small public APIs, allowed dependency directions, and clear placement for new code. Keep the repository's existing language and framework unless they are the blocker.
5. **Migrate in phases** that each leave the build and tests green:
   - Cover risky, untested external boundaries with behavioural tests before restructuring.
   - Update or delete tests tied to discarded internals when contracts intentionally change.
   - Check checks and `git diff --ignore-cr-at-eol --stat` after each phase.
6. **Enforce in one check command and lean CI:**
   - Wire formatter, linter, type checker, boundary checker (`dependency-cruiser`, `eslint-plugin-boundaries`, `import-linter`, ArchUnit, Nx, Go `internal`), clone/dead-code checks, unit/integration tests, **complete E2E tests**, and build into the repository's check command and one lean CI workflow.
   - Keep CI jobs minimal and proportional without sprawling multi-job pipelines.
7. **Write `ARCHITECTURE.md`** from the `project-docs` template, recording allowed duplication exceptions, local launch command, E2E coverage, and growth signals. Update docs referencing moved paths.

## Zero Redundancy

- Every piece of logic, data shape, and config has one home.
- Audit with deterministic clone and dead-code tools at low thresholds, then check manually for:
  - Near clones and semantic duplicates (different code doing the same job)
  - Repeated schemas or types across layers (derive from one source of truth)
  - Repeated literals, limits, messages, regexes, config, Dockerfiles, and CI steps
  - Repeated UI components, styles, test fixtures, or multiple libraries for one job
  - Docs repeating other docs or code
- Merge into one named abstraction in the lowest valid dependency layer, parameterise real variation, and delete copies without forwarding wrappers.
- Allowed exceptions (recorded in `ARCHITECTURE.md`): generated code (dedupe its source), applied migrations, vendored code, literal expected values in tests, separately versioned public contracts, and self-contained Kaggle notebooks.

## Modularity

- One reason to change per file, class, function, and module. Split mixed concerns or abstraction levels.
- Small explicit public API per module, keeping internals private.
- Acyclic dependencies pointing from volatile details (UI, transport, persistence, vendors) toward domain rules.
- Thin entry points with side effects (IO, network, time, env, globals) behind interfaces at the edges.
- Name per `naming-conventions`: no `utils`, `helpers`, `common`, or `misc` drawers, naming shared code by responsibility.
- Organise feature-first, domain-first, layer-first, or as packages, matching how changes flow.
- Split into services only on evidence (independent scaling, ownership, fault isolation) while keeping modules extractable.

## Production Readiness, E2E Testing, and Scale

- **Complete E2E tests in CI:**
  - Every application includes an end-to-end test suite executed in CI against the real built application (never mocked internals).
  - Interactive UIs: headless browser or native UI automation (such as Playwright, Cypress, WebDriver, Maestro, or Appium) covering **every screen, route, interaction, component, tab, modal/drawer, form, button, click, and keyboard flow**, asserting visible DOM/UI outcomes, persisted state, and zero console or runtime errors.
  - APIs, CLIs, and headless services: real end-to-end user workflows against persistent test stores verifying contracts, error paths, and side effects.
  - Capture failure diagnostics (traces, screenshots, logs) in CI on failure only so runs stay fast.
- **Stack-native single-command launch:** provide one cross-platform startup command using the repository's own runtime or task runner per [references/local-launch.md](references/local-launch.md), never adding Node.js or another runtime solely for orchestration.
- **Configuration and resilience:** validate env config at startup with `.env.example`, handle errors consistently at boundaries without leaking internals, emit structured logs with correlation IDs, and wire health checks, timeouts, idempotent retries, graceful shutdown, versioned migrations, transactions, and query indexes.
- **Persistent state:** store primary state, sessions, job queues, and dev/test stores in a real database or on disk with structured logs, never solely in process memory (such as module-level maps or SQLite `:memory:`). In-memory caches are allowed only as logged read-through caches backed by persistent state with explicit invalidation.
- **Real limits only:** keep handlers stateless, prevent N+1 or unbounded queries with pagination/batching, offload slow/bursty work, and keep pinned runtimes, committed lockfiles, and clean-clone setup docs.

## Rules

- Move and rename with language tooling, updating every import, config, script, CI file, and doc.
- Delete superseded code in the same phase. Add shims only for external consumers of a published API, marked deprecated.
- Update dependencies via the package manager, never by hand-editing lockfiles.
- Update or delete obsolete tests when contracts intentionally change instead of adding internal shims, and never weaken assertions to hide bugs.
- Ask before changing published APIs, public URLs, live database schemas, or deployment topology.

## Examples

Bad target: `Split the app into microservices, add a utils package, and add package.json to run npm run dev for this Python backend.` (ungrounded split, drawer module, gratuitous Node.js dependency)

Good target (illustrative):

```text
Shape now: 61-file modular web app, routes call SQL directly, 4 pagination clones, cycle between orders/ and users/, no E2E tests in CI.
Target: modular monolith (domain/ rules with no IO, transport/ routes, db/ repositories; transport -> domain <- db).
Phase 1: add behavioural and Playwright E2E coverage across all screens, tabs, forms, and buttons.
Phase 2: extract repositories, break cycle, consolidate one paginate() helper and delete 4 copies.
Enforced by: boundary linter, knip/jscpd, and Playwright E2E suite in one lean CI workflow; native dev command launches stack without extra runtimes.
```

## Common Rationalisations

| Rationalisation                                     | Reality                                                                                    |
| --------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| "Unit tests cover it, skip E2E in CI"               | E2E tests catch broken routes, buttons, tabs, wiring, and UI regressions unit tests miss.  |
| "Add Node.js so `npm run dev` works everywhere"     | Use the repository's native stack or task runner, never adding a runtime just for startup. |
| "These two functions differ slightly, so keep both" | Parameterise variation. Near clones diverge and multiply bugs.                             |
| "Keep the old path as a wrapper"                    | Forwarding wrappers are duplication with extra indirection.                                |
| "Old tests broke, so keep legacy internals"         | Update or remove stale tests on contract changes instead of polluting production code.     |
| "A `utils` file is fine for now"                    | Drawers become the next monolith. Name by responsibility.                                  |

## Red Flags

- Adding Node.js, Python, or another runtime solely to run a dev launcher.
- CI pipeline missing complete E2E coverage of screens, routes, tabs, buttons, clicks, and core flows.
- A phase leaving lint, build, unit tests, or E2E tests red.
- Clone or dead-code detector findings left without a recorded exception.
- Primary state, sessions, queues, or dev/test stores held only in process memory.

## Verification

- [ ] Deterministic inventory run (clone, dead-code, boundary checks) and all checks run after each phase.
- [ ] Complete E2E test suite covers every screen, interaction, component, tab, button, and flow, and passes in the local check command and CI.
- [ ] Stack-native single-command local launcher verified on fresh and repeat runs with no added runtime, no leftover processes/ports, and OS stated.
- [ ] Report lists current misfits (`path:line`), target module map, per-phase changes with file/line counts, duplicates removed, and kept exceptions.
- [ ] `ARCHITECTURE.md` matches the code.
