---
name: project-docs
description: Writes and verifies repository documentation. Use to create, update, or audit a README, AGENTS.md, architecture, database, design, security, research, contributing or release docs, or a notebook walkthrough.
---

# Project Docs

## When to Use

- Creating, updating, or auditing `README.md` or any file in the map below, or the whole set.
- Report audit findings and fix authorised issues.
- Other skills that write a file in the map follow its template here. Their own steps decide the content.

## Documentation Map

- `README.md` (`project-docs`). Setup and use.
- `AGENTS.md` (`skill-improvement`). Shared task rules. Use this skill for structure.
- `ARCHITECTURE.md` (more than a handful of modules, `production-architecture`). How is the code organised, and why?
- `DATABASE.md` (a database, schema, or persistent store, `project-docs`). What data is stored, and what rules hold?
- `DESIGN.md` (a user-facing UI, `frontend-design`). How does the UI look and behave?
- `SECURITY.md` (a security review ran, or a public repo, `security-hardening`). How is it protected, and what is at risk?
- `RESEARCH.md` (any researched decision, `internet-research`). What was evaluated before choosing?
- `CONTRIBUTING.md` (the repo accepts outside contributions, `project-docs`). How do outsiders contribute?
- `CHANGELOG.md` (the project publishes versioned releases, `project-docs`). What changed in each release?

- Create files only when they have project-specific content.

## Format Rules

