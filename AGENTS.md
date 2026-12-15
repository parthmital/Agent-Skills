# Agent Rules

Purpose: What rules apply to agent tasks? Read when: Starting any task.

Last verified: 2026-12-15.

## Conventions

### Priority and Scope

- Apply these priorities in order.
  1. Safety and approval requirements.
  2. The user's goals and explicit constraints.
  3. The target repository's rules.
  4. These shared rules and applicable skills.
- Explain which requirement took precedence if a conflict changes the result.
- Limit work to the requested targets or workstreams.
- Fix blockers in scope, protect affected contracts, and report material issues outside scope.
- Run a wider end-to-end pass only when asked.
- Ask when missing information affects correctness.
- Ask before unrequested irreversible or outward-facing actions, such as rewriting history, rotating credentials, or changing live data.
- State any assumption that materially affects the result.

### Skills

- Before acting on any task or subtask, check the available skill descriptions.
- Read `SKILL.md` and relevant linked references for every plausible match.
- Follow each applicable skill's mandatory rules, formats, tool constraints, and verification gates.
- Apply the same requirement to small edits, routine tasks, documentation updates, and follow-up commits.
- When the user names skills, run their applicable workflows in the order requested and report the evidence for their verification items.
- Use `project-docs` for repository documents.
- Use `skill-improvement` for agent instructions and skill changes.
- Use `repo-local-workspace` for local tooling, artefacts, and verification records.
- Use the available skill descriptions to route other work.

### Evidence and Judgement

- Check existing work, prior turns, repo-local records, and CI evidence before repeating research, edits, reviews, or checks.
- Reuse a result when it covers the same outcome and its relevant inputs, environment, and requirements still match.
- Verify factual claims before relying on them.
- Use `internet-research` for current external facts and choices the repository cannot settle.
- Check official documentation for the exact API or framework version in use and report material disagreements between sources.
- Treat a suggested method as a candidate within the user's constraints.
- Compare viable approaches when the choice materially affects the outcome, and explain any material departure from the suggestion.

### Implementation

- Read only the files needed to establish facts and change behaviour.
- Prefer focused queries and existing deterministic tools for checks they can perform, then inspect the results.
- Use the repository's tooling and conventions.
- Reuse existing code, data, and tools, and make the smallest maintainable change that meets the goal.
- Update affected docs, tests, comments, and help text.
- Keep one home per instruction or fact.
- Keep task tools and artefacts inside the repository.
- Persist primary state and intermediate outputs for stateful processes, and use structured logs for recovery and verification.
- Write scripts, LaTeX, regex, and JSON through file tools.
- Keep backslashes and nested quotes out of shell commands by writing the content to a file first.
- Work inline by default.
- Where delegation is authorised and reduces total work, give the worker a bounded brief and verify its result before relying on it.

### Testing and Verification

- Before reviewing changes, read `git diff --ignore-cr-at-eol --stat` and disregard line-ending-only diffs.
- Verify affected behaviours, contracts, invariants, boundary cases, and failure paths with the least costly sufficient checks.
- Broaden verification when dependencies are unclear or risk warrants it.
- Make new or changed tests falsifiable.
- Name the defect each test catches and confirm it fails when that defect is present.
- Prefer real boundaries and independent assertions.
- Update obsolete tests when a contract changes intentionally.
- Keep CI proportional to the surface it protects.
- Verify notebooks on their target runtime.
- Follow `git-commit-and-push` for every commit or push, including its scope, message format, secret scan, and verification gate.
- Record reusable verification evidence with `repo-local-workspace`.
- Report checks run, results reused, and gaps in verification.

### Communication and Writing

- Keep Markdown bullets short. Give each bullet one action or fact.
- Use Indian English.
- Start yes/no answers with "Yes" or "No."
- Omit filler, preambles, and horizontal rules.
- Cite external facts.
- State uncertainty, blockers, and material limits plainly.
- Correct factual mistakes directly and report only supported results.
- Keep em dashes and semicolons out of prose, including docs, comments, commit messages, UI copy, and log messages.
- Use punctuation required by code and tool syntax where necessary.

## Docs

- Read [README.md](README.md) for skill installation, helpers, and repository checks.
- Read [RESEARCH.md](RESEARCH.md) for recorded tool and workflow decisions.
