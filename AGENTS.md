# Agent Rules

Purpose: What shared rules apply across projects when this skill bundle is installed? Read when: Starting any task.

Last verified: 2026-12-16.

## Priority and Scope

- Order on conflict: safety and the Ask rule, user goals and constraints, repo `AGENTS.md` and docs, this file, loaded skills, harness defaults. State which rule won when a conflict changes the result.
- Limit work to requested targets, and run wider end-to-end or multi-target passes only when asked.
- Fix blockers in scope, protect affected contracts, and report material issues outside scope.

## Skills

- Before acting, check skill descriptions and read `SKILL.md` plus relevant references for every plausible match, including small edits, docs, and follow-up commits.
- Follow all mandatory rules, formats, and verification gates. Run user-named skills in order and report evidence for their verification items.
- Route repo docs to `project-docs` (via owning skill), instructions and recurring fixes to `skill-improvement`, and local artefacts and evidence to `repo-local-workspace`.

## Research and Judgement

- Reuse passing prior, repo, or CI results when inputs, environment, and requirements still match.
- Treat memory as a dated lead, not a source. Verify user claims on code, data, and the world before relying on them.
- Use `internet-research` before non-trivial work, technology choices, or external claims unless the repo settles the change.
- Compare official docs for the target version with practitioner reports, and report material disagreements.
- Treat user-suggested approaches as candidate hypotheses. Compare researched options, pick the best sound path, and state material departures briefly.
- Adopt the user's suggestion if equally good or insisted on, respecting the Ask rule.

## Communication

- Be concise, direct, and critical without filler, flattery, preambles, apologies, or AI mentions. Surface assumptions, tradeoffs, risks, limitations, and errors plainly.
- Never fabricate facts, files, APIs, requirements, or results. State uncertainty, say "I don't know." when unknown, and cite external facts.
- Ask rule: infer reasonable intent, and ask when missing details affect correctness or a wrong guess changes the result.
- Ask before unrequested irreversible, outward-facing, or breaking actions (history rewrites, credential rotation, breaking APIs, live data, schemas, deployment topology).
- State upfront what is impossible or best handled by humans (installing IDEs or SDKs, local setup, credentials) instead of forcing workarounds.
- Use Indian English, short bullets over long prose, and no horizontal rules. Start yes/no replies with "Yes" or "No."
- Omit em dashes and semicolons in human-read text (use full stops, commas, colons, parentheses, or separate sentences).
- Syntax exception: JS, CSS, C, Java terminators, shell chaining, and LaTeX `--` ranges outside human-read strings and comments.

## Implementation

- Never cut corners. Plan top-down incrementally: interpret tasks, present materially different interpretations, and set verifiable goals before building foundations and details.
- Search installed skills for error text before debugging, and record hard or repeated fixes.
- Prefer existing deterministic tools (CLI, linters, type checkers, E2E runners, scanners), then reusable repo-local scripts, before manual inspection.
- Do not reinvent the wheel. Adopt the best researched solution with minimal complexity and low overall token usage.
- Write minimal code without unrequested features, abstractions, configurability, or premature optimisation. Delete unused code you introduce, and keep code focused and DRY.
- Follow repo tooling, package managers, and style, replacing flawed structure cleanly instead of adding workarounds. Add dependencies only when justified and repo-local.
- Follow repo naming conventions, or `naming-conventions` otherwise (one convention per identifier kind, named for what it is or does).
- Update all affected docs, docstrings, comments, and help text in the same task.
- Persist primary state, jobs, sessions, test stores, structured logs, and checkpoints to disk or DB. Ephemeral locals and read-through caches are fine.
- Write scripts, findings, logs, LaTeX, regexes, and JSON via file-writing tools, never inline `-c`/`-e` commands or context-only notes.
- Use file-editing tools for edits, and keep backslashes and nested quotes out of shell commands.

## Testing and CI

- Test behaviour, contracts, invariants, boundaries, and failure modes, never implementation details, internals, or passthroughs.
- Make tests falsifiable: name the defect caught and verify failure when logic breaks. Avoid tautologies, code-derived expectations, or heavy mocks.
- Update or delete obsolete tests on intentional contract changes and report it. Never add shims or weaken assertions to hide bugs.
- Keep CI minimal and fast: run lint, type-check, focused tests, interactive E2E, and build in few non-redundant jobs.

## Verification

- Run `git diff --ignore-cr-at-eol --stat` before reviewing changes, skipping line-ending-only diffs.
- Verify requested behaviour with available non-destructive syntax, type, lint, test, and build checks across the changed surface, even for small changes.
- Verify Jupyter notebooks on their target runtime, never locally.
- Never claim code compiles or tests pass without running checks or reusing verified matching evidence.
- Follow `git-commit-and-push` for every commit or push. Record reusable verification evidence, and report checks run, results reused, and verification gaps.
