---
name: repo-local-workspace
description: Keeps every temp file, script, log, cache, download and output inside the target repository. Use when starting any task, always before the first shell command or file write, even when the harness provides its own scratchpad, temp or cache directory.
---

# Repo Local Workspace

## When to Use

- Every task, before the first shell command or file write. Read-only questions need no setup.
- Use `.agent-local/` even when the harness tells you to use its own scratch or temp directory, unless the user says otherwise.
- Edits the user requested elsewhere and `skill-improvement` lessons are not workspace files. Make them at their real location.
- Helper scripts that recur are the exception, and go to `scripts/` (see Scripts and Outputs).
- Ask before using a tool that cannot run repo-locally or needs a new global SDK or system package.
- Name the global path or state it would touch.

## Layout

- Use this layout.

```text
repo/
  .venv/              Python virtual environment
  scripts/            tracked helper scripts used across tasks (committed)
  .agent-local/
    README.md         one-line-per-script index for the one-off scripts below
    lessons.md        lessons specific to this repository (see skill-improvement)
    scripts/          one-off helper scripts for the current task
    logs/             <date>_<purpose>.log
    tmp/              disposable intermediate files
    output/<task>/    generated results
    downloads/        downloaded files (untrusted)
    vendor/           cloned reference repositories (untrusted)
    backups/          copies made before risky edits
  .cache/             tool caches (pip, uv, npm, pnpm, playwright, maven, ...)
```

## Process

1. Find the target repository root.
   - Identify which dependencies, caches, temp files, logs, and outputs the task will create.
   - Check ignore rules for those paths before tool execution and add missing exclusions for generated files when needed.
2. Reuse a healthy repo-local environment (`.venv`, `venv`, or project-managed).
   - Create one only if none exists, with the repository's declared toolchain (`pyproject.toml`, `requirements.txt`, `uv.lock`, `Pipfile`, `poetry.lock`, `package.json` and its lockfile).
3. Before writing a helper script, check `.agent-local/README.md` and `scripts/`.
   - Extend an existing script rather than adding a near-duplicate.
   - Put one-off scripts and transforms in `.agent-local/scripts/` and shared helpers in `scripts/`.
   - Save intermediate outputs in `.agent-local/output/<task>/` and run logs in `.agent-local/logs/`.
   - Keep task state in inspectable files. Avoid inline `-c`, `-e`, or REPL code.
