# Agent Skills

Agent Skills bundles a shared agent guide with reusable skills. Each skill's `SKILL.md` description tells the harness when to use it.

## Use

- Invoke a skill by name or let the harness select it.
- Read each applicable `SKILL.md`. It contains the full workflow, examples and troubleshooting guidance for that skill.
- Follow all rules and checks for your scope. Ask for a full repository pass when needed.
- Reuse passing checks when their relevant inputs still match. The [commit gate](git-commit-and-push/SKILL.md#verification-gate) applies this to staged changes.

## Installation

- Install the global [agent guide](AGENTS.md) and the skill folders together for each harness you use.
- Run the installation commands from the repository root.

### Claude Code

On Windows a directory junction needs no administrator rights. Skills, one junction per skill folder:

```powershell
foreach ($d in Get-ChildItem -Directory | Where-Object { Test-Path "$($_.FullName)\SKILL.md" }) {
  $link = "$HOME\.claude\skills\$($d.Name)"
  if (-not (Test-Path $link)) { New-Item -ItemType Junction -Path $link -Target $d.FullName }
}
```

Global rules: make `~/.claude/CLAUDE.md` a one-line import of `AGENTS.md`, so it never drifts from this repository. The import escapes spaces in the path with backslashes, and the file is written without a byte order mark:

```powershell
$import = "@" + ($PWD.Path -replace '\\', '/' -replace ' ', '\ ') + "/AGENTS.md"
[IO.File]::WriteAllText("$HOME\.claude\CLAUDE.md", $import + "`n")
```

On POSIX use `ln -s "$PWD/<skill>" ~/.claude/skills/<skill>` and an import line such as `@/path/to/Agent-Skills/AGENTS.md` in `~/.claude/CLAUDE.md`.

### OpenCode

OpenCode reads `~/.claude/skills` for compatibility, so the skill junctions above cover it. It reads global rules only from `~/.config/opencode/AGENTS.md` and does not expand `@` imports, so link `AGENTS.md` itself:

```powershell
New-Item -ItemType SymbolicLink -Path "$HOME\.config\opencode\AGENTS.md" -Target "$PWD\AGENTS.md"
```

A file symlink needs Windows Developer Mode or an elevated shell, unlike the junctions above. Inside this repository the project `AGENTS.md` loads too, so a session here sees the same rules twice.

### Google Antigravity

Skills and global rules live under `~/.gemini/config/`. Antigravity skips Windows directory junctions during folder scans. It also rejects JSON manifests that start with a UTF-8 byte order mark.

Register the repository skills via a BOM-free `skills.json` manifest and symlink `AGENTS.md`. Run these PowerShell commands from the repository root.

```powershell
New-Item -ItemType Directory -Force "$HOME\.gemini\config" | Out-Null
$repo = $PWD.Path -replace '\\', '/'
[IO.File]::WriteAllText("$HOME\.gemini\config\skills.json", "{`"entries`":[{`"path`":`"$repo`"}]}`n")

cmd.exe /c "mklink `"$HOME\.gemini\config\AGENTS.md`" `"$PWD\AGENTS.md`""
```

On POSIX use `ln -s "$PWD/AGENTS.md" ~/.gemini/config/AGENTS.md` and the same `skills.json` manifest with a `"$PWD"` path. Antigravity loads `~/.gemini/config/AGENTS.md` as an always-on global rule (`user_global`). It discards a file in `~/.gemini/config/rules/` that lacks YAML frontmatter with a `trigger` value, so do not put `AGENTS.md` there.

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

On POSIX use `ln -s "$PWD/<skill>" ~/.agents/skills/<skill>` and `ln -s "$PWD/AGENTS.md" ~/.codex/AGENTS.md`.

- For harnesses without link support, copy the guide to the global instructions path and copy each complete skill folder.
- Refresh those copies when the bundle changes.

- `agents/openai.yaml` supplies metadata for harnesses that read it.

### Agent Hook

Instructions alone do not guarantee behaviour, so [agent_hook.py](repo-local-workspace/scripts/agent_hook.py) enforces two skills. [Its rules](repo-local-workspace/SKILL.md#agent-hook) live with the workspace skill. Register it after linking the skills:

```powershell
.\.venv\Scripts\python scripts\install_hooks.py
```

- [The installer](scripts/install_hooks.py) merges the hook into Claude Code, Codex and Antigravity user settings. It backs up changed files in `.agent-local/backups/`.
- Rerun it after moving this repository or Python. Use `--remove` to unregister the hook.
- Restart open sessions. In Codex, open `/hooks` and trust the hook, because Codex skips untrusted hooks.
- OpenCode has no equivalent settings file for command hooks, so it follows the written rules only.

### Verify the Links

- List discovered skills in your harness. Confirm that the global rules resolve to this repository's `AGENTS.md`.
- Remove stale links only after confirming they point to a removed skill in this repository.
- Use a link-only removal operation.
- Keep unrelated links and agent directories.

## Helpers

- [Notebook doctor](kaggle-jupyter-notebooks/scripts/notebook_doctor.py) supports `inspect`, `validate`, `repair`, `clean`, `export-code`, `check-kaggle`, and `diff`. Use `--help` for options. The [notebook skill](kaggle-jupyter-notebooks/SKILL.md) describes when to use it.
- [Paper checker](latex-research-papers/scripts/check_paper.py) compiles with Tectonic and checks LaTeX logs, references, and PDF output. Use `--help` for options. The [paper skill](latex-research-papers/SKILL.md) covers build and review.
- [Progress logging](kaggle-jupyter-notebooks/assets/log_progress.py) and [output archiving](kaggle-jupyter-notebooks/assets/zip_outputs.py) are Kaggle cell templates. Embed both as described in the notebook skill.
- Install Python dependencies in `.venv` from `requirements.txt`. Run helpers with the venv interpreter.

## Checks

- Each complete `SKILL.md` and the shared `AGENTS.md` must fit 500 lines and 3,000 tokens, including metadata and examples.
- [The repository checker](scripts/check_repo.py) counts `o200k_base` tokens with tiktoken. The first run downloads the vocabulary to `.cache/tiktoken/`.
- Skillsaw independently caps its character-based estimate at 3,000. Both checks must pass.
- In this repository, limit Markdown prose sentences to 23 words. The repository checker reports longer sentences.
- [CI](.github/workflows/ci.yml) defines the required checks. Run these with the repo-local tools when a current result is needed.

```powershell
$env:npm_config_cache = "$PWD\.cache\npm"
$env:RUFF_CACHE_DIR = "$PWD\.cache\ruff"
.\.venv\Scripts\ruff check .
.\.venv\Scripts\ruff format --check .
.\.venv\Scripts\python -m pytest
.\.venv\Scripts\skillsaw
.\.venv\Scripts\python scripts\check_repo.py
npx --yes prettier@3.9.10 --check "**/*.{md,json,yaml,yml}"
```

## Maintain Skills

- Keep [Workflow Owners](AGENTS.md#workflow-owners) in sync with skill folders. Use backticks for the exact skill names in that section.
- Keep all skill documentation in the skill folder's root `SKILL.md`. The repository checker rejects additional Markdown files at any depth.
- Follow [skill-improvement](skill-improvement/SKILL.md) to write, revise, or evaluate a skill and [repo-local-workspace](repo-local-workspace/SKILL.md) for tools and artefacts.

## Documentation

- [AGENTS.md](AGENTS.md) contains the global rules for the installed skill bundle.
- [RESEARCH.md](RESEARCH.md) records this repository's tool and workflow decisions.
