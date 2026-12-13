---
name: production-architecture
description: "Re-architects a whole repository to be production ready, modular, and free of redundancy, with a one-command local launcher and complete end-to-end tests in CI. Use to make a codebase production ready, restructure or deduplicate it, split god files, fix circular imports, organise a monorepo, set up local start (`npm run dev`), CI, or end-to-end, UI, or regression tests, or hunt hidden bugs. Not for vulnerabilities (`security-hardening`)."
---

# Production Architecture

## Overview

The scope is the whole repository: moving, merging, splitting, renaming, and deleting anywhere is in scope, and intended behaviour is proven rather than preserving flawed legacy behaviour or stale tests. Every run re-checks whether the architecture still fits the repo's size and growth, and migrates it if not.

## When to Use

- Whole-repo restructuring, deduplication, modularisation, or production readiness.
- Setting up or fixing local launch (`npm run dev`, `make dev`, start scripts, first-run setup).
- Not for single-file fixes or security audits (`security-hardening`).
- For a whole-repo pass, read both. For a request about one of them alone, follow only that file and restructure nothing:
  - [references/local-launch.md](references/local-launch.md): which launch command fits the stack, and the launcher rules.
  - [references/end-to-end-testing.md](references/end-to-end-testing.md): tests for every screen, control, role, and endpoint, gated in CI. Web apps also use [references/playwright-suite.md](references/playwright-suite.md).

## Process

### Decide

1. Map: manifests, entry points, runtime model, dependency graph, data stores, tests, CI, docs, change hotspots (`git log --stat`). For a large repository, `subagent-delegation` decides whether `research-worker`s map areas and return findings with `path:line`. Decide the architecture yourself.
2. Decide the architecture that fits now and at the next growth stage, researching current patterns and tooling for the stack with `internet-research`. List mismatches with file evidence.
3. Critique the repository as the engineer who must change it next, and save the list as the baseline. Run the tools in Measure first. Inventory duplicates, monoliths, cycles, boundary leaks, gaps against [references/production-checklist.md](references/production-checklist.md), scaling limits, and dead code, files, dependencies, and docs. Leave Git-ignored work areas such as `.agent-local/` alone.
4. Design the target: single-responsibility modules with small public APIs, allowed dependency directions, and where new code goes. Keep the language and framework unless they are the problem.

### Measure

Run before step 3 and again at the end, and report both results. Save the output to `.agent-local/output/<task>/`:

| Question                 | Tool                                                                    |
| ------------------------ | ----------------------------------------------------------------------- |
| Size per language        | `scc`                                                                   |
| Files that change most   | `git log --format= --name-only`, sorted and counted                     |
| Long, complex functions  | `lizard`                                                                |
| Clones                   | `jscpd`                                                                 |
| Unused code and packages | `knip` (JavaScript, TypeScript), `vulture` (Python)                     |
| Cycles and wrong imports | `dependency-cruiser` (JavaScript, TypeScript), `import-linter` (Python) |
| Name styles              | `count_name_styles.py` from `naming-conventions`                        |

### Migrate

5. Migrate in phases that each leave the repo green. Cover risky, untested external boundaries with behavioural tests before restructuring them ([references/end-to-end-testing.md](references/end-to-end-testing.md) for the user-facing ones), then update or delete tests tied to discarded internals. A mechanical phase (moves, renames, import rewrites) may go to `task-worker`s with disjoint file scopes and the phase's checks as their done-when check. Check each phase's checks and diff stat before starting the next.
6. Enforce boundaries with tooling (`dependency-cruiser` or `eslint-plugin-boundaries`, `import-linter`, ArchUnit, Nx, Go `internal`) and a clone detector inside the repository's existing check command and one lean CI workflow, without sprawling multi-job pipelines.
7. Prove every behaviour with [references/end-to-end-testing.md](references/end-to-end-testing.md), gated in the same CI workflow.
8. Write `ARCHITECTURE.md` from the `project-docs` template, recording allowed duplication exceptions and growth signals for the next pass. Update docs referencing moved paths.

## Zero Redundancy

Every piece of logic, data shape, and config has one home. Run the clone detector at a low threshold, then search manually for near clones, semantic duplicates (different code, same job), types or schemas repeated across layers or languages (derive from one source), repeated literals, limits, messages, and regexes, duplicated config, Dockerfiles, and CI jobs, repeated components, styles, test setup, and fixtures, several libraries or versions for one job, and docs repeating other docs or code.

