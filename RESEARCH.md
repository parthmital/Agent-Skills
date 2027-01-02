# Research

Purpose: Record evidence behind decisions that may need revisiting. Read when: Revisiting a repository convention or tool choice.
Last verified: 2027-01-02.

## Ambition by Default (2027-01-02)

- **Problem.** On a game remake, an agent proposed mods and omitted modern rendering features until the user named decompilation and each feature.
- **Causes.** The guide asked for minimal code without unrequested features. The reuse check preferred the least new code and maintenance effort.
- **Evidence.** Anthropic advises requesting extra work explicitly, because models may not infer it from vague prompts. It also recommends explaining why. [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices).
- **Decision.** [Ambition](AGENTS.md#ambition) ranks options by final quality and expands vague goals into the state of the art.
- **Trade-off.** The same source warns that some models overengineer. Narrow requests stay narrow, and simplicity still governs code.

## Always-On Workspace and Lessons (2026-12-27)

- **Problem.** Agents wrote to OS temp and global caches, and rarely loaded `skill-improvement`.
- **Evidence.** In 33 local Codex sessions, 26 read the workspace skill and 8 read `skill-improvement`. All 8 were in this repository.
- Of 17 sessions in other projects, 14 had failed commands and none loaded `skill-improvement`.
- **Causes.** The old description covered only instruction authoring. Scope rules also discouraged edits to shared skills from other projects.
- Harness prompts name a temp scratchpad, and shells inherit OS temp variables. A skill cannot change either.
- **Decision.** Widen both descriptions, state the rules in the shared guide and enforce them with lifecycle hooks.
- Claude Code loads `CLAUDE_ENV_FILE` for Bash. On Windows, PowerShell does not receive values containing slashes. [Claude Code hooks](https://code.claude.com/docs/en/hooks).
- Codex skips user hooks until they are trusted and calls tool hooks a guardrail, not a complete boundary. [Codex hooks](https://developers.openai.com/codex/hooks).
- Antigravity ignores failed hooks and reads global hooks from `~/.gemini/config/hooks.json`. [Antigravity hooks](https://antigravity.google/docs/hooks).
- **Alternatives.** Community hooks add skill reminders to prompts but do not control paths or review failures. [Skill activation tests](https://scottspence.com/posts/how-to-make-claude-code-skills-activate-reliably).
- Rewriting commands was rejected because it changes what permission rules evaluate.

## Skill Authoring and Evaluation (2026-12-21)

- **Brief.** Improve the repository's authoring workflow while preserving portable skills and scoped verification.
- **Scope.** Reviewed Osmani's authoring and contribution guides, the Agent Skills specification and creator guides, and Anthropic and OpenAI guidance.
- **Findings.** Osmani's collection uses actionable workflows, warnings about skipped steps, and evidence-backed exit criteria. [Skill anatomy](https://github.com/addyosmani/agent-skills/blob/main/docs/skill-anatomy.md).
- Osmani's contribution guide pairs positive and negative trigger cases with a behavioural case. [Contribution guide](https://github.com/addyosmani/agent-skills/blob/main/CONTRIBUTING.md).
- The specification defines front matter. The creator guide recommends loading supporting detail on demand. [Agent Skills specification](https://agentskills.io/specification), [Creator practices](https://agentskills.io/skill-creation/best-practices).
- Routing checks use representative prompts. [Description optimisation](https://agentskills.io/skill-creation/optimizing-descriptions).
- Output evaluations grade observed actions or artefacts against a baseline. [Output evaluation](https://agentskills.io/skill-creation/evaluating-skills), [Anthropic authoring guide](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), [OpenAI skill evaluations](https://developers.openai.com/blog/eval-skills).
- **Decision.** Adapt these practices in [skill-improvement](skill-improvement/SKILL.md).
- Use targeted warnings and representative cases because the appropriate level of detail and evidence depends on the workflow.
- Reuse the existing structural validators and use live agent evaluations when routing or output quality needs measurement.
- This bundle keeps guidance in one file per skill. Only executable helpers, metadata and supporting assets load separately.
- Skillsaw estimates length from characters. The merged LaTeX skill measured 3,422 tokens against an estimate of 3,348 before compression.
- Use tiktoken for the exact [bundle limits](README.md#checks). Keep Skillsaw as an independent portability check.

## Zero-Clone Scans (2026-12-27)

- Agents raised jscpd limits and kept detected clones. The skill had allowed both through adjustable minimums and recorded exceptions.
- Tested jscpd 5.4.3 on Windows x64. By default it exits 0 when it finds a clone.
- A 200-token minimum hid a clone that 30 tokens found. `--ignore-identifiers` found a renamed copy that the plain scan missed.
- An empty scan also reports zero clones and exits 0 unless `--fail-on-empty` is set. [jscpd CLI](https://jscpd.dev/reference/cli).
- **Decision.** Fix the scan settings in [production-architecture](production-architecture/SKILL.md#clone-scans) and accept only zero clones.

## Mandatory Skill Compliance (2026-12-15)

- Agents skipped full skill instructions, commit formatting, and verification gates when told to apply only the parts needed.
- [AGENTS.md](AGENTS.md) requires agents to read each applicable `SKILL.md` before acting.
- Agents must follow all mandatory rules, formats, tool constraints, and checks that apply to the scope.

## Deterministic Workflow Tools (2026-12-15)

- Reviewed the 12 repository skills and their workflow references.
- Reused Git, native toolchains, configured linters, CI, and the repository's notebook and paper helpers wherever they already cover the task.
- Tool candidates and primary references live with the relevant workflows.
- Selected jscpd for multi-language token-clone scans when the repository lacks a fitting scanner.
- Keep PMD CPD when it fits the existing stack or file formats.
- Check the pinned jscpd release before using near-miss flags or carrying across ignore configuration. [jscpd CLI](https://jscpd.dev/reference/cli), [v4 to v5 migration](https://jscpd.dev/project/migration), [PMD CPD](https://pmd.github.io/pmd/pmd_userdocs_cpd.html).
- Tested the clone-scan example with jscpd 5.4.3 on Windows x64.
- The clean JavaScript fixture reported zero clones.
- Adding a copy produced exactly one clone at the expected file pair. [jscpd 5.4.3](https://github.com/kucherenko/jscpd/releases/tag/v5.4.3).
- Reproducible checks depend on fixed inputs and settings.
- Browser snapshots also depend on browser, OS, and fonts.
- Vulnerability results depend on the advisory data, and load results depend on the runtime and workload.
- Use these checks as evidence for the relevant decisions. [Playwright visual comparisons](https://playwright.dev/docs/test-snapshots), [OSV-Scanner](https://google.github.io/osv-scanner/), [k6 thresholds](https://grafana.com/docs/k6/latest/using-k6/thresholds/).

## Proportionate Workflows (2026-12-15)

- Supersedes full-by-default skill runs, fixed device and theme matrices, minimum review rounds, and blanket local CI reruns.
- Reuse evidence whose inputs still match. Apply only the requested workflow and use the subject as the first visual reference.

## Global Harness Links (2026-11-27)

- Antigravity App 2.35.2 and `agy` 1.4.7 skipped skill junctions on Windows. A BOM-free `skills.json` pointing to the repository worked.
- Claude Code uses skill links and a global rules import. Codex and OpenCode use an `AGENTS.md` file link. Setup commands live in [Installation](README.md#installation).
- Sources consulted: [Claude Code memory](https://code.claude.com/docs/en/memory), [Claude Code skills](https://code.claude.com/docs/en/skills), [OpenCode instructions](https://opencode.ai/docs/instructions/), [Antigravity skills](https://antigravity.google/docs/skills), and [Antigravity rules](https://antigravity.google/docs/rules).

## Kaggle Session Limits (2026-10-26)

- Secondary evidence estimated 12 hours for CPU or GPU, 9 hours for TPU, and about 30 GPU hours weekly.
- Kaggle's primary documentation could not be opened in that review.
- Treat the figures as dated. Use the current target limit when planning a run. [Clusy comparison](https://www.clusy.io/compare/colab-vs-kaggle), [kgz on PyPI](https://pypi.org/p/kgz).

## Testing and Tooling (2026-12-02)

- Use behaviour-focused assertions. [Google Testing Blog](https://testing.googleblog.com/2013/08/testing-on-toilet-test-behavior-not.html).
- Skillsaw checks specification and content. The repo checker covers conventions specific to this repository. [Agent Skills specification](https://agentskills.io/specification), [skillsaw configuration](https://skillsaw.org/configuration/).

## Accessible UI References (2026-12-15)

- For affected controls, check [W3C tooltip guidance](https://www.w3.org/WAI/ARIA/apg/patterns/tooltip/), [WCAG hover and focus](https://www.w3.org/WAI/WCAG22/Understanding/content-on-hover-or-focus.html), and [WCAG focus obstruction](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html).