- After the H1, use `Purpose: <question>. Read when: <tasks>.` and `Last verified: YYYY-MM-DD.` Start the README with a one-paragraph overview instead.
- Use the bold labels in [Doc Templates](#doc-templates) as section headings where applicable. Omit empty sections.
- Write what the code cannot tell quickly: rules, invariants, reasons, boundaries, gotchas, and exact commands.
- Never list what `ls`, a manifest, or a quick read of the code shows.
- Use short bullets or tables with one fact per item. Repo-relative paths and commands in backticks, exactly as run.
- One home per fact. Elsewhere, link to it (`ARCHITECTURE.md#module-map`). `README.md` ends with the index of the other docs.
- Decisions inline as `<decision>: <reason>`. A researched decision links its `RESEARCH.md` section.
- Aim for 200 lines per project doc. Allow longer READMEs when needed.
- Split detailed project topics into `docs/<topic>.md` with a reading cue. Keep bundled instructions self-contained under the limits in `AGENTS.md`.
- Simple, formal Indian English.
- Use ASCII for project prose and Mermaid. Preserve required syntax, literal examples and proper names.
- No marketing words (fast, scalable, secure, seamless, production-ready) unless a verified metric supports them.
- No secrets or personal data.
- Every sentence starts with a capital letter, and proper nouns keep their official form (GitHub, Node.js, PostgreSQL, LaTeX).
- Write full sentences, with no exclamation marks, slang, or all-caps words.

## Process

1. Identify the requested docs and affected sections. Reuse current facts and inspect the shortest authoritative source for each changed or unverified claim.
2. Keep one home per fact using the [Documentation Map](#documentation-map).
   - For moved or renamed sections, search for inbound paths and anchors before editing.
   - Update the callers and remove obsolete content.
3. Check changed commands, paths, and claims.
   - Reuse run logs or CI for equivalent commands.
   - Verify destructive or credential-dependent commands from source unless execution is authorised.
4. Add screenshots when requested, needed to explain the UI, or replacing stale images.
   - Use supported configurations and current captures.
   - For a requested notebook walkthrough, read [Notebook Repository Walkthrough](#notebook-repository-walkthrough).
5. Update the README documentation index only when the docs it links to change.

## Documentation Tools

- Use `git ls-files`, `git grep`, and `git diff` to trace facts, find duplicate commands, and locate inbound links. [Git command reference](https://git-scm.com/docs/git).
- Use the manifest, schema, help output, or matching test log as evidence for each claim.
- Check scoped local links and anchors in Lychee offline mode. [Lychee](https://github.com/lycheeverse/lychee).
- Check external links against opened sources and record access failures.
- Run configured Markdown rules with markdownlint and prose rules with Vale. [markdownlint](https://github.com/DavidAnson/markdownlint), [Vale](https://vale.sh/docs/).
- Check formatting with the project's formatter. [Prettier CLI](https://prettier.io/docs/cli).
- **Check runnable material.** Use the exact documented command in the intended environment when authorised.
- Use `frontend-design` for fresh UI captures and the notebook skill's `inspect` command to read saved notebook results.
- Review the explanation and figures against their source.

## Doc Templates

### README.md

- Follow the `project-docs` Process for depth.
- Open with a paragraph on what the project is and whom it serves. Add a table of contents above four sections.
- Use applicable sections in this order.
  1. Screenshots, Quick Start, Features, Tech Stack, Structure, Prerequisites.
  2. Installation, Configuration, Environment Variables, Running, Scripts, API.
  3. Testing, Build, Deployment, Troubleshooting, Known Limitations.
  4. Contributing, Licence, Documentation.

- Add screenshots where they explain the UI or replace stale documentation. Use supported viewport and theme combinations, relative paths, and descriptive alt text.
- Reuse matching captures. Follow `frontend-design` when recording new ones.
- Quick Start, near the top: the minimum verified steps.
- For each command, what it does, where to run it, the expected result, and common errors with fixes.
- Tech Stack: name, version, purpose, and where it is used.
- Environment Variables table: name, required or optional, purpose, format, safe example, default, security notes. Never real secrets.
- API, only when endpoints exist, verified from code: method, route, purpose, auth, parameters, body, responses, status codes, one example request and response.
- Structure: a plain ASCII tree in a `text` block with names only. Describe directory responsibilities in bullets, or link `ARCHITECTURE.md`.
- Mermaid diagrams only when the repository holds enough information for an accurate one.
- Troubleshooting table: problem, likely cause, diagnostic command, resolution.
- Metrics only when verifiable: name, value, source file or command. For an important unmeasured metric write exactly `Not measured in the current repository.`
- Badges only when they reflect real, working services.
- Ends with a `## Documentation` table of every other doc that exists: file and the question it answers.

### AGENTS.md

- For project guides, aim for 60 lines of frequently needed rules. Preserve the shared bundle guide when installed.
- **Commands**. Exact install, run, test (suite and file), lint, format, type-check and build commands.
- **Conventions**. Naming table by kind, convention, example and exception. Include error handling, placement and test rules beyond linters.
- **Gotchas**. Symptom, cause and fix.
- **Docs**. When to read each document.

### ARCHITECTURE.md

- **Overview**. Processes, services, jobs and data flow. Diagram if helpful.
- **Module Map**. Path, responsibility, public API and allowed dependencies.
- **Dependency Rules**. Directions and enforcement.
- **Where New Code Goes**. One line per change type.
- **Decisions**. Reasons and research links.
- **Allowed Duplication**. Exceptions and reasons.
- **Growth Signals**. Measurable restructuring triggers.

### DATABASE.md

- **Stores**. Engine, version, contents and config path per store.
- **Entities**. Keys, relevant columns, relations and schema links by entity.
- **Invariants**. Rules and enforcement in constraints or code.
- **Indexes and Queries**. Hot queries and supporting indexes.
- **Migrations**. Exact creation, application and rollback commands. Never edit applied migrations.
- **Data Lifecycle**. Seeds, retention, deletion, backups and personal data handling.

### DESIGN.md

- **Tokens**. Colour roles across themes, type scale, spacing, grid and breakpoints.
- **Components**. States and underlying libraries.
- **Patterns**. Icons, motion, copy, layout and distinguishing idea.
- **Decisions**. Reasons, references and reused libraries.

### SECURITY.md

- **Reporting**. How to report vulnerabilities.
- **Threat Model**. Assets, trust boundaries, entry points and threats.
- **Controls**. Scanners, safeguards and locations.
- **Findings**. ID, severity, CWE, status, location and fix. Omit exploit details for unresolved findings.
- **Residual Risks and Required Actions**. Remaining risks and actions for owners, including rotation and configuration.

### RESEARCH.md

- Use one `## <Topic> (YYYY-MM-DD)` per decision. Merge updates and mark superseded findings.
- **Brief**. Decision and constraints.
- **Scope**. Search coverage and date.
- **Findings**. Cited facts and labelled inferences.
- **Decision**. Adopt, Adapt, Borrow or Build, with reasons and alternatives.
- **Sources**. Group opened links by type.

### CONTRIBUTING.md

- **Setup**. Link `README.md` and add contributor-specific steps.
- **Workflow**. Branches, commit format, checks, pull requests and review.

### CHANGELOG.md

- [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format: an `Unreleased` section, then one section per version with date, grouped as Added, Changed, Deprecated, Removed, Fixed, Security.

## Notebook Repository Walkthrough

- Use for a requested walkthrough or affected notebook documentation.

- Read the cells and saved results needed for the scope. Reuse current metrics.
- Verify all cells and outputs only for a full walkthrough. Do not execute locally.
- One subsection per notebook, in execution order.
- Explain each code cell or related group, including its purpose, reason, and key parameters.
- Quote exact results such as shapes, class counts, hyperparameters, per-epoch or per-fold scores, and final values.
- Results section: relevant metrics in tables of metric, value, split or fold, and source, including per-class, per-fold, and per-epoch values.
- Embed relevant output images beside their source cell or result.
- Use relative paths with spaces encoded as `%20` and captions that explain the images.
- Unattached images go in results.
- Describe prediction and submission files (contents, shape, columns). List weights and checkpoints with size and purpose, not embedded.
- Interpret only as far as the numbers go. If a notebook has no saved outputs, say so.

## Verification

- [ ] Trace changed facts to source and commands to run evidence or source inspection. Identify commands whose execution remains unverified.
- [ ] Verify changed links and affected inbound paths and anchors. Review the diff for obsolete guidance, duplication, and secrets.
- [ ] Match requested screenshots or notebook outputs to the supported state or saved run they document.