Merge into one named abstraction in the lowest module all callers may depend on, parameterise real variation, and delete the copies without forwarding wrappers. Allowed exceptions, each recorded in `ARCHITECTURE.md`: generated code (dedupe its input), applied migrations, vendored code, literal expected values in tests, separately versioned public contracts that cannot share a package or codegen, and Kaggle notebooks, which stay self-contained (shared code defined once per notebook, early).

## Modularity

- One reason to change per file, class, function, and module. Split mixed concerns or abstraction levels.
- Small explicit public API per module, internals private.
- Acyclic dependencies pointing from volatile details (UI, transport, persistence, vendors) towards domain rules.
- Thin entry points, with side effects (IO, network, time, env, globals) behind interfaces at the edges.
- Names per `naming-conventions`: no `utils`, `helpers`, `common`, or `misc` drawers. Name shared code by responsibility.
- Organise feature-first, domain-first, layer-first, or as packages, whichever matches how changes flow.
- Notebooks: one job per cell. Move logic into `.py` modules only for non-Kaggle notebooks with a matching package.
- Split into services only on evidence (independent scaling, ownership, fault isolation), but keep modules extractable.

## Rules

- Move and rename with tooling, and update every import, config, script, CI file, and doc. After a scripted split, check that every dynamic `import()` path resolves and that every `this.method()` call exists on its own class: lint, build, and unit tests pass with either one broken.
- Delete superseded code in the same phase. Shims only for external consumers of a published API, marked deprecated.
- Change dependencies via the package manager, never by editing lockfiles.
- When design or contracts change, update, move, or delete obsolete tests rather than contorting production code or adding internal shims, and never weaken assertions to hide a bug.
- Ask before changing published APIs, public URLs, live database schemas, or deployment topology.

After changing this skill, run the prompts in [evals/evals.json](evals/evals.json) (`skill-improvement`, step 7).

## Examples

Bad target: `Split the app into microservices and add a utils package for shared code.` (no evidence, a drawer module)

Good target (illustrative):

```text
Shape now: one Express app, 61 files, routes call SQL directly, 4 near-identical pagination helpers, a cycle between orders/ and users/.
Target: modular monolith. src/domain/<feature>/ (rules, no IO), src/http/ (routes), src/db/ (repositories). Dependencies point http -> domain <- db.
Phase 1: characterisation tests for orders and users. Phase 2: extract repositories, break the cycle. Phase 3: one paginate() in src/db/pagination.ts, delete 4 copies.
Enforced by: dependency-cruiser rules in npm run lint, jscpd in CI.
Growth signal for the next pass: a team needing independent deploys, or one domain over about 40 files.
```

## Common Rationalisations

| Rationalisation                                                   | Reality                                                                                   |
| ----------------------------------------------------------------- | ----------------------------------------------------------------------------------------- |
| "These two functions differ slightly, so they are not duplicates" | Parameterise the variation. Near clones drift apart.                                      |
| "I'll keep the old path as a wrapper"                             | Forwarding wrappers are duplication with extra steps.                                     |
| "Old tests broke, so keep the legacy code"                        | Stale tests reflect the old design. Update or remove them unless a public contract binds. |
| "A `utils` file is fine for now"                                  | Drawers grow into the next monolith.                                                      |
| "We should split into microservices"                              | Only on evidence. Modular code is enough until then.                                      |

## Red Flags

- A phase that leaves the build or tests red.
- Risky boundaries restructured without behavioural tests, or trivial/mock-heavy tests added for padding.
- Internal shims or workarounds added to appease stale tests.
- Clone detector findings left without a recorded exception.
- Primary state, sessions, queues, or dev or test stores held only in process memory without a persistent, logged store.

## Verification

- [ ] All available checks run after each phase, with results and anything unverified stated.
- [ ] Report: current shape and misfits with file references, target module map and rules, per-phase moves, merges, splits, and deletions with before and after file and line counts, duplicates removed and exceptions kept.
- [ ] Every item in the baseline critique closed as fixed, or kept with a reason.
- [ ] The Verification list of [references/end-to-end-testing.md](references/end-to-end-testing.md) is done, with its coverage figure.
- [ ] The launch command verified on a fresh and a repeat run, with no leftover processes or ports, and the OS stated.
- [ ] `ARCHITECTURE.md` matches the code.
