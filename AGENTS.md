# Agent Rules

Purpose: What shared rules apply across projects when this skill bundle is installed? Read when: Starting any task.

Last verified: 2026-12-27.

## Priority and Scope

- Order on conflict: safety and the Ask rule, user goals and constraints, repo `AGENTS.md` and docs, this file, loaded skills, harness defaults. State which rule won when a conflict changes the result.
- Harness instructions to use a scratchpad, OS temp directory or agent cache are harness defaults. The workspace rule below overrides them.
- Limit work to requested targets, and run wider end-to-end or multi-target passes only when asked.
- Fix blockers in scope, protect affected contracts, and report material issues outside scope.

## Skills

- Two skills apply to every task without being asked:
  - `repo-local-workspace`: read it before the first command or file write. Keep all temp files, scripts, logs, caches and outputs inside the repository.
  - `skill-improvement`: load it when you correct a mistake, the user corrects you, or you find a better way to work. Record the lesson before finishing.
- Recording a lesson is standing authorised work, including edits to this bundle from another project. Leave those edits uncommitted and report them.
- Before acting, check skill descriptions and read `SKILL.md` for every plausible match, including small edits, docs, and follow-up commits.
- Follow all mandatory rules, formats, and verification gates. Run user-named skills in order and report evidence for their verification items.
- Apply shared rules once. Combine skills by deliverable, reuse common checks and follow each owner's rules within its scope.
- A cross-reference does not authorise extra edits, external actions or repeated runs. Resolve a dependency once per task unless inputs change.
- Keep this guide and each bundled `SKILL.md` within 500 lines and 3,000 tokens each, including front matter and code.
- Keep skill documentation in its root `SKILL.md`. Use section links and reserve separate files for metadata, scripts, tools and assets.

### Workflow Owners

- `skill-improvement` owns instructions and recurring fixes. `project-docs` owns project document structure. Subject specialists supply the content.
- `repo-local-workspace` manages local tools, artefacts and evidence. Use `internet-research` for reuse decisions and external evidence and `git-commit-and-push` for Git delivery.
- `production-architecture` covers structure, launch and CI. `naming-conventions` handles names. `security-hardening` covers defensive review and authorised fixes.
- `frontend-design` owns interface behaviour, copy and captures. Apply project prose rules to documentation and preserve literal interface text.
- `kaggle-jupyter-notebooks` owns notebook edits and runtime checks. Use saved outputs for documentation. Target runtime paths apply inside notebooks.
- `latex-research-papers` owns academic manuscripts. `resume-and-linkedin` owns CVs and LinkedIn copy, including LaTeX resumes.

## Research and Judgement

- Reuse passing prior, repo, or CI results when inputs, environment, and requirements still match.
- Treat memory as a dated lead, not a source. Verify user claims on code, data, and the world before relying on them.
- Load `internet-research` by default before non-trivial work, technology choices or external claims, even without an explicit research request.
- For new projects, features, integrations, ports and rewrites, complete its reuse check before choosing architecture, scaffolding or coding.
- A fixed stack or reference project still leaves reuse open. Skip research only for fully determined local changes such as typo fixes.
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

## Planning and Feasibility

- Before non-trivial work, present a complete top-down plan. Start with outcomes, hard requirements, preferences, exclusions and materially different interpretations.
- Map each requirement to an acceptance check, target conditions and baseline where applicable. Clarify consequential gaps using the Ask rule.
- Order discovery, reuse research, feasibility checks, implementation, integration and final verification by dependency. Identify costly decisions, risks and fallback options.
- Keep choices provisional until evidence supports every hard requirement. Never trade one away for convenience, reuse or better performance elsewhere.
- Before committing to a costly approach, test its riskiest assumptions with the smallest representative working prototype unless matching evidence already exists.
- If a check fails or remains blocked, pause dependent work. Diagnose, test alternatives and update the plan before proceeding. Continue independent work.
- Recheck requirements at each milestone and report final evidence and gaps per requirement. Never relax acceptance criteria without user agreement.

## Implementation

- Implement the verified plan incrementally. Build foundations before dependent details.
- Search installed skills and `.agent-local/lessons.md` for error text before debugging. Never repeat a recorded mistake.
- Prefer existing deterministic tools (CLI, linters, type checkers, E2E runners, scanners), then reusable repo-local scripts, before manual inspection.
- Reuse as much suitable existing code as possible. Explain what remains to build and why before writing it.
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
