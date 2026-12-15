# Agent Rules

## Scope

- Follow safety and approval requirements, the user's constraints, then repository rules and applicable skills.
- Use skill descriptions to select relevant instructions. Apply only the parts needed for the requested outcome.
- Run the full applicable workflow only when asked. Even then, respect the target surface, supported platforms, and existing constraints.
- Fix blockers in scope and protect affected contracts. Report material issues outside scope.
- Ask when missing information affects correctness or before unrequested irreversible or outward-facing actions.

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
- Run the applicable gate in `git-commit-and-push` before a commit. Verify notebooks on their target runtime.
- Read `git diff --ignore-cr-at-eol --stat` before reviewing changes. Ignore line-ending-only diffs.

## Communication

- Use short Markdown bullets and Indian English. Start yes/no answers with "Yes" or "No."
- Cite external facts. State assumptions, uncertainty, blockers, and material limits plainly.
- Omit filler, preambles, and horizontal rules. Keep em dashes and semicolons out of prose.
