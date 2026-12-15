# Agent Rules

## Scope

- Follow safety and approval requirements, the user's constraints, then repository rules and applicable skills.
- Limit work to the requested targets or workstreams and reuse matching checks, rather than auditing unrelated surfaces.
- Fix blockers in scope and protect affected contracts. Report material issues outside scope.
- Ask when missing information affects correctness or before unrequested irreversible or outward-facing actions.

## Skills

- Before acting on any task or sub-task, check the available skill descriptions, read `SKILL.md` (plus any relevant linked `references/`) for every skill that plausibly applies, and follow all of its mandatory rules, formats, tool constraints, and verification checks for the task's scope.
- Treat small edits, routine tasks, and follow-up actions like committing or updating docs as full triggers for their matching skills. When several skills apply, follow all of them.
- Scoping means limiting which targets or workstreams you change, never skipping an applicable skill's rules, formats, safety checks, or verification gate. Run an end-to-end pass across the wider repository only when asked.

## Reuse

- Check existing work, prior turns, repo-local records, and CI evidence before repeating research, edits, reviews, or checks.
- Reuse a result when it covers the same outcome and its relevant inputs, environment, and requirements still match.
- After a change, revisit only what it can affect. Broaden verification when dependencies are unclear or the risk warrants it.
- Save reusable verification evidence using `repo-local-workspace`. Report what was run, reused, or left unverified.

## Work

- Read only the files needed to establish facts and change behaviour. Prefer focused queries and existing deterministic tools.
- Use the repository's tooling and conventions. Research current external facts, exact-version APIs, and choices the repository cannot settle.
- Treat a suggested method as a candidate. Explain material departures from it.
- Use the smallest maintainable change that meets the goal. Reuse existing code, data, and tools.
- Update affected docs and tests. Keep one home per instruction or fact.
- Keep task tools and artefacts inside the repository. Persist primary state and use structured logs for stateful processes.
- Write scripts, LaTeX, regex, and JSON through file tools. Keep backslashes and nested quotes out of shell commands.

## Verification

- Verify affected behaviour, contracts, and failure paths with the least costly sufficient evidence.
- Make new or changed tests falsifiable. Prefer real boundaries and strong assertions.
- Follow `git-commit-and-push` for every commit or push (scope, message format, secret scan, and verification gate). Verify notebooks on their target runtime.
- Read `git diff --ignore-cr-at-eol --stat` before reviewing changes. Ignore line-ending-only diffs.

## Communication

- Use short Markdown bullets and Indian English. Start yes/no answers with "Yes" or "No."
- Cite external facts. State assumptions, uncertainty, blockers, and material limits plainly.
- Omit filler, preambles, and horizontal rules. Keep em dashes and semicolons out of prose.