4. Run each tool with the repo-local cache, install, and temp paths it uses. See [Local Paths](#local-paths) for tool-specific settings.
   - Set `TMPDIR`, `TMP`, and `TEMP` to the absolute path of `.agent-local/tmp` for tools that spawn temp files.
5. Treat downloads and clones as untrusted.
   - Use a separate folder for each.
   - Read install scripts before running them.
   - Use `-I` for Python that reads untrusted downloads or clones.
6. Update the index only for helpers added, moved, or removed. Promote a helper only when it is a maintained repository tool.

## Agent Hook

- [agent_hook.py](scripts/agent_hook.py) enforces this skill in harnesses where the bundle README's hook installation was run.
- At session start it creates `.agent-local/tmp`, states these rules and presets temp and cache variables for Claude Code's Bash tool.
- Before a tool runs, it denies recognised writes to the OS temp directory and installs without a repo-local cache. It asks about global installs, or denies them in Codex.
- After failures it requires a `skill-improvement` review before the turn ends. It logs only tool names and exit codes in `.agent-local/logs/agent-hooks/`.
- When it denies a command, use the path or variable in its message. Do not rephrase the command to avoid the check.
- It recognises common command forms only. Scripts can still write elsewhere, so follow the rules above yourself.

## Workspace Tools

- Find the root with `git rev-parse --show-toplevel`. [Git command reference](https://git-scm.com/docs/git).
- Verify ignore rules with `git check-ignore -v`. [Git check-ignore](https://git-scm.com/docs/git-check-ignore).
- Find already tracked paths with `git ls-files`.
- Use the project's lockfile and native installer.
- Use `uv sync --locked` in an existing uv project and `npm ci` for a clean install from the project's npm lockfile.
- Select the repo-local cache paths below before invoking either. [uv locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/), [npm ci](https://docs.npmjs.com/cli/v8/commands/npm-ci/).
- Use `Get-FileHash -Algorithm SHA256` on PowerShell to fingerprint relevant inputs and check downloads against upstream-published digests where available.
- Use `git status --short --ignored` to confirm which local artefacts are ignored.
- Review installers and index entries per the process above. [Get-FileHash](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.utility/get-filehash), [Git command reference](https://git-scm.com/docs/git).

## Local Paths

- Python: `python -m venv .venv`, then `.venv/bin/python -m pip install <pkg> --cache-dir .cache/pip` (Windows: `.venv/Scripts/python`).
- `PIP_CACHE_DIR=.cache/pip`, `UV_CACHE_DIR=.cache/uv`, `POETRY_VIRTUALENVS_IN_PROJECT=true` with `POETRY_CACHE_DIR=.cache/poetry`, `HF_HOME=.cache/huggingface`.
- uv Python: `UV_PYTHON_INSTALL_DIR=.cache/python uv python install --no-bin <ver>`.
- Without `--no-bin`, uv writes `python<ver>.exe` into `%USERPROFILE%\.local\bin`, outside the repository.
- Node: `node_modules/.bin`, package scripts, or `npx` for one-off tools, a dev dependency for repeated ones.
- `npm_config_cache=.cache/npm` (PowerShell: `$env:npm_config_cache = ".cache\npm"`), `pnpm install --store-dir .cache/pnpm` or `store-dir` in the project `.npmrc`, Yarn's repo-local cache where supported.
- Playwright: `PLAYWRIGHT_BROWSERS_PATH=.cache/playwright`, disposable profiles under `.agent-local/tmp/`, never a personal profile.
- Maven `-Dmaven.repo.local=.cache/maven`, Gradle `GRADLE_USER_HOME=.cache/gradle`, Go `GOCACHE=.cache/go-build` and `GOMODCACHE=.cache/go-mod`, Rust `CARGO_HOME=.cache/cargo` when compatible, .NET `NUGET_PACKAGES=.cache/nuget`, Ruby `bundle config set --local path vendor/bundle`.
- Downloads in `.agent-local/downloads/`, reference clones in `.agent-local/vendor/`. Record source URLs when they affect reproducibility.

- Use project-scoped installs and config. Keep outputs out of the user profile, OS temp, desktop, and downloads folder.
- Avoid system package managers and global installers such as `gem install`, `pipx install`, and `uv tool install`.
- Also avoid `pip install --user`, `npm install -g`, `yarn global`, and `pnpm add -g`.
- Use a venv for `pip install`. Keep `npm config set`, `git config`, and `pip config set` project-scoped.

## Verification Records

- Use an existing test report or CI result when it already identifies the checked inputs. Link it instead of copying it.
- In `.agent-local/logs/verification.md`, record reusable results from substantial or handoff checks.
- Keep the command and options, outcome, working directory, relevant source state, toolchain and environment, and link to output.
- Identify source state with a commit/tree ID if it represents the checked inputs.
- For dirty work, record the relevant paths and content fingerprints, including untracked inputs.
- Note dependency or config versions when they affect the result.
- Reuse a passing result when its inputs and coverage still match.
- Run only uncovered or invalidated checks.
- If equivalence is uncertain, rerun that check.
- Record config keys or versions without secret values. Update the entry for a superseded result.

## Scripts and Outputs

- Name scripts per `naming-conventions`: snake_case, verb first, with a header comment giving purpose, inputs, outputs, and run command.
- Take paths and options as arguments.
- Update the index when a script is added, renamed, or removed.
- Index one-off scripts in `.agent-local/README.md` and tracked scripts in the README. Follow the `project-docs` format.
- Keep one-off and task-specific helpers ignored. Track tools with a clear ongoing repository use.
- Tracked scripts are general tools: no secrets, personal data, or machine-specific paths, and they pass the repository's linter and tests where those exist.
- Help text and messages a script prints are user-facing: capitalise each sentence, end it with a full stop, and avoid exclamation marks.
- Results go in `.agent-local/output/<task>/` unless the user names another path.
- Durable project code goes in the project.
- Store embedded screenshots in the project's existing capture folder or default to `docs/screenshots/`. Follow `frontend-design`.
- Never store secrets in scripts, logs, or outputs.

## Verification

- [ ] Confirm task paths under `.venv/`, `.cache/`, or `.agent-local/` are ignored and absent from the index.
  - Check where the tool actually wrote new files.
- [ ] Only disposable `tmp/` files, superseded outputs, and large easily refetched downloads deleted. Reusable scripts, logs, and outputs kept.
- [ ] Index updated, and created or updated scripts, logs, and outputs reported.
- [ ] Helpers used repeatedly are in tracked `scripts/` and indexed in the README. One-off helpers stay in `.agent-local/scripts/`.
- [ ] No global installs or writes outside the repository, or each unavoidable one reported with whether it was authorised.
