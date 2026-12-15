---
name: git-commit-and-push
description: Creates scoped Git commits, verifies messages and staged changes, checks ignore hygiene, and pushes. Reuses passing checks for unchanged inputs. Use for any commit, stage, amend, push, .gitignore update, or commit message task.
---

# Git Commit and Push

## When to Use

- Any commit, amend, push, ignore-rule update, or commit message draft or verification.
- Ask for approval before history rewrites, force pushes, untracking shared files, or committing when a required CI job is unavailable.

## Message Format

```text
Imperative subject summarising the whole commit

- Concrete change, and why when the reason is not obvious from the change.
```

- Subject: one imperative line of at most about 72 characters covering the whole commit, never starting with `-`, `*`, a number, or other punctuation, no trailing full stop.
- Exactly one blank line after the subject. Every body line starts with `- `. No prose paragraphs or other blank lines.
- No AI attribution anywhere: no `Co-authored-by:` trailer naming an AI model, provider, or tool, no "Generated with" line, and no mention of any AI model, provider, agent, or coding assistant in the subject, body, PR title, or PR description.
- Commits are authored by the user alone.
- Other trailers (`Signed-off-by:`, `Refs:`, a human `Co-authored-by:`) only when the user or repository requires them, as a final `Key: value` block after one blank line, without `- `.
- Every line comes from the inspected diff, with precise nouns, never "misc updates". Mention validation only if it ran. Never invent tests, migrations, deployments, or fixes.
- No em dashes or semicolons. No empty commits unless asked.

## Process

1. **Message-only requests.** Read the relevant diff or log and apply [Message Format](#message-format). Stop after the requested draft or review.
2. **Inspect and stage.** Read `git status --short` and the relevant diff. Keep one logical change per commit and stage only authorised paths. Apply [Ignore Hygiene](#ignore-hygiene) if needed.
3. **Apply [Verification Gate](#verification-gate)** to the staged content. Cover `git diff --cached --check` and a staged secret scan (`gitleaks git --staged` or a focused review). Unstage any secret.
4. If verification requires a fix, update the staged content and rerun only affected checks.
5. **Commit.** Write the message in [Message Format](#message-format) using `git commit -F <file>` or stdin (`git commit -F -`), never a single-line `-m` summary. Verify the committed subject and body with `git log -1 --format=%B`.
6. **Push.** Push unless the user requests a local commit. Check branch and upstream first. Use `git push -u <remote> <branch>` only when the destination is clear. Report divergence or ambiguity. Verify final status.

## Workflow Tools

- Use `git diff --cached` for the staged patch, `git add -p` for mixed files, and `git check-ignore -v` to identify the applicable ignore rule. Use `git status -sb` and `git branch -vv` to confirm the branch and upstream. [Git command reference](https://git-scm.com/docs/git), [git check-ignore](https://git-scm.com/docs/git-check-ignore).
- Use `gitleaks git --staged` with the project's rules when available. Review hits against the staged diff without reproducing secret values in reports. [Gitleaks](https://github.com/gitleaks/gitleaks).
- Use configured commitlint for message rules it expresses. Compare the draft against the staged diff for factual scope and apply this skill's format. [commitlint rules](https://commitlint.js.org/reference/rules.html).
- For GitHub Actions evidence, use `gh run view <run-id>` to inspect jobs and match the tested commit before reusing the result. When isolation is needed, use a disposable Git worktree and verify its tree matches the proposed staged snapshot. [GitHub CLI run view](https://cli.github.com/manual/gh_run_view), [git worktree](https://git-scm.com/docs/git-worktree).

## Verification Gate

- Map required repository, CI, and user checks to the proposed commit. Count checks already covered by a passing aggregate command.
- Reuse earlier passing evidence, including from a previous prompt, when command, relevant contents, toolchain, configuration, and required environment still match. Use the record described by `repo-local-workspace`.
- If the previous task already ran the required suite on the proposed commit's inputs, proceed using those results. Keep required hooks enabled.
- Verify that the tested inputs match the staged result. Staging unchanged bytes alone does not invalidate a working-tree check. Relevant unstaged or untracked inputs, a different base for diff-dependent checks, or changed runtime dependencies can invalidate it.
- If relevant working-tree changes prevent an equivalent check, verify the proposed snapshot in isolation without disturbing the user's work.
- Run only missing, failed, or invalidated checks. After a fix, rerun the failing check and checks that the fix can affect. Recheck the staged content if anything changes during verification.
- Report an unavailable required check and pause for approval per [When to Use](#when-to-use) if the repository permits an exception. If no checks exist, report that.

## Ignore Hygiene

- Keep dependencies, caches, build outputs, local config, secrets, and incidental large files out of the stage. Preserve deliberately tracked files and safe examples.
- Add an ignore rule only when one is missing. Verify with `git check-ignore -v <path>` and include the related ignore change in the commit.
- Pause before untracking shared files per [When to Use](#when-to-use). Report any committed secret and the need for rotation.

## Examples

- Bad (vague subject, prose body):

```text
Updates

Fixed some stuff in the parser and the tests.
```

- **Good**:

```text
Reject expired tokens in session middleware

- Return 401 when the JWT `exp` claim is in the past, so stale sessions cannot reach handlers.
- Add regression tests for expired and missing `exp` claims.
- Document the 401 response in the README API table.
```

- Bad scope: one commit titled `Refactor parser and add CSV export` mixing a rename across 30 files with a new feature.
- Good: `Rename parser modules by responsibility` first, then `Add CSV export to the report page`.

## Verification

- [ ] Staged scope matches one logical change with ignore hygiene applied.
- [ ] Staged diff passed `git diff --cached --check`, staged secret scan, and applicable Verification Gate checks (fresh and reused evidence reported).
- [ ] Committed message matches [Message Format](#message-format) via `git log -1 --format=%B` with no AI attribution, and final branch status verified after any push.
