---
name: skill-improvement
description: Records lessons from mistakes so they never repeat, and maintains agent skills and AGENTS.md. Always use, in any project and without being asked, after a command or approach fails and you find the fix, the user corrects you, you redo work, or you discover a faster or better workflow. Also use when creating, revising or reviewing agent instructions.
---

# Skill Improvement

## Learn from Mistakes

1. Trigger this at the moment of correction, not only at the end of the task. Triggers are:
   - a failed command or approach you then fixed, a wrong assumption, redone work or a skipped rule,
   - a correction from the user,
   - a workflow that proved faster or more reliable than the documented one.
2. Name the root cause and the action that would have avoided it. Skip expected failures, one-off typos and outages, which teach nothing reusable.
3. Search the installed skills and `.agent-local/lessons.md` for the symptom.
   - If a rule already covers it, the rule failed. Make it clearer, move it earlier or enforce it with a check. Do not add a duplicate.
4. Record the lesson in one place, as symptom, fix and check:
   - A lesson for any project goes in the owning skill, or in [Environment Fixes](#environment-fixes) when no skill owns it.
   - A lesson about one repository goes in its `.agent-local/lessons.md`.
   - If the sandbox blocks the skill folder, use `.agent-local/lessons.md` and mark the entry `Move to <skill>`.
5. Apply the lesson to the rest of the current task.
6. Report each recorded lesson in one line. Leave skill edits uncommitted unless the user asks for a commit.

- Recording lessons is authorised in every project. Limit the edit to the lesson itself, and exclude secrets, personal data and project details.
- A one-entry lesson needs only `skillsaw` and `scripts/check_repo.py` where present, run before any commit. Use the full [Process](#process) for new skills or workflow changes.
- Near a size limit, merge or remove stale entries first. One line can fail CI.

## Skill Anatomy

- Use `name` and `description` in front matter.
- Match the name to the lowercase, hyphenated folder name.
- Describe the outcome in third person and name the requests or symptoms that should trigger the skill.
- Keep the description within 1,024 characters and put workflow steps in the body.
- Write an actionable workflow with observable completion criteria.
- Give the agent discretion when several approaches work.
- Specify commands, decision points, and required evidence where they protect an invariant or prevent a known failure.
- Add a warning beside a step when observed omissions have caused a meaningful failure.
- Name the symptom and the check or correction that resolves it.
- Follow the shared guide's single-file rule and size limits. Check both exact token counts and Skillsaw estimates.
- Link to the relevant section from each step that needs more detail.
- Reuse an existing helper or bundle a tested script when repeated logic benefits from deterministic execution.
- Put harness-specific settings in the harness metadata.

## Process

1. Start from a real task, existing procedure, or observed failure.
   - Reuse prior evidence and define the expected decision or output before editing.
   - For routing changes, identify realistic prompts that should trigger the skill and similar prompts that belong to another workflow.
2. Choose one home for each instruction.
   - Keep project facts in project docs, shared rules in the bundle guide and skill-specific rules in the owning `SKILL.md`.
3. Write the smallest workflow or correction that meets the expected outcome.
   - Replace conflicting rules, examples, prompts, and docs.
   - Give troubleshooting entries a searchable symptom, fix, and check.
4. Check the changed behaviour against the cases from step 1.
   - For routing tests, observe whether the harness loads the skill without naming it in the prompt.
   - For workflow tests, check the resulting actions or artefacts on a representative task.
   - When measuring improvement, compare against the previous version or no skill under the same conditions.
   - Record which checks ran and which remain unverified.
5. Run the structural checks and confirm installed links or copies match where affected.

## Skill Maintenance Tools

- **Find and edit the owner.** Use `rg` for trigger terms, rules, examples, and inbound references.
- Use `git diff --ignore-cr-at-eol` to review moved instructions, changed examples, and metadata.
- **Validate structure and references.** Use Skillsaw for Agent Skills checks. Use `scripts/check_repo.py` where present for local rules and inspect affected [agent metadata](agents/openai.yaml) prompts. [Agent Skills specification](https://agentskills.io/specification), [Skillsaw rules](https://skillsaw.org/rules/).
- **Verify installation.** Use PowerShell `Get-Item` to inspect link targets on Windows.
- Use `git diff --no-index` or matching file checksums for copies, and the harness's discovery listing when discovery is affected.

## Environment Fixes

- Search these unowned fixes by symptom. Move a fix into its owning skill when one exists.

### Skills

- **Installed skill differs from the source repository**: installed folders were copies, so edits made in one place drifted.
  - Install each skill as a link to its repository folder, or via a discovery manifest in Antigravity (README Installation).
  - Check: `diff -rq <installed>/<skill> <repo>/<skill>` prints nothing.
- **Antigravity on Windows skips global skills in `~/.gemini/config/skills/` or `skills.json`.**
  - Folder scans skip Windows directory junctions.
  - `skills.json` and `plugin.json` fail to parse with a UTF-8 BOM, such as from PowerShell 5.1 `Set-Content -Encoding UTF8`.
  - Register the repository folder in `~/.gemini/config/skills.json` using `[IO.File]::WriteAllText` (UTF-8 without BOM) instead of directory junctions.
  - Check: `agy -p "List skill names in <skills>"` lists every skill.

### Node.js and `npm`

- **`next dev` exits with "Your version of Next.js is affected by a known security vulnerability".**
  - Compare `node_modules` with `package-lock.json`. A merged dependency bump can leave the vulnerable `next` version installed.
  - Run `npm ci`. Check: `npm ls next` shows no `invalid`, and `next dev` stays up.
- **npm 12 warns "install scripts blocked because they are not covered by allowScripts".**
  - npm 12 skips dependency lifecycle scripts by default, such as those of prisma and esbuild.
  - Prisma 7, tsx, vitest, and Next build work without them, so leave them blocked unless a tool fails.
  - Check: `npx prisma generate`, `npm test`, and `npm run build` pass.
- **`npm ci` fails with an ERESOLVE peer conflict after a bump**: a sibling package needs the same bump or caps the range.
  - Bump siblings together, such as react and react-dom.
  - Hold a TypeScript bump past the typescript-eslint cap (`>=4.8.4 <6.1.0`) until the linter supports it.
  - Check: `npm view typescript-eslint@latest peerDependencies` lists the new range, and `npm ci` passes.

### Python Dependencies

- **`pip install --require-hashes` requires `setuptools` or `pip` to have a `==` pin from pip-tools.**
  - pip-tools needs setuptools. `pip-compile` omits setuptools and pip without `--allow-unsafe`.
  - A Python 3.11 venv ships setuptools, which hides the gap. A 3.12 venv does not.
  - Recompile with `pip-compile --allow-unsafe --generate-hashes`.
  - Check: `pip uninstall -y setuptools` in a fresh venv, then the hash-checked install succeeds.

### Git

- **Formatting modifies many files or Git warns "LF will be replaced by CRLF the next time Git touches it".**
  - Git for Windows defaults to `core.autocrlf=true`, which checks out CRLF.
  - Formatters write LF. If the repo committed CRLF, the rewrite changes every line.
  - Prefer repository `.gitattributes` with `* text=auto eol=lf` and workspace editor settings for LF.
  - Renormalise only authorised paths and inspect the staged diff.
  - Check: `git diff --ignore-cr-at-eol --stat` lists only real changes.

### Shell

- **PowerShell reports exit code 255 or -1 although the output looks correct**: `<native exe> | Select-Object -First N` stops the program early.
  - Capture first, then slice: `$out = <native exe>`, then `$out | Select-Object -First N`.
  - Check: `$LASTEXITCODE` is 0.
- **PowerShell 5.1 `$PSScriptRoot` is empty in a `param()` default**: assign the default in the script body.
- **PowerShell 5.1 lacks `Convert.ToHexString`**: use `BitConverter.ToString`, minus hyphens.
- **A failed background build reports exit code 0**: `cmd > log; tail log` returns the status of `tail`. Save `r=$?` and end with `exit $r`.
- **An edit marks every line changed**: the file mixed CRLF and LF. Check `git ls-files --eol` first and restore unchanged lines.
- **`No such file or directory` for a relative path that exists**: an earlier `cd` persisted into this call.
  - Do not `cd` into a subfolder. Pass paths from the repository root.
  - `git apply --numstat` also prints nothing for paths outside the current subfolder. Record a check as passed only after reading its output.
  - Check: `pwd` prints the repository root.
- **A file's other uncommitted changes vanish while comparing one file with HEAD**: `git stash` stashes the whole working tree, not one path.
  - Use `git show HEAD:<path> > <tmp>` and compare the copy.
  - Check: `git stash list` is empty and `git status` shows every earlier change.
- **A Python edit turns an LF file into CRLF on Windows**: `Path.write_text`, text-mode `open` and `nbformat.write` translate `\n` to `\r\n`.
  - Pass `newline="\n"` when writing (for notebooks, `open(path, "w", encoding="utf-8", newline="\n").write(nbformat.writes(nb) + "\n")`).
  - Check: `file <path>` reports no CRLF terminators.
- **`python -I` on Windows raises `UnicodeEncodeError: 'charmap' codec can't encode character`.**
  - `-I` implies `-E` and ignores `PYTHON*` variables, including `PYTHONIOENCODING=utf-8`. Stdout stays cp1252.
  - Add `-X utf8`, or call `sys.stdout.reconfigure(encoding="utf-8")` in the script.
  - Check: the script prints non-ASCII text.
- **Bash heredocs lose backslashes or report `unexpected EOF while looking for matching`.**
  - Some Bash-based Windows agent tools turn `\\` into `\` even inside `<<'EOF'`.
  - Python symptoms include `re.error: bad escape \c`, `unicodeescape ... truncated \uXXXX`, and patterns that match nothing.
  - LaTeX `\fi` can become a form feed (`\x0c`). JSON can fail with `Invalid \escape`.
  - Follow `AGENTS.md` (Implementation). Write payloads with the harness's file tool and edit them with its editing tool.
  - Check: a heredoc of `a\\b` prints `a\b`.
  - Some editing tools decode `\uXXXX` before matching and report "old_string and new_string are exactly the same".
  - Replace the character from a script file.
  - Check: `grep -n 'u2013' <file>` shows the escape.
- **MSYS2 `pacman -S` prints `target not found` and later tools are missing**: one unknown package cancels the whole transaction.
  - Remove the name and rerun. Check: `pacman -Q <package>` lists each one.

### Documents

- **A PDF reports hundreds of thousands of embedded images and extracted images are tiny fragments**: the PDF stores each screenshot as many tiles.
  - Render whole pages to PNG (PyMuPDF `page.get_pixmap(matrix=fitz.Matrix(z, z))`) instead of extracting images.
  - Check: the rendered page shows complete figures.

## Verification

- [ ] Every correction in this task has a recorded lesson or a reason it teaches nothing reusable.
- [ ] Representative cases cover the changed decisions. Verification records identify the available evidence and any untested behaviour.
- [ ] Changed skills follow Skill Anatomy and pass applicable structural checks.
- [ ] Affected references, docs, and [agent metadata](agents/openai.yaml) agree with the workflow. Affected installed links or copies resolve to the checked content.
