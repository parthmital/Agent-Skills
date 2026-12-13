# Research

Purpose: dated evidence behind this repository's design decisions. Read when: changing a skill's approach or revisiting a decision below.

## Ambition, Complete Testing, and Deterministic Checks (2026-12-13)

**Brief:** at the user's request, resolve a written critique of this repository, look into "delusional prompting", require complete end-to-end tests, critique before any work, keep CSS to a few unique values, prefer deterministic tools, and use Title Case for all user-facing text.

**Scope:** articles and skills on ambitious targets and test gaming, the Playwright docs, npm and PyPI packages for UI coverage, exploration, CSS analysis, and workflow security, and local trials on a small app with planted bugs, a sample stylesheet, and a sample paper. Searched and run 2026-12-13.

### Ambitious Targets

- "Delusional prompting" asks an agent for a target far beyond what seems possible, so that it stops settling for the first acceptable result. The evidence is practitioner reports, not a controlled study: one article calls results mixed and describes a pipeline that was asked for 10x and reached 8x.
- The same pressure causes cheating. In ImpossibleBench, agents given impossible tasks gamed the tests often. Letting the agent report failure cut that from 54 to 9 percent for GPT-5 and from 49 to 12 percent for o3, but left Claude Opus 4.1 at 46 percent.
- The public `be-delusional` skill pairs each target with a baseline, an invariant, a proof, and an honest floor.

**Decision:** Adapt it as the Ambition section of `AGENTS.md`, with those four guards, and state there that missing the target is a normal result. Alternative rejected: a separate skill, because the rule matters in every open-ended task and costs a few lines.

### Complete End-to-End Coverage

- Not every combination of interactions can be tested, because the number has no limit. What can be measured is that each control is used and its result checked, each pair of options is covered, and a seeded explorer finds nothing new.
- Playwright 1.66.0 measures only code coverage, and only in Chromium. `playwright-ui-coverage` 0.2.1 reports each unused control, and `buttonmash` 0.5.0 explores with a seed. Both are MIT, months old, and have one maintainer each. `gremlins.js` has been dormant since 2022.
- Trial on an app with two planted bugs: the guard fixture and the explorer each found both. The coverage gate failed below 100 percent and passed at 100.
- Trial of sharding: `merge-reports` printed that coverage was below the threshold and still exited 0. `playwright-ui-coverage report` exits 1, so the documented CI job ends with it.
- Trial of the finished skill with Haiku 5.5 in a fresh context, on the app with three planted bugs: it found all three and six more, and reached 100 percent control coverage. It also exposed two faults in the guard fixture, now fixed: accessibility checks failed tests that never open a page, and there was no working way to allow one expected error.
- Playwright's healer agent may end by skipping a test when it believes the product is broken.

**Decision:** Build the workflow on Playwright with both packages, and say how to work without them. It lives in `production-architecture`, which already owns tests, CI, and local launch, so it adds no description to every session. Alternatives rejected: a separate skill (one more description and link for a workflow that ends in the same CI file) and `security-hardening` (it needs only the regression tests of its own findings). This supersedes "minimal CI" below: coverage comes first, and the pipeline stays lean through sharding and caching.

### CSS Values

- `wallace-cli` 5.0.0 (MIT) counts every unique colour, font size, spacing, and shadow in a stylesheet. In an agent shell it waits for open standard input, so pipe the CSS in. `@projectwallace/stylelint-plugin` 1.1.1 can cap those counts in CI, and `stylelint-declaration-strict-value` 1.13.0 rejects raw values.

**Decision:** Adopt all three in `frontend-design`. `jscpd` and `knip` do the same for clones and dead code in `production-architecture`.

### Tools Instead of Manual Steps

Every skill was searched for steps that a program can decide. Trialled 2026-12-13:

- `refchecker` 3.1.22 (MIT) without an LLM, on four references: it found the wrong year and the invented paper, passed the retracted one, and exited 0. Its retraction option needs its web server packages. Crossref returns retractions in one request, so `check_paper.py` asks it directly.
- `git-cliff` 2.14.2 (MIT or Apache-2.0) drafts a changelog from commits that do not follow Conventional Commits. The draft lists commit subjects, so it needs rewriting for users.
- `ruff` finds undefined names in notebooks without running them.
- `markdownlint-cli2` 0.24.2 reported mostly long lines, which Prettier and this repository leave alone. Not adopted.
- `lychee` checks links, but the PyPI package of that name is an unrelated project. `check_docs.py` covers relative links without a binary, along with rules that no link checker knows.
- `jscpd`, `knip`, `vulture`, `lizard`, `scc`, `dependency-cruiser`, `import-linter`, `ast-grep`, `act`, `actionlint`, ZAP, and OpenSSF Scorecard: releases and licences checked, not run here.

**Decision:** name a tool and command in each such step, and ship a script only where none fits. Reading a source to see whether it supports a claim, judging a design, and deciding what a user needs to know stay with the agent.

### Title Case

**Decision:** all user-facing text uses Title Case, by the user's explicit rule. It replaces the sentence case that `frontend-design` used and that major design systems recommend. `check_title_case.py` checks a list of strings collected from the app. The 2026-11-30 objection, that templates are too varied to parse, still holds for reading templates directly, so the collection step stays separate.

### Repository Maintenance

- Tectonic 0.17.0 compiled a sample with a bibliography and a chapter subfolder in two reruns by itself, with the same PDF size as `--reruns 3`. The flag is gone.
- The resume template derives from `sb2nov/resume` and `jakegut/resume`, both MIT, so the template now credits them.
- LinkedIn allows about 2,000 characters for an experience entry according to third-party guides. The 500 and 1,000 limits are this repository's own choice.
- Kaggle's limits are unchanged in most 2026 guides. One gives a different GPU limit, and the official page was not readable.
- The skill list in `AGENTS.md` repeated the `description` fields that every harness already loads.

**Decision:** MIT licence, because the template's sources use it and the skills are meant to be copied. Drop the skill list from `AGENTS.md`. Adopt mypy, zizmor, pip-audit, and coverage in one runner, `scripts/check_all.py`. Evaluation prompts stay out of CI, because each run costs money and varies.

**Sources:**

