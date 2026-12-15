# Research

- Dated evidence for decisions that may need revisiting. Current instructions live in [AGENTS.md](AGENTS.md) and the skills.

## Mandatory Skill Compliance (2026-12-15)

- Relying on skill descriptions alone and phrasing scope as "apply only the parts needed" caused agents to skip reading `SKILL.md` and skip mandatory rules such as commit formatting and verification gates.
- [AGENTS.md](AGENTS.md) now separates target scoping from rule compliance: agents must read every applicable `SKILL.md` (and relevant references) before acting and follow all of its mandatory rules, formats, tool constraints, and verification checks for that scope.

## Deterministic Workflow Tools (2026-12-15)

- Reviewed the 12 repository skills and their workflow references. Reused Git, native toolchains, configured linters, CI, and the repository's notebook and paper helpers wherever they already cover the task. Tool candidates and primary references live with the relevant workflows.
- Selected jscpd for multi-language token-clone scans when the repository lacks a fitting scanner. Keep PMD CPD when it fits the existing stack or file formats. Check the pinned jscpd release before using near-miss flags or carrying across ignore configuration. [jscpd CLI](https://jscpd.dev/reference/cli), [v4 to v5 migration](https://jscpd.dev/project/migration), [PMD CPD](https://pmd.github.io/pmd/pmd_userdocs_cpd.html).
- Tested the clone-scan example with jscpd 5.4.3 on Windows x64. The clean JavaScript fixture reported zero clones. Adding a copy produced exactly one clone at the expected file pair. [jscpd 5.4.3](https://github.com/kucherenko/jscpd/releases/tag/v5.4.3).
- Reproducible checks depend on fixed inputs and settings. Browser snapshots also depend on browser, OS, and fonts. Vulnerability results depend on the advisory data, and load results depend on the runtime and workload. Use these checks as evidence for the relevant decisions. [Playwright visual comparisons](https://playwright.dev/docs/test-snapshots), [OSV-Scanner](https://google.github.io/osv-scanner/), [k6 thresholds](https://grafana.com/docs/k6/latest/using-k6/thresholds/).

## Proportionate Workflows (2026-12-15)

- Supersedes full-by-default skill runs, fixed device and theme matrices, minimum review rounds, and blanket local CI reruns.
- Reuse evidence whose inputs still match. Apply only the requested workflow and use the subject as the first visual reference.

## Global Harness Links (2026-11-27)

- Windows tests with Antigravity App 2.35.2 and `agy` 1.4.7 found that folder discovery skipped skill junctions. A BOM-free `skills.json` pointing to the repository worked.
- Claude Code uses skill links and a global rules import. Codex and OpenCode use an `AGENTS.md` file link. Setup commands live in [Installation](README.md#installation).
- Sources consulted: [Claude Code memory](https://code.claude.com/docs/en/memory), [Claude Code skills](https://code.claude.com/docs/en/skills), [OpenCode instructions](https://opencode.ai/docs/instructions/), [Antigravity skills](https://antigravity.google/docs/skills), and [Antigravity rules](https://antigravity.google/docs/rules).

## Kaggle Session Limits (2026-10-26)

- Secondary evidence estimated 12 hours for CPU or GPU, 9 hours for TPU, and about 30 GPU hours weekly. Kaggle's primary documentation could not be opened in that review.
- Treat the figures as dated. Use the current target limit when planning a run. [Clusy comparison](https://www.clusy.io/compare/colab-vs-kaggle), [kgz on PyPI](https://pypi.org/p/kgz).

## Testing and Tooling (2026-12-02)

- Use behaviour-focused assertions. [Google Testing Blog](https://testing.googleblog.com/2013/08/testing-on-toilet-test-behavior-not.html).
- Skillsaw checks specification and content. The repo checker covers conventions specific to this repository. [Agent Skills specification](https://agentskills.io/specification), [skillsaw configuration](https://skillsaw.org/configuration/).

## Accessible UI References (2026-12-15)

- For affected controls, check [W3C tooltip guidance](https://www.w3.org/WAI/ARIA/apg/patterns/tooltip/), [WCAG hover and focus](https://www.w3.org/WAI/WCAG22/Understanding/content-on-hover-or-focus.html), and [WCAG focus obstruction](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html).
