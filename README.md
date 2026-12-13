# Agent Skills

Reusable agent skills and global agent rules for Claude Code, OpenCode, Antigravity, and Codex, plus worker subagents for Claude Code. Each skill is a folder with a `SKILL.md` whose front matter `description` tells the agent when to use it, and whose body tells it how. `AGENTS.md` holds the rules every task follows. This is not an application or package: there is nothing to build or deploy.

## Table of Contents

1. [Skills](#skills)
2. [Orchestration](#orchestration)
3. [Installation](#installation)
4. [Repository Structure](#repository-structure)
5. [Notebook Helper](#notebook-helper)
6. [Paper Checker](#paper-checker)
7. [Writing and Maintaining Skills](#writing-and-maintaining-skills)
8. [Naming Conventions](#naming-conventions)
9. [Checks](#checks)
10. [Troubleshooting](#troubleshooting)
11. [Known Limitations](#known-limitations)
12. [Licence](#licence)
13. [Documentation](#documentation)

## Skills

| Skill                      | Purpose                                                                                                                                                                                       |
| -------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `frontend-design`          | Critique first, then reference-driven UI across every screen: one home per action, few unique CSS values, Title Case copy, light and dark modes, and a screenshot review loop until clean.    |
| `git-commit-and-push`      | Docs check and full local CI until green, then logically scoped, factual commits in a strict format with no AI attribution, secret and `.gitignore` checks, and push.                         |
| `internet-research`        | Current, cited research and reuse-before-build decisions (Adopt, Adapt, Borrow, Build), weighing every source on its evidence.                                                                |
| `kaggle-jupyter-notebooks` | Safe notebook editing for Kaggle GPU T4 x2, with full hardware use, per-cell explanations, progress, metrics, and an output zip.                                                              |
| `latex-research-papers`    | Best-fit journal's official LaTeX template, every claim and reference fact-checked, no first person, Tectonic compile with no overflow, clean floats, and links.                              |
| `naming-conventions`       | One consistent, descriptive naming standard per repository for every kind of identifier, recorded in `AGENTS.md` and enforced by linters.                                                     |
| `production-architecture`  | Whole-repo re-architecture for production readiness, modularity, and zero redundancy, a one-command local launcher, and end-to-end tests of every screen, control, and endpoint, gated in CI. |
| `project-docs`             | Verified README, changelog, and the agent-first doc set (`AGENTS.md`, `ARCHITECTURE.md`, and others), one purpose per file, with a checker for links, commands, and format.                   |
| `repo-local-workspace`     | Keeps tools, caches, logs, outputs, and temp files in a Git-ignored folder, and commits helper scripts used repeatedly to `scripts/`.                                                         |
| `resume-and-linkedin`      | Single-page LaTeX resume from ground-truth documentation, and impact-led LinkedIn project (500 characters) and experience (1,000) text, with no invented claims.                              |
| `security-hardening`       | Scans the whole repository and its history against OWASP Top 10:2025 and more, then fixes and verifies every finding with a regression test.                                                  |
| `skill-improvement`        | Records each solved hard problem where it loads when it recurs, and keeps every skill to the workflow anatomy (steps, examples, verification).                                                |
| `subagent-delegation`      | Delegates to low-cost workers only when it lowers total usage, at the lowest effort that succeeds, with short briefs and cheap validation.                                                    |

Invoking skills by name, such as `/frontend-design /production-architecture`, runs each one end to end: every step, script, and output, over the arguments given or else everything the skill covers in the current repository, without pausing to ask whether to continue, and closing with its Verification checklist. `AGENTS.md` (Skills) holds the rule.

`internet-research` is the entry point for non-trivial work. `AGENTS.md` makes research the default because model knowledge is a dated snapshot: the agent checks current docs for the versions in use and looks for existing solutions before building. It picks a depth (Quick or Full), judges sources on evidence rather than status, and records lasting decisions in a `RESEARCH.md` at the target repository's root. The prior art behind this repository's own design is in [RESEARCH.md](RESEARCH.md).

`skill-improvement` closes the loop. `AGENTS.md` tells the agent to search the skills for an error's text before debugging it, and to record every hard problem it solves in the skill that loads when the problem recurs. Fixes with no owning skill go in `skill-improvement/references/environment-fixes.md`.

`project-docs` owns the documentation of target repositories, the README included: which file answers which question, when a file should exist, and one template per file. The skills that write `ARCHITECTURE.md`, `DESIGN.md`, `SECURITY.md`, and `RESEARCH.md` follow its templates.

What changed and what to do after pulling is in [CHANGELOG.md](CHANGELOG.md).

## Orchestration

The goal is the lowest total usage for a correct result. The main session works inline by default and spawns a worker only when `subagent-delegation` shows it is cheaper, typically for reading-heavy work (many files, long logs, many web pages) whose result is a short, checkable summary.

| Harness     | Main session                | Workers (`task-worker`, `research-worker`)                      |
| ----------- | --------------------------- | --------------------------------------------------------------- |
| Claude Code | Opus 5.5 at `medium` effort | Haiku 5.5, `medium` by default, `low` to `xhigh` per task       |
| Antigravity | Any                         | None: delegation is not verified here, so the work stays inline |
| OpenCode    | Any                         | None: delegation is not verified here, so the work stays inline |
| Codex       | Any                         | None: delegation is not verified here, so the work stays inline |

The settings, commands, and the reasons behind them are in `subagent-delegation` (Harness Settings). The worker definitions are in `subagent-delegation/assets/claude-code-agents/`.

## Installation

There is no install script. Link each part into your agent or harness, so edits made by `skill-improvement` from any project land in this repository. Run the commands from the repository root.

### Claude Code

On Windows a directory junction needs no administrator rights. Skills, one junction per skill folder:

```powershell
foreach ($d in Get-ChildItem -Directory | Where-Object { Test-Path "$($_.FullName)\SKILL.md" }) {
  $link = "$HOME\.claude\skills\$($d.Name)"
  if (-not (Test-Path $link)) { New-Item -ItemType Junction -Path $link -Target $d.FullName }
}
```

After a skill is merged or renamed, delete the stale link with `cmd /c rmdir "$HOME\.claude\skills\<old-name>"` (it removes only the junction, while `Remove-Item -Recurse` in Windows PowerShell 5.1 can delete the target's contents) and rerun the loop above.

Worker subagents, when `~/.claude/agents` does not exist yet:

```powershell
New-Item -ItemType Junction -Path "$HOME\.claude\agents" -Target "$PWD\subagent-delegation\assets\claude-code-agents"
```

Global rules: make `~/.claude/CLAUDE.md` a one-line import of `AGENTS.md`, so it never drifts from this repository. The import escapes spaces in the path with backslashes, and the file is written without a byte order mark:

```powershell
$import = "@" + ($PWD.Path -replace '\\', '/' -replace ' ', '\ ') + "/AGENTS.md"
[IO.File]::WriteAllText("$HOME\.claude\CLAUDE.md", $import + "`n")
```

On POSIX use `ln -s "$PWD/<skill>" ~/.claude/skills/<skill>`, `ln -s "$PWD/subagent-delegation/assets/claude-code-agents" ~/.claude/agents`, and an import line such as `@/path/to/Agent-Skills/AGENTS.md` in `~/.claude/CLAUDE.md`.

### OpenCode

OpenCode reads `~/.claude/skills` for compatibility, so the skill junctions above cover it. It reads global rules only from `~/.config/opencode/AGENTS.md` and does not expand `@` imports, so link `AGENTS.md` itself:

```powershell
New-Item -ItemType SymbolicLink -Path "$HOME\.config\opencode\AGENTS.md" -Target "$PWD\AGENTS.md"
```

A file symlink needs Windows Developer Mode or an elevated shell, unlike the junctions above. Inside this repository the project `AGENTS.md` loads too, so a session here sees the same rules twice.

OpenCode V2 does not read `~/.claude/agents`, and `subagent-delegation` keeps OpenCode sessions inline, so no worker definitions are installed for it.

Check that the skills are found and their descriptions are used:

1. `opencode debug skill` lists every skill folder with its description.
2. In a new session, ask `Audit the names in this repository.` without naming a skill. The session loads `naming-conventions`.

These steps follow the OpenCode docs. They have not been run here, because OpenCode is not installed on the machine that maintains this repository.

### Google Antigravity

Skills and global rules live under `~/.gemini/config/`. Antigravity skips Windows directory junctions during folder scans and fails to parse JSON manifests that start with a UTF-8 byte order mark, so register the repository skills via a BOM-free `skills.json` manifest, and symlink `AGENTS.md` (run in PowerShell from the repository root):

```powershell
New-Item -ItemType Directory -Force "$HOME\.gemini\config" | Out-Null
$repo = $PWD.Path -replace '\\', '/'
[IO.File]::WriteAllText("$HOME\.gemini\config\skills.json", "{`"entries`":[{`"path`":`"$repo`"}]}`n")

cmd.exe /c "mklink `"$HOME\.gemini\config\AGENTS.md`" `"$PWD\AGENTS.md`""
```

On POSIX use `ln -s "$PWD/AGENTS.md" ~/.gemini/config/AGENTS.md` and the same `skills.json` manifest with a `"$PWD"` path. Antigravity loads `~/.gemini/config/AGENTS.md` as an always-on global rule (`user_global`). It discards a file in `~/.gemini/config/rules/` that lacks YAML frontmatter with a `trigger` value, so do not put `AGENTS.md` there. Antigravity custom subagents are not installed, because `subagent-delegation` keeps Antigravity sessions inline. Delete any `~/.gemini/config/agents.json` left from an earlier install. If stale junctions exist in `~/.gemini/config/skills/`, remove each with `cmd /c rmdir "$HOME\.gemini\config\skills\<name>"` so they do not mislead future checks.

### Codex

Codex reads personal skills from `~/.agents/skills` and follows symlinked skill folders. It reads global rules from `~/.codex/AGENTS.md` (or `$CODEX_HOME/AGENTS.md`) and does not document `@` imports, so link `AGENTS.md` itself. `agents/openai.yaml` in each skill is the Codex skill metadata file.

```powershell
New-Item -ItemType Directory -Force "$HOME\.agents\skills", "$HOME\.codex" | Out-Null
foreach ($d in Get-ChildItem -Directory | Where-Object { Test-Path "$($_.FullName)\SKILL.md" }) {
  $link = "$HOME\.agents\skills\$($d.Name)"
  if (-not (Test-Path $link)) { New-Item -ItemType Junction -Path $link -Target $d.FullName }
}
cmd.exe /c "mklink `"$HOME\.codex\AGENTS.md`" `"$PWD\AGENTS.md`""
```

On POSIX use `ln -s "$PWD/<skill>" ~/.agents/skills/<skill>` and `ln -s "$PWD/AGENTS.md" ~/.codex/AGENTS.md`. OpenCode also reads `~/.agents/skills`, so after this it finds each skill twice with identical content, which is harmless. Codex custom subagents (TOML files in `~/.codex/agents/`) are not installed, because `subagent-delegation` keeps Codex sessions inline.

Any other harness, or one without subagents, runs the `subagent-delegation` method inline. A harness that does not follow links needs a copy of each skill folder (`SKILL.md`, `agents/`, `references/`, `scripts/`, `assets/`, `evals/`), recopied after every change.

`agents/openai.yaml` in each skill is optional metadata (`display_name`, `short_description`, `default_prompt`, `allow_implicit_invocation`) for harnesses that read it. Others ignore it.

### Verify the Links

Each skill folder should appear once as a junction in `~/.claude/skills/`, `~/.claude/agents` should be a junction to `subagent-delegation/assets/claude-code-agents/`, the global rules files should resolve to this repository's `AGENTS.md`, and Antigravity's manifest should load every skill:

```powershell
Get-ChildItem "$HOME\.claude\skills" -Force |
  Select-Object Directory, Name, LinkType, Target
Get-Item "$HOME\.claude\agents", "$HOME\.claude\CLAUDE.md", "$HOME\.config\opencode\AGENTS.md", "$HOME\.gemini\config\AGENTS.md", "$HOME\.codex\AGENTS.md" |
  Select-Object FullName, LinkType, Target
Get-Content "$HOME\.gemini\config\skills.json"
agy -p "List every skill in <skills>." --model gemini-4-hydrogen-low
```

`~/.claude/skills/synced` is Claude Code's own cache, not part of this repository. `~/.claude/CLAUDE.md` is a regular file whose `@` import points at `AGENTS.md`.

## Repository Structure

```text
.
|-- .github/
|   |-- dependabot.yml
|   `-- workflows/ci.yml
|-- scripts/
|   |-- check_all.py
|   `-- check_repo.py
|-- tests/
|   |-- conftest.py
|   |-- test_check_all.py
|   |-- test_check_career_text.py
|   |-- test_check_commit_message.py
|   |-- test_check_docs.py
|   |-- test_check_paper.py
|   |-- test_check_repo.py
|   |-- test_check_title_case.py
|   |-- test_count_name_styles.py
|   `-- test_notebook_doctor.py
|-- <skill>/
|   |-- SKILL.md
|   `-- agents/openai.yaml
|-- frontend-design/
|   |-- evals/evals.json
|   |-- references/copy-and-review.md
|   |-- references/css-consistency.md
|   |-- references/custom-controls.md
|   |-- references/quality-bar.md
|   |-- scripts/check_title_case.py
|   `-- scripts/collect-page-facts.js
|-- git-commit-and-push/scripts/check_commit_message.py
|-- kaggle-jupyter-notebooks/
|   |-- evals/evals.json
|   |-- references/kaggle-authoring.md
|   |-- references/notebook-maintenance.md
|   |-- references/runtime-budget.md
|   `-- scripts/notebook_doctor.py
|-- latex-research-papers/
|   |-- evals/evals.json
|   |-- references/latex-fixes.md
|   |-- references/submission-copies.md
|   `-- scripts/check_paper.py
|-- naming-conventions/scripts/count_name_styles.py
|-- production-architecture/
|   |-- evals/evals.json
|   |-- references/end-to-end-testing.md
|   |-- references/local-launch.md
|   |-- references/playwright-suite.md
|   `-- references/production-checklist.md
|-- project-docs/
|   |-- references/doc-templates.md
|   |-- references/notebook-walkthrough.md
|   `-- scripts/check_docs.py
|-- resume-and-linkedin/
|   |-- assets/resume-template.tex
|   `-- scripts/check_career_text.py
|-- security-hardening/
|   |-- evals/evals.json
|   `-- references/scanner-fixes.md
|-- skill-improvement/references/environment-fixes.md
|-- subagent-delegation/assets/claude-code-agents/
|   |-- research-worker.md
|   `-- task-worker.md
|-- .gitattributes
|-- .gitignore
|-- .prettierignore
|-- .prettierrc.json
|-- .skillsaw.yaml
|-- AGENTS.md
|-- CHANGELOG.md
|-- CONTRIBUTING.md
|-- LICENSE
|-- README.md
|-- RESEARCH.md
|-- package-lock.json
|-- package.json
|-- pyproject.toml
|-- requirements-dev.txt
`-- requirements.txt
```

`<skill>` stands for each of the 13 skill folders listed above. Each has a `SKILL.md` (the instructions) and an `agents/openai.yaml` (optional harness metadata).

| Path                                                               | Purpose                                                                                                                            |
| ------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------- |
| `*/evals/evals.json`                                               | Test prompts with assertions for five high-risk skills, run by hand after a change to the skill.                                   |
| `frontend-design/references/copy-and-review.md`                    | Title Case and UI copy rules, the hierarchy review loop tests, and screenshot saving.                                              |
| `frontend-design/references/css-consistency.md`                    | Counting unique CSS values with Project Wallace, token budgets, and the lint rules that keep them.                                 |
| `frontend-design/references/custom-controls.md`                    | Browser-native UI to replace with custom components.                                                                               |
| `frontend-design/references/quality-bar.md`                        | What the finished interface must do, by area.                                                                                      |
| `frontend-design/scripts/check_title_case.py`                      | Lists UI strings that are not in Title Case.                                                                                       |
| `frontend-design/scripts/collect-page-facts.js`                    | Lists a rendered screen's strings, repeated actions, overflow, clipping, and small tap targets.                                    |
| `git-commit-and-push/scripts/check_commit_message.py`              | Checks commit messages against the format.                                                                                         |
| `kaggle-jupyter-notebooks/references/kaggle-authoring.md`          | Hardware use, liveness logging, deadlock prevention, metrics, output layout, final zip cell.                                       |
| `kaggle-jupyter-notebooks/references/notebook-maintenance.md`      | Hidden state, output policy, and merge conflicts.                                                                                  |
| `kaggle-jupyter-notebooks/references/runtime-budget.md`            | Kaggle session time limit, elastic work, splitting into several notebooks.                                                         |
| `kaggle-jupyter-notebooks/scripts/notebook_doctor.py`              | Notebook maintenance CLI ([Notebook Helper](#notebook-helper)).                                                                    |
| `latex-research-papers/references/latex-fixes.md`                  | Overflow, float placement, bibliography, and link fixes, and the Tectonic install.                                                 |
| `latex-research-papers/references/submission-copies.md`            | The anonymised, title-page, and no-references copies.                                                                              |
| `latex-research-papers/scripts/check_paper.py`                     | Tectonic compile plus layout, reference, and citation checks ([Paper Checker](#paper-checker)).                                    |
| `naming-conventions/scripts/count_name_styles.py`                  | Counts the casing styles of files and folders.                                                                                     |
| `production-architecture/references/end-to-end-testing.md`         | Complete, measured end-to-end coverage, gated in CI.                                                                               |
| `production-architecture/references/local-launch.md`               | Choosing and building the one-command local launcher.                                                                              |
| `production-architecture/references/playwright-suite.md`           | Guard fixture, UI coverage gate, explorer, and sharded CI job for web apps.                                                        |
| `production-architecture/references/production-checklist.md`       | Configuration, errors, logs, data, and scaling requirements.                                                                       |
| `project-docs/references/doc-templates.md`                         | One template per project doc.                                                                                                      |
| `project-docs/references/notebook-walkthrough.md`                  | Cell-by-cell README rules for notebook repositories.                                                                               |
| `project-docs/scripts/check_docs.py`                               | Checks a repository's docs for broken links, missing scripts, format, and stale dates.                                             |
| `resume-and-linkedin/assets/resume-template.tex`                   | Single-page LaTeX resume template, copied to `Resume.tex` in a new resume workspace.                                               |
| `resume-and-linkedin/scripts/check_career_text.py`                 | Checks page count, layout, bullets, length, and wording.                                                                           |
| `security-hardening/references/scanner-fixes.md`                   | checkov, gitleaks, and zizmor quirks in CI.                                                                                        |
| `skill-improvement/references/environment-fixes.md`                | Tool and environment fixes that no other skill owns.                                                                               |
| `subagent-delegation/assets/claude-code-agents/task-worker.md`     | Claude Code worker that makes one briefed change and reports its checks.                                                           |
| `subagent-delegation/assets/claude-code-agents/research-worker.md` | Read-only Claude Code worker that answers one briefed question with evidence.                                                      |
| `scripts/check_all.py`                                             | Runs every check in [Checks](#checks), locally and in CI.                                                                          |
| `scripts/check_repo.py`                                            | This repository's own conventions ([Checks](#checks)).                                                                             |
| `tests/`                                                           | pytest tests for every script.                                                                                                     |
| `.github/workflows/ci.yml`                                         | Runs `scripts/check_all.py` on Ubuntu and Windows for each push to `main`, each pull request, and weekly, plus a dependency audit. |
| `.github/dependabot.yml`                                           | Monthly update pull requests for pip, npm, and the pinned GitHub Actions.                                                          |
| `requirements.txt`                                                 | Pinned packages that the helper scripts need.                                                                                      |
| `requirements-dev.txt`                                             | `requirements.txt` plus the pinned tools that the checks need.                                                                     |
| `package.json`, `package-lock.json`                                | Pinned Prettier.                                                                                                                   |
| `pyproject.toml`                                                   | ruff, mypy, pytest, and coverage settings only. This is not a Python package.                                                      |
| `.skillsaw.yaml`                                                   | skillsaw lint settings, with each disabled rule's reason.                                                                          |
| `.gitattributes`                                                   | LF normalisation, and fonts, images, PDFs, and zips as binary.                                                                     |
| `.prettierrc.json`, `.prettierignore`                              | Prettier settings (tabs, tab width 2) and the local folders it skips.                                                              |

## Notebook Helper

[kaggle-jupyter-notebooks/scripts/notebook_doctor.py](kaggle-jupyter-notebooks/scripts/notebook_doctor.py) needs Python 3.11 or later and `nbformat`. Install the pinned packages into a repository-local virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt --cache-dir .cache\pip
.\.venv\Scripts\python .\kaggle-jupyter-notebooks\scripts\notebook_doctor.py --help
```

On POSIX shells use `./.venv/bin/python` and forward slashes. The helper writes notebooks and exported code with LF line endings on every OS.

| Subcommand     | Purpose                                                                                                                                                                                                           |
| -------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `inspect`      | Metadata, cell counts, output size (warns above 5 MiB), cell ID and execution count health, hidden-state warnings.                                                                                                |
| `validate`     | `nbformat` validation plus duplicate cell ID check.                                                                                                                                                               |
| `repair`       | Converts to format 4.5 or later, normalises, and fixes missing or duplicate cell IDs.                                                                                                                             |
| `clean`        | Clears outputs and execution counts. `--drop-widgets` also removes widget state.                                                                                                                                  |
| `export-code`  | Writes code cells to a Python file with cell index and ID markers (`--output`).                                                                                                                                   |
| `check-kaggle` | Static checks: markdown overview first, markdown before every code cell, code syntax, flushed progress logging, no fork-based pools, `/kaggle/working` outputs, no machine paths, final zip cell with `FileLink`. |
| `diff`         | Semantic diff of two notebooks by cell source, type, outputs, and execution counts.                                                                                                                               |

`repair` and `clean` accept `--backup`. Inside a Git repository, backups go to `<repo>/.agent-local/backups/`, and outside one, next to the notebook. The helper never executes notebooks. Runtime behaviour is verified only by running on Kaggle.

## Paper Checker

[latex-research-papers/scripts/check_paper.py](latex-research-papers/scripts/check_paper.py) needs Python 3.11 or later and a Tectonic binary. It uses `--tectonic <path>`, else `$TECTONIC`, else `tectonic` on `PATH`, else `tectonic.exe` in the paper folder, its parents, and their direct subfolders. The PDF checks need `pypdf`, and `--render` also needs `pypdfium2` and `pillow`. Without them those checks are skipped. Install them into a repository-local virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt --cache-dir .cache\pip
.\.venv\Scripts\python .\latex-research-papers\scripts\check_paper.py <paper>\main.tex --render .agent-local\output\paper-pages
```

| Option              | Purpose                                                                                                                    |
| ------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| `--tectonic <path>` | Tectonic binary to use.                                                                                                    |
| `--outdir <dir>`    | Build directory, default `<repo>/.agent-local/tmp/latex-build/`.                                                           |
| `--allow <regex>`   | Accept a log or BibTeX line confirmed harmless in the PDF, such as a template-internal overfull box.                       |
| `--allow-books`     | Accept scholarly books and chapters, for a thesis or a venue that allows them. Preprints still fail.                       |
| `--render <dir>`    | Render every page to `page-NN.png` for visual inspection.                                                                  |
| `--check-links`     | Request every external link in the PDF and print its HTTP status, and fail on cited DOIs that Crossref lists as retracted. |

It compiles with `--keep-logs --keep-intermediates` and `TECTONIC_CACHE_DIR=<repo>/.cache/tectonic`. It exits 1 on TeX errors, overfull boxes, missing glyphs, undefined or duplicate labels, BibTeX warnings, broken references, missing or uncited bibliography entries, book entries (unless `--allow-books`) or preprint entries (arXiv, bioRxiv, medRxiv, SSRN, `eprint`), unreferenced or unlabelled figures and tables, numeric citations out of order of first appearance, or no `hyperref`, and, with `pypdf`, on `??` in the PDF, cited DOIs or URLs that are not links, and body figures or tables more than one page after their first mention. Labels of a document named by `\externaldocument` (`xr` or `xr-hyper`, such as a separate supplementary PDF) count as valid references, read from its `.aux` next to the main file, and entries cited only by that document are not reported as uncited. First-person words, semicolons, underfull boxes, other warnings, bare URLs, and entries without a DOI or URL are listed without failing. Visual overflow still needs a look at the rendered pages.

## Writing and Maintaining Skills

Skills are workflows the agent executes, not guidance it skims ([addyosmani/agent-skills](https://github.com/addyosmani/agent-skills)). They load in three levels ([Anthropic skill authoring best practices](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices)):

1. `name` and `description` of every skill: loaded in every session, so this is the most expensive text in the repository.
2. `SKILL.md` body: loaded only when the skill triggers.
3. `references/`, `scripts/`, `assets/`, `evals/`: read or run only when the body points to them for the current task.

`skill-improvement` defines the Skill Anatomy (`SKILL.md` sections, character budgets, `references/` split, and `scripts/`) and the authoring, merging, and upgrade workflow, enforced here by `scripts/check_repo.py` and `skillsaw`. Beyond that:

- Never contradict `AGENTS.md`. Where a skill's hard constraint blocks a fix, the skill says to report the issue instead.
- Update `SKILL.md`, `agents/openai.yaml`, `CHANGELOG.md`, and this README together when a skill is added, renamed, merged, or changes behaviour, and re-create the installed links.
- Never commit `.venv/`, `.cache/`, or `.agent-local/`. Run `scripts/check_all.py` before committing.

## Naming Conventions

This repository applies `naming-conventions` to itself. `scripts/check_repo.py` and ruff enforce every rule marked as checked.

| Kind                                         | Convention                                                                                                     | Example                                | Checked  |
| -------------------------------------------- | -------------------------------------------------------------------------------------------------------------- | -------------------------------------- | -------- |
| Skill folders and `name`                     | kebab-case noun phrase naming the domain or outcome                                                            | `security-hardening`                   | skillsaw |
| Reference, asset, and agent definition files | kebab-case                                                                                                     | `latex-fixes.md`                       | Yes      |
| Fix catalogues                               | `<area>-fixes.md`                                                                                              | `scanner-fixes.md`                     | No       |
| Python scripts                               | snake_case, single-purpose scripts start with a verb, multi-command tools name their object and role           | `check_paper.py`, `notebook_doctor.py` | Yes      |
| Python identifiers and tests                 | PEP 8, tests `test_<script>.py`                                                                                | `test_check_paper.py`                  | ruff `N` |
| Root docs                                    | UPPERCASE `.md`                                                                                                | `RESEARCH.md`                          | No       |
| Markdown headings                            | Title Case with articles, coordinating conjunctions, and short prepositions lowercase, tool names in backticks | `## Writing and Maintaining Skills`    | Yes      |
| SKILL.md H1                                  | Title Case of the skill name, equal to `display_name` in `agents/openai.yaml`                                  | `# Git Commit and Push`                | Yes      |
| Required sections                            | Fixed names, Indian English spelling                                                                           | `## Common Rationalisations`           | Yes      |
| Agent definition `name`                      | Equal to its file name, by role                                                                                | `task-worker`                          | Yes      |

Existing skill names are kept unless a merge retires them, because renaming breaks every installed link and every invocation by name. Merged skills take the surviving skill's name, or a new name when neither covers the merged scope (`resume-and-linkedin`).

## Checks

One command runs everything, locally and in CI ([.github/workflows/ci.yml](.github/workflows/ci.yml)). Set up once from the repository root, with Python 3.11 or later and Node.js:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-dev.txt --cache-dir .cache\pip
npm ci --cache .cache\npm
```

Then:

```powershell
.\.venv\Scripts\python scripts\check_all.py
.\.venv\Scripts\python scripts\check_all.py --audit
npm run format
```

`--audit` checks the pinned packages for known vulnerabilities and needs the network. `npm run format` fixes what Prettier reports.

| Check                                | What it verifies                                                                                                                                                                                                                                                                                    |
| ------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ruff`                               | Lint, PEP 8 naming, and formatting of the Python helper scripts and tests.                                                                                                                                                                                                                          |
| `mypy`                               | Types of the Python scripts.                                                                                                                                                                                                                                                                        |
| `pytest`                             | Behaviour of every script, with branch coverage of at least 88 percent. Nothing calls Tectonic or the network.                                                                                                                                                                                      |
| `skillsaw`                           | [Agent Skills specification](https://agentskills.io/specification) front matter, broken internal references, and content rules. Fails on warnings. Disabled rules and their reasons are in `.skillsaw.yaml`.                                                                                        |
| `scripts/check_repo.py`              | Repository-specific conventions: skill metadata and sections, file names, heading case, banned punctuation, links and anchors, the README tables and structure tree, the size of `AGENTS.md` and the skills it names, matching skillsaw versions, and facts not verified for a quarter (a warning). |
| `project-docs/scripts/check_docs.py` | Links, anchors, npm scripts, and format of the root docs.                                                                                                                                                                                                                                           |
| `zizmor`                             | Security of the GitHub Actions workflow, offline.                                                                                                                                                                                                                                                   |
| Prettier                             | Formatting of Markdown, JSON, YAML, and JavaScript.                                                                                                                                                                                                                                                 |

## Troubleshooting

| Problem                                                                                   | Likely cause                                                                                               | Diagnostic command                                 | Resolution                                                                                                             |
| ----------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------- | -------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| `python` is not recognised.                                                               | Python is not installed or not on `PATH`.                                                                  | `py --version`                                     | Install Python 3 or use the Python launcher on the machine.                                                            |
| `notebook_doctor.py` reports `nbformat` missing.                                          | The active environment lacks `nbformat`.                                                                   | `.\.venv\Scripts\python -m pip show nbformat`      | Install it into `.venv` as shown above and run the script with that interpreter.                                       |
| A notebook is reported as invalid.                                                        | Invalid JSON, schema, or duplicate cell IDs.                                                               | `notebook_doctor.py validate <nb>`                 | Read the output. If structural, run `repair --backup`.                                                                 |
| `check_paper.py` reports `Tectonic Not Found`.                                            | Tectonic is not on `PATH` or near the paper.                                                               | `tectonic --version`                               | Pass `--tectonic <path>`, or install it into the project per `latex-research-papers/references/latex-fixes.md`.        |
| Many files show as modified after formatting, or Git warns "LF will be replaced by CRLF". | Git for Windows checks out CRLF while formatters write LF.                                                 | `git diff --ignore-cr-at-eol --stat`               | Apply the line-ending entry in `skill-improvement/references/environment-fixes.md`.                                    |
| `check_repo.py` reports a README or `agents/openai.yaml` problem.                         | A skill or worker was added, renamed, or given a support file without updating the README or its metadata. | `.\.venv\Scripts\python scripts\check_repo.py`     | Update the Skills table, the folder count, the structure tree and table, and `agents/openai.yaml` together.            |
| `check_repo.py` reports a semicolon or em dash.                                           | A rule of `AGENTS.md` (Writing) was broken in prose, a comment, or a string.                               | `.\.venv\Scripts\python scripts\check_repo.py`     | Rewrite with a full stop, comma, colon, or parentheses. Markdown code blocks and inline code are exempt.               |
| `check_repo.py` reports heading case.                                                     | A minor word is capitalised, or a major word or tool name is lowercase.                                    | `.\.venv\Scripts\python scripts\check_repo.py`     | Lowercase the minor word, capitalise the major one, or put the tool name in backticks.                                 |
| `skillsaw` fails on a warning.                                                            | A skill breaks a spec or content rule.                                                                     | `.\.venv\Scripts\skillsaw explain <rule-id>`       | Fix the skill, or disable a rule in `.skillsaw.yaml` only with its reason.                                             |
| Claude Code workers ignore the `effort` set in their brief or definition.                 | `CLAUDE_CODE_EFFORT_LEVEL` is set, or the worker definitions are not installed.                            | `echo $env:CLAUDE_CODE_EFFORT_LEVEL` and `/agents` | Unset the variable, or link `subagent-delegation/assets/claude-code-agents` as shown in [Installation](#installation). |

## Known Limitations

- `check_paper.py` tests cover its parsing, PDF checks, and `main()` flow with stubbed Tectonic output, not a real Tectonic compile. Run it on a paper after changing it.
- `notebook_doctor.py` is not a secret scanner. Review notebooks manually before sharing them.
- CI checks the skills' structure, not their behaviour. The prompts in `evals/` are graded by hand or by an agent, because a run needs a paid model and its result varies. One prompt per skill was tried on 2026-12-13 with Haiku 5.5: four replies met every assertion, and the security reply missed one, which led to a clearer rule. The full set has not been run.
- The Codex install in [Installation](#installation) follows the Codex docs and is untested, because Codex is not installed on the machine that maintains this repository. OpenCode, Antigravity, and Codex sessions never spawn workers.

## Licence

[MIT](LICENSE). The resume template is adapted from [sb2nov/resume](https://github.com/sb2nov/resume) and [jakegut/resume](https://github.com/jakegut/resume), both under MIT.

## Documentation

| File                               | Answers                                                                                                           |
| ---------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| [AGENTS.md](AGENTS.md)             | Rules every agent follows: priority, skills, research, judgement, delegation, writing, testing, CI, verification. |
| [CHANGELOG.md](CHANGELOG.md)       | What changed, and what to do after pulling.                                                                       |
| [CONTRIBUTING.md](CONTRIBUTING.md) | How to propose a change.                                                                                          |
| [RESEARCH.md](RESEARCH.md)         | What was evaluated before each design decision in this repository.                                                |
