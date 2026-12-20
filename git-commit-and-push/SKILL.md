---
name: git-commit-and-push
description: Prepares scoped Git changes and verifies commits and pushes. Use when asked to stage, commit, amend, push, draft or check a commit message, or change .gitignore.
---

# Git Commit and Push

## When to Use

- Any commit, amend, push, ignore-rule update, or commit message draft or verification.
- Confirm authorisation for history rewrites, force pushes, untracking shared files or committing with a required CI job unavailable.

## Message Format

```text
Imperative subject summarising the whole commit

- Concrete change, and why when the reason is not obvious from the change.
```

- Write one imperative subject, up to about 72 characters, covering the whole commit.
- Start with a word. Avoid `-`, `*`, numbers, and other punctuation at the start.
- Omit the trailing full stop.
- Leave one blank line after the subject. Start each body line with `- `. Separate required trailers as described below.
- Omit AI attribution from commit subjects, bodies, trailers, PR titles, and PR descriptions.
- This includes `Co-authored-by:`, "Generated with", and mentions of AI models, providers, agents, or coding assistants.
- Commits are authored by the user alone.
- Include other trailers only when the user or repository requires them.
- Place `Signed-off-by:`, `Refs:`, or human `Co-authored-by:` in a final `Key: value` block after one blank line. Omit `- `.
- Every line comes from the inspected diff, with precise nouns, never "misc updates".
- Mention validation only if it ran.
- Never invent tests, migrations, deployments, or fixes.
- No em dashes or semicolons. No empty commits unless asked.

## Process

1. **Message-only requests.** Read the relevant diff or log and apply [Message Format](#message-format). Stop after the requested draft or review.
2. **Ignore rules or staging.** Read `git status --short` and the relevant diff. Apply [Ignore Hygiene](#ignore-hygiene) when needed.
   - Stage only authorised paths and inspect `git diff --cached`.
   - For an ignore-only or stage-only request, stop after verifying that change.
3. **New commits or amends.** Apply the [Verification Gate](#verification-gate) to the proposed commit.
   - Check whitespace with `git diff --cached --check` and scan the staged diff for secrets (`gitleaks git --staged` or a focused review).
   - For an amend, include changes already in the commit being replaced.
   - Unstage any secret and rerun checks affected by corrections.
4. **Commit.** Keep one logical change per commit.
   - Write the message in [Message Format](#message-format) using `git commit -F <file>` or stdin (`git commit -F -`).
   - Verify the committed subject and body with `git log -1 --format=%B`.
5. **Push.** For a push-only request, start here and inspect the outgoing commits.
   - Push only when authorised. A commit request alone ends after commit verification.
   - Check branch and upstream first.
   - Use `git push -u <remote> <branch>` only when the destination is clear. Report divergence or ambiguity.
   - Verify branch status and the destination after pushing.

## Workflow Tools

- Inspect the staged patch with `git diff --cached`.
- Stage selected changes in mixed files with `git add -p`.
- Find the applicable ignore rule with `git check-ignore -v`.
- Use `git status -sb` and `git branch -vv` to confirm the branch and upstream. [Git command reference](https://git-scm.com/docs/git), [git check-ignore](https://git-scm.com/docs/git-check-ignore).
- Use `gitleaks git --staged` with the project's rules when available. Review hits against the staged diff without reproducing secret values in reports. [Gitleaks](https://github.com/gitleaks/gitleaks).
- Use configured commitlint for message rules it expresses.
- Compare the draft against the staged diff for factual scope and apply this skill's format. [commitlint rules](https://commitlint.js.org/reference/rules.html).
- For GitHub Actions evidence, use `gh run view <run-id>` to inspect jobs and match the tested commit before reusing the result.
- When isolation is needed, use a disposable Git worktree and verify its tree matches the proposed staged snapshot. [GitHub CLI run view](https://cli.github.com/manual/gh_run_view), [git worktree](https://git-scm.com/docs/git-worktree).

## Verification Gate

- Map required repository, CI, and user checks to the proposed commit. Count checks already covered by a passing aggregate command.
- Reuse earlier passing evidence, including from a previous prompt, when command, relevant contents, toolchain, configuration, and required environment still match.
- Use the record described by `repo-local-workspace`.
- If the previous task already ran the required suite on the proposed commit's inputs, proceed using those results. Keep required hooks enabled.
- Verify that the tested inputs match the staged result.
- Staging unchanged bytes alone does not invalidate a working-tree check.
- Relevant unstaged or untracked inputs, a different base for diff-dependent checks, or changed runtime dependencies can invalidate it.
- If relevant working-tree changes prevent an equivalent check, verify the proposed snapshot in isolation without disturbing the user's work.
- Run only missing, failed, or invalidated checks.
- After a fix, rerun the failing check and checks that the fix can affect.
- Recheck the staged content if anything changes during verification.
- Report an unavailable required check and pause for approval per [When to Use](#when-to-use) if the repository permits an exception. If no checks exist, report that.

## Ignore Hygiene

- Keep dependencies, caches, build outputs, local config, secrets, and incidental large files out of the stage. Preserve deliberately tracked files and safe examples.
- Add an ignore rule only when one is missing.
- Verify with `git check-ignore -v <path>` and include the related ignore change in the commit.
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

- [ ] For staging or ignore edits, the staged paths or ignore matches reflect the requested scope.
- [ ] For a commit or amend, record the proposed snapshot, whitespace and secret checks, and fresh or reused gate evidence.
  - Verify the committed message against [Message Format](#message-format).
- [ ] For a push, confirm the remote, branch, and outgoing commit IDs, then verify the branch status after the push.
