---
name: project-docs
description: Writes and verifies repository documentation. Use to create, update, or audit a README, AGENTS.md, architecture, database, design, security, research, contributing or release docs, or a notebook walkthrough.
---

# Project Docs

## When to Use

- Creating, updating, or auditing `README.md` or any file in the map below, or the whole set. For an audit, report the findings, then fix them.
- Other skills that write a file in the map follow its template here. Their own steps decide the content.

## Documentation Map

- `README.md` (`project-docs`). Setup and use.
- `AGENTS.md` (`project-docs`). Rules for agent tasks.
- `ARCHITECTURE.md` (more than a handful of modules, `production-architecture`). How is the code organised, and why?
- `DATABASE.md` (a database, schema, or persistent store, `project-docs`). What data is stored, and what rules hold?
- `DESIGN.md` (a user-facing ui, `frontend-design`). How does the UI look and behave?
- `SECURITY.md` (a security review ran, or a public repo, `security-hardening`). How is it protected, and what is at risk?
- `RESEARCH.md` (any researched decision, `internet-research`). What was evaluated before choosing?
- `CONTRIBUTING.md` (the repo accepts outside contributions, `project-docs`). How do outsiders contribute?
- `CHANGELOG.md` (the project publishes versioned releases, `project-docs`). What changed in each release?

- Create files only when they have project-specific content.

## Format Rules

- After the H1, use `Purpose: <question>. Read when: <tasks>.` and `Last verified: YYYY-MM-DD.` Start the README with a one-paragraph overview instead.
- Section names from [references/doc-templates.md](references/doc-templates.md), so agents can jump to an anchor. Omit sections with nothing to say.
- Write what the code cannot tell quickly: rules, invariants, reasons, boundaries, gotchas, and exact commands. Never list what `ls`, a manifest, or a quick read of the code shows.
- Use short bullets or tables with one fact per item. Repo-relative paths and commands in backticks, exactly as run.
- One home per fact. Elsewhere, link to it (`ARCHITECTURE.md#module-map`). `README.md` ends with the index of the other docs.
- Decisions inline as `<decision>: <reason>`. A researched decision links its `RESEARCH.md` section.
- Keep each file under about 200 lines (README excepted when its depth needs more). Split a detailed topic into `docs/<topic>.md` and link it with a `Read when` line.
- Simple, formal Indian English.
- ASCII only, including Mermaid: no em or en dashes, semicolons, smart quotes, emojis, or icons.
- No marketing words (fast, scalable, secure, seamless, production-ready) unless a verified metric supports them.
- No secrets or personal data.
- Every sentence starts with a capital letter, and proper nouns keep their official form (GitHub, Node.js, PostgreSQL, LaTeX).
- Write full sentences, with no exclamation marks, slang, or all-caps words.

## Process

1. Identify the requested docs and affected sections. Reuse current facts and inspect the shortest authoritative source for each changed or unverified claim.
2. Keep one home per fact using the [Documentation Map](#documentation-map). For moved or renamed sections, search for inbound paths and anchors before editing. Update the callers and remove obsolete content.
3. Check changed commands, paths, and claims. Reuse run logs or CI for equivalent commands. Verify destructive or credential-dependent commands from source unless execution is authorised.
4. Add screenshots when requested, needed to explain the UI, or replacing stale images. Use supported configurations and current captures. For a requested notebook walkthrough, read [references/notebook-walkthrough.md](references/notebook-walkthrough.md).
5. Update the README documentation index only when the docs it links to change.

## Documentation Tools

- **Inventory and trace.** Use `git ls-files`, `git grep`, and `git diff` to locate the source of a changed fact, duplicate commands, and inbound references to moved sections. Use the manifest, schema, help output, or matching test log as evidence for each claim. [Git command reference](https://git-scm.com/docs/git).
- **Check links and text.** Use Lychee in offline mode for scoped local link checks, with anchor checking when applicable. Check external links against opened sources and record access failures. Use markdownlint for configured Markdown rules, Vale for configured prose rules, and the project's formatter such as Prettier for formatting. [Lychee](https://github.com/lycheeverse/lychee), [markdownlint](https://github.com/DavidAnson/markdownlint), [Vale](https://vale.sh/docs/), [Prettier CLI](https://prettier.io/docs/cli).
- **Check runnable material.** Use the exact documented command in the intended environment when authorised. Use `frontend-design` for fresh UI captures and the notebook skill's `inspect` command to read saved notebook results. Review the explanation and figures against their source.

## Verification

- [ ] Trace changed facts to source and commands to run evidence or source inspection. Identify commands whose execution remains unverified.
- [ ] Verify changed links and affected inbound paths and anchors. Review the diff for obsolete guidance, duplication, and secrets.
- [ ] Match requested screenshots or notebook outputs to the supported state or saved run they document.
