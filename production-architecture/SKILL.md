---
name: production-architecture
description: Improves software structure and operational workflows. Use for modularisation, dependency cycles, dead code, deduplication, monorepo structure, startup tooling, CI, end-to-end tests, production readiness, or measured scaling work.
---

# Production Architecture

## Process

1. Select the affected workstream: structure, deduplication, local launch, CI, tests, or scaling. Inspect shared boundaries it can affect.
2. Identify the boundary or behaviour the change must preserve and the evidence that would show success. Reuse existing tools and reports. For evidence gaps, choose a check from [references/workstream-tools.md](references/workstream-tools.md).
3. Change only the relevant modules, operational paths, or checks. Keep the stack and public contracts unless the user approves a change.
4. Validate affected boundaries and workflows. Reuse checks for unchanged inputs across phases.
5. Update architecture notes or commands when the change makes them stale.

## Zero Redundancy

- Give each rule, data shape, and config one home.
- Use `jscpd` for token-based copy/paste detection when the project has no suitable clone scanner. Set `--min-lines` and `--min-tokens` for the smallest useful clone and review the reported spans. See [the clone scan options](references/workstream-tools.md#clone-scans). Also check for:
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
- Keep modules extractable so services can be split when justified by the scale criteria below.

## Production Readiness, E2E Testing, and Scale

- **Tests and CI.** Cover critical user journeys and affected contracts with the lowest effective test layer. Use real builds for E2E, and persist test data when persistence is part of the contract.
- Keep supported screen, input, and platform coverage. Add browser or native UI automation only for material gaps. Capture failure diagnostics when useful.
- **Launch.** Follow [references/local-launch.md](references/local-launch.md) for startup tasks.
- **Resilience.** Address the relevant risk: startup validation, timeouts, retries, shutdown, structured logs, migrations, transactions, indexes, or health checks.
- **Scale.** Use measurements. Fix unbounded queries, N+1, or slow work at its source. Split services only when independent scaling, ownership, or fault isolation calls for it.

## Rules

- Move and rename with language tooling, updating every import, config, script, CI file, and doc.
- Delete superseded code in the same phase. Add shims only for external consumers of a published API, marked deprecated.
- Update dependencies via the package manager, never by hand-editing lockfiles.
- Ask before changing published APIs, public URLs, live database schemas, or deployment topology.

## Verification

- [ ] Record the focused check for the affected boundary, such as passing import rules, contract tests, clone comparisons, or measurements on the same workload.
- [ ] For startup changes, verify readiness and the affected lifecycle paths. Check fresh and repeat runs if provisioning or teardown changed.
- [ ] Check affected CI configuration and architecture notes against the resulting workflow.
