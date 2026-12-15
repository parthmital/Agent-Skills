# Fixes

- Search these unowned fixes by symptom. Move a fix into its owning skill when one exists.

## Skills

- **Installed skill differs from the source repository**: installed folders were copies, so edits made in one place drifted.
  - Install each skill as a link to its repository folder, or via a discovery manifest in Antigravity (README Installation).
  - Check: `diff -rq <installed>/<skill> <repo>/<skill>` prints nothing.
- **Antigravity on Windows skips global skills in `~/.gemini/config/skills/` or `skills.json`.**
  - Folder scans skip Windows directory junctions.
  - `skills.json` and `plugin.json` fail to parse with a UTF-8 BOM, such as from PowerShell 5.1 `Set-Content -Encoding UTF8`.
  - Register the repository folder in `~/.gemini/config/skills.json` using `[IO.File]::WriteAllText` (UTF-8 without BOM) instead of directory junctions.
  - Check: `agy -p "List skill names in <skills>"` lists every skill.

## Node.js and `npm`

- **`next dev` exits with "Your version of Next.js is affected by a known security vulnerability".**
  - Compare `node_modules` with `package-lock.json`. A merged dependency bump can leave the vulnerable `next` version installed.
  - Run `npm ci`. Check: `npm ls next` shows no `invalid`, and `next dev` stays up.
- **npm 12 warns "install scripts blocked because they are not covered by allowScripts".**
  - npm 12 skips dependency lifecycle scripts by default. Examples include prisma, @prisma/engines, esbuild, and unrs-resolver.
  - Prisma 7, tsx, vitest, and Next build work without them, so leave them blocked unless a tool fails.
  - Check: `npx prisma generate`, `npm test`, and `npm run build` pass.
- **`npm ci` reports an ERESOLVE peer conflict for React `^19.3.1` from react-dom `19.3.1`.**
  - The bumped package requires a newer sibling dependency.
  - Bump the sibling in the same change (react and react-dom). Check: `npm ci` passes on the combined change.
- **`npm ci` fails with ERESOLVE "peer typescript@">=4.8.4 <6.1.0"" from typescript-eslint**: typescript-eslint caps the TypeScript major, so a bump past the cap conflicts.
  - Hold that bump until the linter supports it.
  - Check: `npm view typescript-eslint@latest peerDependencies` lists the new range.

## Python Dependencies

- **`pip install --require-hashes` requires `setuptools` or `pip` to have a `==` pin from pip-tools.**
  - pip-tools needs setuptools. `pip-compile` omits setuptools and pip without `--allow-unsafe`.
  - A Python 3.11 venv ships setuptools, which hides the gap, while a fresh Python 3.12 venv does not.
  - Recompile with `pip-compile --allow-unsafe --generate-hashes`.
  - Check: `pip uninstall -y setuptools` in a fresh venv, then the hash-checked install succeeds.

## Git

- **Formatting modifies many files or Git warns "LF will be replaced by CRLF the next time Git touches it".**
  - Git for Windows defaults to `core.autocrlf=true`, which checks out CRLF.
  - Formatters write LF. If the repo committed CRLF, the rewrite changes every line.
  - Machine: `git config --global core.autocrlf input` and the editor set to LF (VS Code `"files.eol": "\n"`).
  - Repo: `.gitattributes` with `* text=auto eol=lf`, then one commit of `git add --renormalize .`.
  - Check: `git diff --ignore-cr-at-eol --stat` lists only real changes.

## Shell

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

## Documents

- **A PDF reports hundreds of thousands of embedded images and extracted images are tiny fragments**: the PDF stores each screenshot as many tiles.
  - Render whole pages to PNG (PyMuPDF `page.get_pixmap(matrix=fitz.Matrix(z, z))`) instead of extracting images.
  - Check: the rendered page shows complete figures.