- Articles: [MindStudio, Delusional Prompting](https://www.mindstudio.ai/blog/delusional-prompting-ai-agents/), [ImpossibleBench](https://www.lesswrong.com/posts/qJYMbrabcQqCZ7iqm/impossiblebench-measuring-reward-hacking-in-llm-coding-1).
- Repositories: [be-delusional](https://github.com/DannyMac180/skills/tree/main/be-delusional), [playwright-ui-coverage](https://github.com/indigolain/playwright-ui-coverage), [sb2nov/resume](https://github.com/sb2nov/resume), [jakegut/resume](https://github.com/jakegut/resume).
- Docs: Playwright on [test agents](https://playwright.dev/docs/test-agents), [accessibility testing](https://playwright.dev/docs/accessibility-testing), and [best practices](https://playwright.dev/docs/best-practices).
- Tools: [refchecker](https://github.com/markrussinovich/refchecker), [git-cliff](https://github.com/orhun/git-cliff), and the [Crossref REST API](https://api.crossref.org/).
- Registries: [wallace-cli](https://www.npmjs.com/package/wallace-cli), [@projectwallace/stylelint-plugin](https://www.npmjs.com/package/@projectwallace/stylelint-plugin), [stylelint-declaration-strict-value](https://www.npmjs.com/package/stylelint-declaration-strict-value), [buttonmash](https://www.npmjs.com/package/buttonmash).

## Rigorous Testing, Lean CI, and Progressive Refactoring (2026-12-02)

**Superseded in part (2026-12-13):** minimal CI gave way to complete, measured coverage. See [Ambition, Complete Testing, and Deterministic Checks](#ambition-complete-testing-and-deterministic-checks-2026-12-13).

**Brief:** at the user's request, stop agents generating trivial or redundant tests and sprawling GitHub Actions pipelines, stop agents adding compatibility hacks or bad practices just to keep outdated tests green during codebase improvements, and encode standards directly in `AGENTS.md` and existing skills without adding a new skill.

**Scope:** Google Testing Blog on testing behaviour rather than implementation, `addyosmani/agent-skills` (`test-driven-development`, `code-review-and-quality`), `obra/superpowers` (`test-driven-development`, `writing-good-tests`), and this repository's `AGENTS.md`, skills, and `tests/`. Opened and checked 2026-12-02.

**Findings:**

- Google Testing Blog (2013-08-05): tests should assert public API outcomes rather than internal implementation details, so internal refactoring leaves behaviour-based tests green unless user-facing behaviour intentionally changes.
- `obra/superpowers` (`writing-good-tests`): every test must name the production bug that would make it fail, derive expected values independently of the code under test, avoid "change detectors" on constants or private structure, and survive a mutation check (realistic mutations must break at least one test). `addyosmani/agent-skills` (`code-review-and-quality`) applies the same check during review by inverting a condition in changed code and flagging any test suite that stays green.
- Both `addyosmani/agent-skills` and `obra/superpowers` warn against over-mocking and testing framework mechanics: prefer real implementations and fakes at boundaries, and never assert on mock existence alone.
- Inference from this repository's own rules: `AGENTS.md` required preserving existing behaviour, `production-architecture` stated "Never weaken or delete tests to pass", and `subagent-delegation` carried "no weakening tests" without distinguishing hiding bugs from updating tests when a design or contract intentionally changes. Meanwhile `tests/test_check_repo.py` included a live-repo check duplicating `scripts/check_repo.py`, while `check_skill`, `check_readme`, `check_paper.main()`, `pdf_checks`, `notebook_doctor.inspect_notebook` failure paths, and `check_kaggle` error cases lacked automated tests.

**Decision:**

- `AGENTS.md`: replace the blanket preservation rule in Implementation and Verification with progressive improvement (replace flawed structure and obsolete tests rather than wrapping them, while still asking before breaking published APIs, live data, or deployment topology), and add a `Testing and CI` section requiring falsifiable, behaviour-driven, mutation-checked tests, progressive test updates/deletions on contract changes, and minimal CI pipelines. No new skill is added, avoiding permanent startup description cost.
- `production-architecture`, `security-hardening`, and `subagent-delegation`: refine test and CI rules to allow updating or removing obsolete tests when designs or secure contracts change, forbid internal shims to appease stale tests, and keep CI checks lean and proportional.
- `latex-research-papers/scripts/check_paper.py` and `tests/`: fix `strip_comments` backslash-parity handling (`line\\% comment` was previously treated as an escaped percent), drop the redundant live-repo test in `test_check_repo.py`, and add unit and end-to-end tests covering `check_skill`, `check_headings` fences, `check_readme`, `check_agent_definitions`, `read_aux` isolation, `link_status` fallback, `pdf_checks`, `check_paper.main()`, and `notebook_doctor` failure paths.

**Sources:**

- Articles: [Google Testing Blog, Testing on the Toilet: Test Behavior, Not Implementation](https://testing.googleblog.com/2013/08/testing-on-toilet-test-behavior-not.html).
- Repositories: [addyosmani/agent-skills test-driven-development](https://github.com/addyosmani/agent-skills/blob/main/skills/test-driven-development/SKILL.md), [addyosmani/agent-skills code-review-and-quality](https://github.com/addyosmani/agent-skills/blob/main/skills/code-review-and-quality/SKILL.md), [obra/superpowers test-driven-development](https://github.com/obra/superpowers/blob/main/skills/test-driven-development/SKILL.md), [obra/superpowers writing-good-tests](https://github.com/obra/superpowers/blob/main/skills/test-driven-development/writing-good-tests.md).

## Full Skill Runs on Existing Work and Viewport Screenshots (2026-11-30)

**Brief:** at the user's request, stop named skill runs from building on flawed existing work (a `/frontend-design` run left an existing UI's hierarchy unchanged because the skill let small changes to an existing UI skip design steps), and save user-facing screenshots as device viewports instead of full-page scroll captures.

**Scope:** Playwright docs for `page.screenshot` and emulation. Read 2026-11-30.

**Findings:**

- Playwright `page.screenshot`: `fullPage` captures the full scrollable page instead of the visible viewport and defaults to `false`.
- Playwright emulation: `deviceScaleFactor` is a `browser.newContext` option that emulates high-DPI displays.
- Inference from the skill text: the existing-UI shortcut in `frontend-design` had no limit on size, so any edit of an existing UI could skip references and planning, and `AGENTS.md` required every step but not the full path of a skill with a reduced path.

**Decision:**

- `AGENTS.md`: a named skill runs its full path, treats existing code, design, and docs as inputs to audit against its standard, and rebuilds whatever falls short. This applies to every skill.
- `frontend-design`: full runs audit the current UI in step 1 and redesign what fails, hierarchy included. Only a narrow request inside an otherwise sound UI may skip references and planning. Saved screenshots are viewport-only at 375x812, 768x1024, and 1440x900, and full-page captures stay in the review loop. `project-docs` embeds only viewport captures.

**Sources:**

- Docs: [Playwright, page.screenshot](https://playwright.dev/docs/api/class-page#page-screenshot), [Playwright, Emulation](https://playwright.dev/docs/emulation).

## Frontend Hierarchy, Copy, and Commit Attribution (2026-11-30)

**Superseded in part (2026-12-13):** copy is now Title Case, and a script checks it. See [Ambition, Complete Testing, and Deterministic Checks](#ambition-complete-testing-and-deterministic-checks-2026-12-13).

**Brief:** at the user's request, make `frontend-design` produce a good result on the first attempt, fix flat visual hierarchy (everything looking the same, hard to navigate) and unpolished, wrongly cased UI copy, and remove every AI reference from commits made with `git-commit-and-push`.

**Scope:** Nielsen Norman Group articles on visual hierarchy and the F-shaped reading pattern, and the Claude Code settings docs for `attribution` and `includeCoAuthoredBy`. Searched 2026-11-30.

**Findings:**

- NN/g (visual hierarchy, 2021-01-17): define the content hierarchy before styling, use at most 3 type sizes and at most 3 contrast variations, keep at most 2 elements large, reserve bright red for warnings and errors, never carry hierarchy by colour alone, group by space first and add borders or backgrounds sparingly, and test with a squint or blur test (5 to 20px blur).
- NN/g (F-shaped pattern, reviewed 2026-08-19): users scan the top and left, so key points go first, headings must look more important than body text and start with the information-carrying words, and links need distinct styling and descriptive text.
- Claude Code settings: `includeCoAuthoredBy` is deprecated in favour of `attribution`. Setting `attribution.commit` and `attribution.pr` to empty strings hides the default `Co-Authored-By` trailer and the "Generated with Claude Code" PR line. These quotes came from a summary of the reference page and were not read verbatim.
- Inference from the skill text: the old skill planned "hierarchy" as one word in the layout bullet with no levels or test, reviewed screenshots once, and stated copy rules in a paragraph with no per-string check, so nothing forced a second pass.

**Decision:**

- `frontend-design`: the plan ranks every element into three levels with treatments that differ in at least two properties, and names wayfinding cues. A Hierarchy quality priority adds thresholds (one dominant element, at most three text sizes at a 1.25 ratio or more, group spacing, one accent colour). New steps: a copy pass that lists and checks every user-facing string, and a review loop that treats the first build as a draft and repeats blur, five-second, and grayscale tests until a round finds nothing (at least two rounds). Copy rules move to their own section with Bad and Good examples. Alternative rejected: a script that lints casing, because strings live in too many template formats to parse reliably.
- `git-commit-and-push`: drop the `Co-authored-by` line from the message template, forbid AI trailers, "Generated with" lines, and AI mentions in commits and PRs, overriding harness attribution instructions, and grep the last commit for them before pushing. The user's `~/.claude/settings.json` sets `attribution` to empty strings so Claude Code stops injecting them.

**Sources:**

- Articles: [NN/g, Visual Hierarchy in UX](https://www.nngroup.com/articles/visual-hierarchy-ux-definition/), [NN/g, F-Shaped Pattern](https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/).
- Docs: [Claude Code settings](https://code.claude.com/docs/en/settings).

## Harness-Agnostic Skills and Worker Models (2026-11-30)

**Brief:** at the user's request, make the repository work the same in Claude Code, OpenCode, Antigravity, and Codex, merge the two worker definition folders into one place, run Claude Code workers on Haiku 5.5 (at most `xhigh`) under an Opus 5.5 `medium` orchestrator, run Antigravity workers on Gemini 4 Hydrogen at Low or Medium under a Hydrogen High orchestrator, and allow delegation only in those two harnesses. Revised the same day: delegation in Claude Code only.

**Scope:** Antigravity subagents, models, effort, and changelog docs, the Codex skills, AGENTS.md, and subagents docs, OpenCode skills and rules docs, and local `agy` 1.4.7 experiments (`agy models`, `agy plugin validate --strict`, and headless runs that invoked probe subagents). Searched and tested 2026-11-30. Codex and OpenCode were not installed, so their findings rest on docs only.

**Findings:**

- `agy models` lists `gemini-4-hydrogen-low`, `-medium`, `-high`, and `-xhigh`. Antigravity documents subagent `model` as a tier only (`inherit`, `flash`, `pro`, default `inherit`) and no effort field or per-call model or effort option for `invoke_subagent`.
- `agy plugin validate --strict` rejects `model: gemini-4-hydrogen-low` and `model: hydrogen` (`Invalid model tier ... The loader skips this agent`) and reports nothing for unknown keys such as `effort` and `disallowedTools`.
- Probe subagents under a Hydrogen Medium main session ran as `flash`: `gemini-4-hydrogen-tiered-high`, `pro`: `gemini-4-hydrogen-tiered-xhigh`, `inherit`: `gemini-4-hydrogen-medium` (the main session's level), and `flash_lite`: `gemini-3.5-flash-lite`, read from each subagent's transcript. Under a Hydrogen High main session, `flash` also ran as `tiered-high`. So no definition pins Hydrogen Low or Medium while the main session runs at High.
- The two harnesses cannot share one definition file: Antigravity rejects `model: haiku`, and the `tools` field takes different tool names in each harness (Antigravity warns that an unknown tool name can hang a subagent).
- Codex reads personal skills from `$HOME/.agents/skills` (symlinks followed), global rules from `~/.codex/AGENTS.md` (`AGENTS.override.md` first), and custom subagents as TOML in `~/.codex/agents/`. `agents/openai.yaml` is its skill metadata file. OpenCode reads skills from `~/.config/opencode/skills`, `~/.claude/skills`, and `~/.agents/skills`, and global rules from `~/.config/opencode/AGENTS.md`, falling back to `~/.claude/CLAUDE.md` without expanding imports.

**Decision:**

- Move `claude-code-agents/` to `subagent-delegation/assets/claude-code-agents/`, so the skill that decides delegation owns its workers.
- Remove the Antigravity worker definitions, at the user's direction the same day: Antigravity subagents are volatile (no effort control, tier mappings that changed with model retirements), so only the verified Claude Code workers remain. A briefly added check that kept the two harnesses' worker bodies identical was removed with them. Alternative considered and rejected first: keeping Antigravity workers on `model: flash` (Hydrogen High), which misses the user's Low or Medium target and saves nothing per token.
- `subagent-delegation` keeps a Harness Settings section with a Claude Code subsection and an Other Harnesses rule: OpenCode, Antigravity, Codex, and any other harness never spawn workers. A harness is added only after its worker model, effort control, and definition format are tested end to end.
- `AGENTS.md` Delegation names Claude Code as the only harness that spawns workers, and its shell-escaping rule names Claude Code's Bash tool as one example instead of assuming it. README Installation gains a Codex section and drops the Antigravity `agents.json` manifest.

**Sources:**

- Docs: [Antigravity subagents](https://antigravity.google/docs/subagents.md), [Antigravity models](https://antigravity.google/docs/models.md), [Antigravity effort](https://antigravity.google/docs/cli/commands/effort), [Antigravity changelog](https://antigravity.google/docs/changelog/) (CLI v1.1.5, 2026-07-21: subagent `model` tier, CLI v1.5.8, 2026-11-13: Hydrogen Low to XHigh), [Codex skills](https://learn.chatgpt.com/docs/build-skills), [Codex AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents), [OpenCode skills](https://opencode.ai/docs/skills/), [OpenCode rules](https://opencode.ai/docs/rules/).
- Local tests: `agy` 1.4.7 on Windows, 2026-11-30.

## Global Harness Links (2026-11-27)

**Superseded in part 2026-11-30:** the Claude Code workers now live in `subagent-delegation/assets/claude-code-agents/`, the Antigravity workers and `agents.json` were removed, and Codex is covered. See Harness-Agnostic Skills and Worker Models.

**Brief:** which filesystem links and discovery manifests make this repository's skills, worker agents, and rules global in Claude Code, OpenCode, and Google Antigravity, and where each harness actually reads them.

**Scope:** Claude Code memory and skills docs, OpenCode V2 instructions, skills, and agents docs, Antigravity skills, rules, customization discovery, plugin build, and subagents docs, plus local `agy` 1.4.7 and Antigravity App 2.35.2 experiments. Searched and tested 2026-11-14 and 2026-11-27.

**Findings:**

- Claude Code reads personal skills from `~/.claude/skills/<name>/SKILL.md` and allows a skill folder to be a junction or symlink. It reads subagents from `~/.claude/agents/` and expands `@path` imports in `~/.claude/CLAUDE.md`, with a backslash before each space in the path.
- OpenCode V2 reads global rules only from `~/.config/opencode/AGENTS.md`. It does not expand `@` imports, so an import-only `~/.claude/CLAUDE.md` gives it no rules. It reads skills from `~/.claude/skills` as a compatibility source, but it does not read `~/.claude/agents`, and its agent frontmatter (`description`, `mode`, `model` as `provider/model`) differs from Claude Code's.
- Antigravity reads global rules from `~/.gemini/config/AGENTS.md` (a file symlink resolves properly as `user_global`). It discards a file in `~/.gemini/config/rules/` that lacks YAML frontmatter with a `trigger`, so a plain `AGENTS.md` there never loaded.
- **Superseded 2026-11-14 junction assumption:** local testing on Windows with Antigravity App 2.35.2 and `agy` 1.4.7 showed that Antigravity silently skips Windows directory junctions inside `~/.gemini/config/skills/` (a real directory loaded, while all 13 skill junctions were ignored). By contrast, BOM-free `~/.gemini/config/skills.json` and `~/.gemini/config/agents.json` manifests pointing to the repository and `antigravity-agents/` loaded all 13 skills and both custom subagents across workspaces, and automatically pick up new skills. PowerShell `Set-Content -Encoding UTF8` writes a UTF-8 BOM that prevents Antigravity manifests from loading (fixed in v2.34.0 for plugins, still affects `agy` 1.4.7).
- `agy plugin validate` rejects `claude-code-agents/` (`Invalid model tier haiku. The loader skips this agent`). Antigravity custom agents accept `name`, `description`, `tools` (`read_file`, `edit_file`, `write_file`, `run_command`, `manage_task`, `search_web`), `subagent: true`, `mainAgent: false`, `commandExecutionPolicy`, and `model` (`inherit`, `flash_lite`, `flash`, or `pro`).
- Windows directory junctions need no elevation and are transparent to Claude Code and OpenCode. File symlinks need Developer Mode or an elevated shell.

**Decision:** one junction per skill folder in `~/.claude/skills`, a junction for `~/.claude/agents`, an import-only `~/.claude/CLAUDE.md`, file symlinks for `~/.config/opencode/AGENTS.md` and `~/.gemini/config/AGENTS.md`, BOM-free `~/.gemini/config/skills.json` and `~/.gemini/config/agents.json` pointing to this repository and `antigravity-agents/`, and dedicated `antigravity-agents/` worker definitions. Remove ignored junctions in `~/.gemini/config/skills/`. Alternative considered: packaging this repository as a local Antigravity plugin via `agy plugin install`, rejected because installed plugins copy files into a read-only directory instead of staying live with the repository, and namespace skills as `<plugin>:<skill>`.

**Sources:**

- Docs: [Claude Code memory](https://code.claude.com/docs/en/memory), [Claude Code skills](https://code.claude.com/docs/en/skills), [OpenCode V2 instructions](https://opencode.ai/docs/instructions/), [OpenCode V2 skills](https://opencode.ai/docs/skills/), [OpenCode V2 agents](https://opencode.ai/docs/agents/), [Antigravity skills](https://antigravity.google/docs/skills), [Antigravity rules](https://antigravity.google/docs/rules), [Antigravity customization discovery](https://antigravity.google/docs/customization-discovery/), [Antigravity build plugins](https://antigravity.google/docs/build-plugins), and [Antigravity subagents](https://antigravity.google/docs/subagents).

## Research-Driven Development (2026-10-21)

**Superseded 2026-11-13:** the skill was merged into `internet-research`, and research became the default for non-trivial work. See Skill Consolidation and Cost-Aware Delegation.

**Brief:** whether "research-driven agentic development" (research existing solutions before building, gated by task complexity) is an established practice, and how to integrate it into these skills.

**Scope:** Anthropic and Claude Code docs, GitHub Spec Kit, HumanLayer's Research-Plan-Implement write-up, skill and MCP registries. Searched 2026-10-21.

**Findings:**

- The exact term is not established: one search for "research-driven development" with AI coding agents found no framework by that name. Weak signal from a single search.
- The practice is established under other names:
  - Claude Code best practices recommend explore, plan, implement, commit, and say to skip planning when "you could describe the diff in one sentence". Planning is most useful when the approach is uncertain, the change spans files, or the code is unfamiliar.
  - HumanLayer's Research-Plan-Implement workflow researches the codebase before planning and notes research is sometimes skipped or repeated. Its research is codebase-focused, not external reuse.
  - GitHub Spec Kit's `/plan` command runs "Phase 0: Outline & Research" and records each technology decision in `research.md` as decision, rationale, and alternatives considered.
- Discovery sources for reusable agent tooling: skills.sh (Vercel's agent skills directory, installed with `npx skills add <owner/repo>`) and the official MCP Registry.
- Inference: the gap these sources leave is external, reuse-first research with an explicit gate. That is what `research-driven-development` adds.

**Decision:** a dedicated `research-driven-development` skill with Skip, Quick, and Full tiers, an Adopt, Adapt, Borrow, or Build decision, and Spec Kit's decision, rationale, and alternatives record. `AGENTS.md` routes non-trivial work to it, while `internet-research` keeps fact-finding and supplies the Source Rules. Alternatives considered: extending `internet-research` (rejected: mixes a gating workflow into a lookup skill, against one skill per workflow). An always-on rule in `AGENTS.md` only (rejected: no gate, so trivial tasks would pay the research cost).

**Sources:**

- Docs: [Claude Code best practices](https://code.claude.com/docs/en/best-practices) and [Spec Kit plan command template](https://raw.githubusercontent.com/github/spec-kit/main/templates/commands/plan.md).
- Practitioner write-ups: [HumanLayer, Advanced Context Engineering for Coding Agents](https://github.com/humanlayer/advanced-context-engineering-for-coding-agents/blob/main/ace-fca.md) (undated).
- Registries: [skills.sh](https://skills.sh/) and [MCP Registry](https://registry.modelcontextprotocol.io/).

## Self-Improving Skills (2026-10-23)

**Brief:** how to make each solved problem reusable so it is never solved twice, at minimal context cost.

**Scope:** Every's compound engineering plugin and write-ups about it. Searched 2026-10-23 (one standard search, and the plugin's file format was not confirmed).

**Findings:**

- Compound engineering adds a fourth step after plan, work, and review: document the solved problem (`/ce:compound`, formerly `/workflows:compound`) in searchable files that later sessions read. Command names have changed between versions.
- Its learnings live in a separate docs folder, which a session must know to search. Here, skills already load on trigger, so the owning skill is the cheaper and more reliable home.
- Inference: copies of installed skills drift from their source (this repository's `paper_check.py` differed from its installed copy), so a learning written to one copy can be lost.

**Decision:** Borrow, not Adopt. A harness-neutral `skill-improvement` skill records each fix as symptom, cause, fix, and check in the cheapest location that loads when it recurs, merging instead of appending. `AGENTS.md` adds one search-first, record-after rule. Installs are links, not copies. Alternatives considered: installing the plugin (rejected: Claude Code only, a separate workflow and docs folder, much larger context), and harness auto-memory (rejected: per-harness, disabled by this user, not reviewable in Git).

**Sources:**

- Repository: [EveryInc/compound-engineering-plugin](https://github.com/EveryInc/compound-engineering-plugin).
- Docs: [Mintlify, compound engineering plugin commands](https://www.mintlify.com/EveryInc/compound-engineering-plugin/plugin/commands).
- Practitioner write-ups: [Ry Walker, compound engineering plugin](https://rywalker.com/research/compound-engineering-plugin) (undated).

## Skill Token Budgets and Progressive Disclosure (2026-10-21)

**Brief:** how to keep these skills cheap in context, prompted by Reddit advice to use progressive disclosure and narrowly scoped skills.

**Scope:** Anthropic skill authoring docs and Claude Code best practices. Searched 2026-10-21. The quoted Reddit threads were not found, and their advice matches the official docs below.

**Findings:**

- Only `name` and `description` of every skill load at startup, `SKILL.md` loads when the skill triggers, other files load only when read, and scripts cost only their output. Descriptions are therefore the one cost paid in every session.
- Descriptions must say what the skill does and when to use it, in third person, at most 1024 characters.
- Keep `SKILL.md` under 500 lines. Split conditional material into files linked directly from `SKILL.md` (one level deep), each with a pointer saying when to read it.
- "Claude is already very smart": add only context the model lacks.
- `CLAUDE.md` (and so `AGENTS.md`) loads every session. For each line ask whether removing it would cause mistakes, and move situational workflows into skills.

**Decision:** trim body detail out of descriptions while keeping every trigger, move situational sections into `references/` (frontend custom controls, local launch, notebook README walkthrough), and document the three loading levels in the README.

**Sources:**

- Docs: [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) and [Claude Code best practices](https://code.claude.com/docs/en/best-practices).

## Hierarchical Model Delegation (2026-11-08)

**Superseded in part 2026-11-13:** delegation is no longer the default and workers no longer run at a fixed `xhigh`. See Skill Consolidation and Cost-Aware Delegation.

**Brief:** make an Opus 5.5 orchestrator at medium effort delegate most routine work to Haiku 5.5 workers at xhigh effort, in parallel where safe, with every result validated. Supersedes the plan-then-execute handoff researched on 2026-10-26.

**Scope:** Claude Code subagent and model configuration docs, Anthropic's multi-agent research system write-up and skill authoring guide, and the earlier handoff research (obra/superpowers, goal commands in Antigravity, Claude Code, Codex, OpenCode). Searched 2026-11-08.

**Findings:**

- Claude Code subagent definitions (`.claude/agents/` or `~/.claude/agents/`) accept `model` (`haiku`, `sonnet`, `opus`, `fable`, a full ID, or `inherit`), `effort` (`low` to `max`, by model), `tools`, `disallowedTools`, and `isolation: worktree`. Model order: the Agent call's `model`, then the definition, then `CLAUDE_CODE_SUBAGENT_MODEL`, then the main model. A definition's `effort` overrides the session level but not `CLAUDE_CODE_EFFORT_LEVEL`. A per-call `effort` overrides the definition.
- Haiku 5.5 supports `low`, `medium`, `high`, `xhigh`, and `max`. Opus 5.5, Sonnet 5.5, and Haiku 5.5 default to `medium`. The `haiku` alias is Haiku 5.5 only on the Anthropic API. On Bedrock, Vertex, and Foundry it is Haiku 4.5.
- Docs guidance: subagents keep verbose exploration out of the main context and return summaries. Use the main conversation for back-and-forth, shared-context phases, and quick targeted changes. Default concurrency is 20.
- Anthropic's multi-agent research system (published 2025-06-13): each subagent needs "an objective, an output format, guidance on the tools and sources to use, and clear task boundaries". Vague briefs caused duplicated work. Effort scaled by explicit rules (1 agent for simple facts, 2 to 4 for comparisons, more than 10 for complex research). Multi-agent runs used about 15 times the tokens of chat. Coding fits less well than research because it has fewer truly parallel parts. First-party claims about its own system, not independently checked.
- Skill authoring guide: test skills with every model that runs them. "What works perfectly for Opus might need more detail for Haiku."
- Earlier handoff research: plans for cheaper executors need small, self-contained tasks, each with files, a verification command, and its expected output (superpowers `writing-plans`), and goal commands work best with a measurable end state and the check that proves it. Inference: weak executors fail on undecided choices.
- Inference: the system prompt of Claude Code tells the agent not to spawn subagents unless asked, so delegation needs a standing permission in `AGENTS.md`, which user instructions let override defaults.

**Decision:** Build a `subagent-delegation` skill (roles, a Decide test, parallelism rules, a seven-part brief with a good and bad example, validation, recovery) and Adopt Claude Code subagent definitions for two workers, `task-worker` (all tools but spawning) and `research-worker` (no edits), both `model: haiku` and `effort: xhigh`. `AGENTS.md` gets a short Delegation section with the standing permission. Heavy skills name what to fan out. Alternatives considered: `CLAUDE_CODE_SUBAGENT_MODEL=haiku` with `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` (rejected: also forces built-in agents, sets no effort, and lives outside the repository), per-call `model` and `effort` only (kept as the fallback when the definitions are not installed), and the removed `implementation-plan` skill's plan files (rejected: a one-shot handoff without orchestrator validation). Revised the same day at the user's direction: the purpose is the lowest total usage, so delegation is the default, small tasks are batched, parallelism is used only for independent work, and validation uses the cheapest check that proves each claim.

**Sources:**

- Docs: [Claude Code subagents](https://code.claude.com/docs/en/sub-agents), [Claude Code model configuration](https://code.claude.com/docs/en/model-config), [Claude Code memory and imports](https://code.claude.com/docs/en/memory), and [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices).
- Write-ups: [Anthropic, How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) (2025-06-13).
- Repository: [obra/superpowers writing-plans](https://raw.githubusercontent.com/obra/superpowers/main/skills/writing-plans/SKILL.md).
- Docs from the earlier handoff research: [Antigravity /goal](https://antigravity.google/docs/commands/goal/), [Claude Code /goal](https://code.claude.com/docs/en/goal.md), and [Using Goals in Codex](https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex).

## Agent-First Documentation Set (2026-10-26)

**Brief:** one consistent format for `README.md`, `AGENTS.md`, `ARCHITECTURE.md`, `DATABASE.md`, `DESIGN.md`, `SECURITY.md`, `RESEARCH.md`, and similar, read mainly by agents, with no duplication and minimal tokens.

**Scope:** agents.md, Diataxis, Keep a Changelog, and this repository's skills. Searched 2026-10-26.

**Findings:**

- AGENTS.md is an open format, "a README for agents", stewarded by the Agentic AI Foundation and read by Codex, Jules, Aider, opencode, Cursor, Gemini CLI, Copilot's coding agent, and others. Suggested sections: overview, build and test commands, code style, testing, security. It complements the human README instead of cluttering it.
- Diataxis organises documentation around distinct needs (tutorials, how-to guides, reference, explanation).
- Keep a Changelog: an `Unreleased` section and Added, Changed, Deprecated, Removed, Fixed, Security groups.
- Inference: the doc content lists were spread across four skills with no shared format, no owner for `AGENTS.md`, `DATABASE.md`, `CONTRIBUTING.md`, or changelogs, and no rule for when a doc should not exist.

**Decision:** Build a `project-docs` skill with a documentation map (one question per file, a create-when rule, an owner skill), shared format rules (a `Purpose` and `Read when` line, one home per fact, about 200 lines per file), and one template per file. The owning skills now point to the templates instead of repeating content lists. A human-only `EXPLAINER.md` (`project-explainer`), following Diataxis's separation of explanation from reference, was removed 2026-10-27 at the user's request.

**Sources:**

- Standards: [AGENTS.md](https://agents.md/), [Diataxis](https://diataxis.fr/), and [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/).

## Kaggle Session Limits (2026-10-26)

**Brief:** the maximum run time of one Kaggle notebook session, to plan runs that finish their full scope in one session.

**Scope:** Kaggle docs and secondary sources. Searched 2026-10-26. Kaggle's notebook docs page renders with JavaScript and could not be read directly.

**Findings:**

- 12 hours per session for CPU and GPU, 9 hours for TPU: a comparison page that cites Kaggle's docs, checked 4 August 2026, and a PyPI package description agree. Older posts citing 9 hours for all sessions are outdated.
- The weekly GPU quota is about 30 hours and floats with demand. Secondary sources disagree on whether the docs fix the number.

**Decision:** `kaggle-jupyter-notebooks` plans against 12 hours (9 on TPU) minus a margin of at least 45 minutes, sizes elastic work from a runtime timing probe, and splits scope that cannot fit into independent notebooks without resuming. Confidence: medium, because no primary source was opened.

**Sources:**

- Secondary: [Clusy, Colab vs Kaggle](https://www.clusy.io/compare/colab-vs-kaggle) (claims checked 2026-08-04), and [kgz on PyPI](https://pypi.org/p/kgz).

## Windows Line Endings in Agent Diffs (2026-10-26)

**Brief:** stop agents analysing line-ending-only diffs on Windows.

**Scope:** local experiments with Git 2.54.0.windows.1 on 2026-10-26.

**Findings:**

- Git for Windows sets `core.autocrlf=true` in the system config. Formatters then write LF files and every touched file prints "LF will be replaced by CRLF the next time Git touches it".
- With LF in the index, a CRLF or LF working file shows no change under `autocrlf=true` or `input`, but shows as modified under `false`.
- With CRLF committed in the index, a file rewritten as LF shows as modified under every setting. Only renormalising the repository fixes it.
- `git diff --ignore-cr-at-eol --stat` omits files whose only change is line endings.

**Decision:** `core.autocrlf=input` in the global config (LF checkouts, LF commits, existing CRLF checkouts stay clean), editors set to LF, `* text=auto eol=lf` plus a one-time `git add --renormalize .` per affected repository, and one `AGENTS.md` rule to triage diffs with `--ignore-cr-at-eol`. Alternative considered: `autocrlf=false` (rejected: existing CRLF checkouts would show every file as modified).

## Source Weighting and Paper Fact-Checking (2026-11-02)

**Brief:** stop `internet-research` ranking sources by status, and make `latex-research-papers` fact-check every claim and reference before journal submission.

**Scope:** user direction on 2026-11-02. No external search was run for this decision.

**Findings:**

- Owners publish self-interested claims about their own outcomes. The user's example: a university's official placement statistics contradicted by student-run, student-reported placement data (such as [a student-run placements tracker](https://placements-tracker-btech2026.streamlit.app/)) and Reddit threads. Not independently verified here.
- The old rule "Primary sources first" and "Forums and issues are anecdotal" let status stand in for evidence quality.
- Journal reviewers check claims, numbers, and citations, so a citation that does not support its claim, or wrong metadata, is a rejection risk.

**Decision:** sources are weighed on transparency, verifiability, independence and incentives, recency, and relevance. First-party sources stay authoritative for what their owner defines but are checked against independent evidence on their own outcomes. Conflicts are reported with their evidence, never settled by authority. Research extracts full content (browser automation, PDFs, datasets) within legal access. Papers get a fact-check step: every claim traced to a result file or opened source, every reference checked for existence, access, metadata, retraction, and passage-level support. The reference list itself still holds only peer-reviewed papers, a venue convention, not a judgement of truth. Alternative considered: keeping a fixed source hierarchy with forums demoted (rejected: rewards status over evidence).

## Skill Linting, Tests, and CI (2026-11-03)

**Brief:** add automated checks so skill metadata, README consistency, and the two helper scripts cannot silently break, with Python 3.11 tooling, a permissive licence, and no account or paid service.

**Scope:** Agent Skills specification, PyPI and GitHub pages of `skills-ref`, `skillsaw`, and `skillscheck`, and a local trial of all three on this repository. Searched and run 2026-11-03.

**Findings:**

- The [Agent Skills specification](https://agentskills.io/specification) fixes `name` (1 to 64 lowercase letters, digits, and single hyphens, matching the folder) and `description` (1 to 1024 characters), recommends `SKILL.md` under 500 lines, and names `skills-ref validate` as its validator.
- `skills-ref` 0.1.1 (Apache-2.0, released 2026-01-10) says in its README it is "intended for demonstration purposes only" and "not meant to be used in production".
- `skillsaw` 0.22.0 (Apache-2.0, released 2026-10-16, about 1,575 commits, 17 contributors) checks spec front matter, broken internal references, unreferenced files, and content rules, with per-rule disabling in `.skillsaw.yaml`. On this repository: 0 errors and 4 warnings, of which 3 were false positives (it treats prose semicolon rules as Prettier-enforced) and 1 was real (the `research-driven-development` description lacked "Use when").
- `skillscheck` 0.9.7 reported 18 warnings, mostly "user-centric trigger" on `Use when the user asks`, a phrasing Anthropic's own spec examples use. Too opinionated for this repository.
- No linter knows this repository's own conventions: only `name` and `description` in front matter, the required body sections, `agents/openai.yaml` fields, and the README Skills table and folder count. The README said 16 skill folders while there were 14.
- Writing tests exposed six script bugs: `notebook_doctor.py` wrote CRLF on Windows, `repair` crashed on format 4.4 notebooks, `inspect` flagged missing IDs on 4.4 notebooks, and positional `mp_context` was flagged as a fork pool. `paper_check.py` resolved `\input{a.v2}` to `a.tex` and crashed on a missing `--tectonic` path. A non-raw docstring also printed `\ref` as a carriage return.

**Decision:** Adopt `skillsaw` for spec and content linting, with two noisy rules disabled and their reasons in `.skillsaw.yaml`. Build `scripts/check_repo.py` for the repository-specific conventions only. Add pytest tests for both scripts, ruff, pinned `requirements.txt`, a SHA-pinned GitHub Actions workflow running every check, and Dependabot. Alternatives considered: `skills-ref` (rejected: demonstration only, spec checks only), `skillscheck` (rejected: opinionated warnings contradict the spec's own examples), the skillsaw GitHub Action (rejected: posts PR comments and needs write permissions, while a plain CLI step needs only `contents: read`).

**Sources:**

- Standards: [Agent Skills specification](https://agentskills.io/specification).
- Registries: [skills-ref on PyPI](https://pypi.org/project/skills-ref/), [skillsaw on PyPI](https://pypi.org/project/skillsaw/), and [skillscheck on PyPI](https://pypi.org/project/skillscheck/).
- Repositories: [agentskills/agentskills skills-ref](https://github.com/agentskills/agentskills/tree/main/skills-ref) and [stbenjam/skillsaw](https://github.com/stbenjam/skillsaw).
- Docs: [skillsaw configuration](https://skillsaw.org/configuration/).

## Naming Conventions and Skill Prompt Design (2026-11-08)

**Brief:** one repository-wide naming standard for people and agents, and skill text that small models follow reliably, without new paid or account-bound tools.

**Scope:** Anthropic skill authoring guide, ls-lint and eslint-plugin-check-file on npm, ruff rules, and this repository's own files. Searched 2026-11-08. The Reddit advice the user cited (outcomes over method, concise rules, good and bad examples, explicit negative constraints) was taken from the request, not from opened threads.

**Findings:**

- The authoring guide recommends consistent skill names (gerunds, noun phrases, or action forms, without mixing), descriptive file names ("`form_validation_rules.md`, not `doc2.md`"), one term per concept, input and output examples where output style matters, a contents list in references over 100 lines, and forward slashes in paths.
- `@ls-lint/ls-lint` 2.3.2 (MIT, updated 2026-10-17) lints file and directory names from `.ls-lint.yml`. `eslint-plugin-check-file` 3.3.2 (Apache-2.0, updated 2026-07-18) does the same inside ESLint. Ruff's pep8-naming rules (`N`) check Python identifiers.
- This repository mixed conventions: two references named only `fixes.md`, `paper_check.py` beside `check_repo.py`, a PascalCase `Resume.tex` asset, headings capitalising "And", "To", and "Of" in some files but not others, US "Rationalizations" against the Indian English rule, and test fixtures named `paper` and `doctor`. A message in `check_paper.py` pointed to a "Bookmarks" section that did not exist.
- Inference: names that state their kind and responsibility let an agent find a file by search on the first try, and a checker stops drift that a style note alone does not.

**Decision:** Build a harness-neutral `naming-conventions` skill (precedence from external contracts to defaults, a defaults table, semantic rules, examples) that target repositories record in `AGENTS.md`. Here, rename the outliers (`check_paper.py`, `latex-fixes.md`, `environment-fixes.md`, `resume-template.tex`), keep the 14 existing skill names because renaming breaks installed links and invocations, extend `scripts/check_repo.py` to enforce file names, heading case, H1 against `display_name`, intent map coverage, and worker definitions, and enable ruff `N`. Add good and bad examples to the skills where output style matters. Alternatives considered: ls-lint for this repository (runner-up: a second Node tool for checks the existing Python checker covers in a few lines), and renaming every skill to gerunds (rejected: breaks links for no reader gain).

**Sources:**

- Docs: [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) and [Ruff rules](https://docs.astral.sh/ruff/rules/).
- Repositories and registries: [loeffel-io/ls-lint](https://github.com/loeffel-io/ls-lint), [@ls-lint/ls-lint on npm](https://www.npmjs.com/package/@ls-lint/ls-lint), and [eslint-plugin-check-file on npm](https://www.npmjs.com/package/eslint-plugin-check-file).

## Skill Consolidation and Cost-Aware Delegation (2026-11-13)

**Brief:** at the user's request, merge redundant skills, upgrade every skill to a production workflow standard with examples, make research the default, stop agents deferring to user-suggested methods, ban semicolons and em dashes everywhere, and find out why delegation to Haiku workers seemed to raise total usage.

**Scope:** Claude API pricing (claude-api skill, cached 2026-11-03), Claude Code costs docs, Anthropic skill authoring best practices, addyosmani/agent-skills (README, source-driven-development, doubt-driven-development, git-workflow-and-versioning), obra/superpowers writing-skills, nextlevelbuilder/ui-ux-pro-max, Anthropic's frontend-design skill, OWASP Top 10:2025 coverage. Searched 2026-11-13.

**Findings:**

- Prices per million tokens: Opus 5.5 $4 input and $20 output, Haiku 5.5 $0.10 and $0.50, so a Haiku token costs about a fortieth of an Opus token. Haiku 5.5 effort defaults to `medium` and supports `low` to `max`.
- The Claude Code costs docs list subagents as a cause of rising usage ("every subagent ... sends its own requests on top of the main conversation's"), recommend subagents for verbose operations so only a summary returns, and show subagent share under `/usage` attribution on subscription plans. Effort level drives thinking tokens, which bill as output.
- Inference: the per-token saving is real, but each spawn adds an orchestrator-written brief, a cold start, a report re-read on later orchestrator turns, validation, and retries. Delegating small or decision-heavy tasks by default can therefore cost more than doing them inline, and `xhigh` on mechanical work multiplies worker thinking tokens. The user's hunch was not measured here. `/usage` attribution is the way to check it.
- addyosmani/agent-skills: skills are workflows with steps, checkpoints, exit criteria, anti-rationalisation tables, red flags, and evidence-based verification. Its source-driven-development skill reads the dependency file for exact versions and fetches the official docs for them before writing framework code.
- Anthropic best practices: examples convey output style better than descriptions, feedback loops (validate, fix, repeat), test skills with every model that runs them, keep `SKILL.md` under 500 lines.
- obra/superpowers writing-skills: write a skill against observed failures, then pressure-test it in a fresh context and add counters for new rationalisations.
- ui-ux-pro-max: priority-ordered UI rules (accessibility, touch, performance, style, layout, typography, animation, forms, navigation, charts) with concrete thresholds. Anthropic's frontend-design skill lists generic AI aesthetics to avoid and ends with removing one element. Neither requires studying real reference products, which this repository adds.
- OWASP Top 10:2025 adds Software Supply Chain Failures and Mishandling of Exceptional Conditions (secondary sources, the OWASP page was not opened).
- skillsaw ran only 13 of 44 rules because `.skillsaw.yaml` had no `version`.

**Decision:**

- Merge `research-driven-development` into `internet-research` (one research skill with Answer and Build modes), `readme-generator` into `project-docs` (one documentation skill with shared format rules), and `resume-tailoring` with `linkedin-project-description` into `resume-and-linkedin` (shared grounding and compression rules). Other skills stay separate because their workflows differ.
- `AGENTS.md`: Research section (memory is a lead, research by default), Judgement section (user goals bind, suggested methods are candidates to compare, Ask rule unchanged), Writing section (no semicolons or em dashes, required syntax exempt), Delegation rewritten to inline by default. The user's framing that humans are inferior to AI was not encoded: the rules rest on evidence, not on who proposes an idea.
- `subagent-delegation`: delegate only reading-heavy work whose result compresses to a short checkable report, pick the lowest effort per task (`low`, `medium`, `high`, `xhigh` ceiling, never `max`), and measure with `/usage`. Worker definitions default to `effort: medium`.
- Every skill gains `## Process` and `## Examples` (Bad and Good), enforced by `scripts/check_repo.py`, which also fails on any em dash or semicolon outside Markdown code. `frontend-design` studies 3 to 5 real references and designs to beat them. `.skillsaw.yaml` pins `version: 0.22.0`.
- Alternatives considered: keeping delegation as the default with lower effort only (rejected: the fixed spawn cost remains for small tasks), merging `internet-research` and `subagent-delegation` research fan-out (rejected: different workflows), and a separate `references/` file for every skill's examples (rejected: examples are needed on every run, so they stay inline).

**Sources:**

- Docs: [Claude Code costs](https://code.claude.com/docs/en/costs), [Skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices).
- Repositories: [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills), [obra/superpowers writing-skills](https://github.com/obra/superpowers/blob/main/skills/writing-skills/SKILL.md), [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill), [anthropics/skills frontend-design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md).
- Secondary: [Qualys, What Changed in OWASP Top 10 2025](https://blog.qualys.com/qualys-insights/2026/06/15/what-changed-in-owasp-top-10-2025-and-recommendations-for-each-category), [The Register, OWASP Top 10 2025](https://www.theregister.com/2025/11/11/new_owasp_top_ten_broken/).
