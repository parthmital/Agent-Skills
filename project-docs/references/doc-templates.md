# Doc Templates

Contents: README.md, AGENTS.md, ARCHITECTURE.md, DATABASE.md, DESIGN.md, SECURITY.md, RESEARCH.md, CONTRIBUTING.md, CHANGELOG.md.

Every file except README.md and AGENTS.md starts with its H1, then `Purpose: ... Read when: ...` and `Last verified: YYYY-MM-DD.` as in the examples. Omit any section with nothing to say for this repository.

## README.md

Depth follows the `project-docs` Process. Opens with the H1 and a one-paragraph overview (what it is, who it is for), then a table of contents when there are more than four sections. Candidate sections, in this order, only when the fact ledger supports them: Screenshots, Quick Start, Features, Tech Stack, Structure, Prerequisites, Installation, Configuration, Environment Variables, Running, Scripts, API, Testing, Build, Deployment, Troubleshooting, Known Limitations, Contributing, Licence, Documentation.

- Quick Start, near the top: the minimum verified steps. For each command, what it does, where to run it, the expected result, and common errors with fixes.
- Tech Stack: name, version, purpose, and where it is used.
- Environment Variables table: name, required or optional, purpose, format, safe example, default, security notes. Never real secrets.
- API, only when endpoints exist, verified from code: method, route, purpose, auth, parameters, body, responses, status codes, one example request and response.
- Structure: a plain ASCII tree in a `text` block with names only. Describe directories in prose or a table, or link `ARCHITECTURE.md`.
- Mermaid diagrams only when the repository holds enough information for an accurate one.
- Troubleshooting table: problem, likely cause, diagnostic command, resolution.
- Metrics only when verifiable: name, value, source file or command. For an important unmeasured metric write exactly `Not measured in the current repository.`
- Badges only when they reflect real, working services.
- Ends with a `## Documentation` table of every other doc that exists: file and the question it answers.

### README Screenshots

For any repository with a GUI, straight after the overview:

- One row per main screen and theme (light, then dark when the UI has both), one column per width (375px, 768px, 1440px). Each cell embeds a relative path into `docs/screenshots/` with alt text naming the screen, theme, and width.
- Each image is a viewport-only capture (what a user sees on that device), never a full-page scroll capture.
- Images match the current UI: re-capture them after each UI change, and remove images of deleted screens.

Layout (illustrative):

```markdown
## Screenshots

| Screen           | 375px                                                                  | 768px                                                                  | 1440px                                                                   |
| ---------------- | ---------------------------------------------------------------------- | ---------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| Dashboard, light | ![Dashboard, light, 375px](docs/screenshots/dashboard-375px-light.png) | ![Dashboard, light, 768px](docs/screenshots/dashboard-768px-light.png) | ![Dashboard, light, 1440px](docs/screenshots/dashboard-1440px-light.png) |
| Dashboard, dark  | ![Dashboard, dark, 375px](docs/screenshots/dashboard-375px-dark.png)   | ![Dashboard, dark, 768px](docs/screenshots/dashboard-768px-dark.png)   | ![Dashboard, dark, 1440px](docs/screenshots/dashboard-1440px-dark.png)   |
```

## AGENTS.md

Loaded by most agents in every session, so keep it to what most tasks need, under about 60 lines.

```markdown
# Agent Guide

## Commands

Install, run, test (all, and one file), lint, format, type-check, build: one line each, exactly as run.

## Conventions

Naming table from `naming-conventions` (kind, convention, example, exceptions), then rules the code follows that a linter does not enforce: error handling, file placement, test style.

## Gotchas

Non-obvious traps, each as `- **<symptom>**: <cause>. <fix>.`

## Docs

One line per other doc: when to read it.
```

## ARCHITECTURE.md

```markdown
# Architecture

Purpose: how the code is organised and why. Read when: adding a module, moving code, or changing dependencies between parts.
Last verified: YYYY-MM-DD.

## Overview

Runtime model (processes, services, jobs) and the main data flow, with a small diagram if it helps.

## Module Map

Table: module or path, responsibility, public API, may depend on.

## Dependency Rules

Allowed directions and how they are enforced.

## Where New Code Goes

One line per kind of change.

## Decisions

`<decision>: <reason>`, linking `RESEARCH.md` where researched.

## Allowed Duplication

Each exception and its reason.

## Growth Signals

Measurable signs that the next restructuring is due.
```

## DATABASE.md

```markdown
# Database

Purpose: what data is stored and which rules hold. Read when: changing schema, queries, migrations, or data access.
Last verified: YYYY-MM-DD.

## Stores

Table: store, engine and version, what it holds, where it is configured.

## Entities

Table per entity or one table: entity, key, important columns, relations. Point to the schema file as the source of truth instead of copying every column.

## Invariants

Rules the data must always satisfy, and where each is enforced (constraint, code, or both).

## Indexes and Queries

Hot queries and the indexes that serve them.

## Migrations

How to create, apply, and roll back, exactly as run, and the rules (never edit an applied migration).

## Data Lifecycle

Seeding, retention, deletion, backups, personal data handling.
```

## DESIGN.md

```markdown
# Design

Purpose: how the UI looks and behaves. Read when: changing any user-facing UI.
Last verified: YYYY-MM-DD.

## Tokens

Palette with roles and light and dark values, type scale, spacing and grid, breakpoints.

## Components

Inventory with states, and the library each is built on.

## Patterns

Icons, motion rules, copy terminology, layout patterns, the signature idea.

## Decisions

`<decision>: <reason>`, with references and libraries reused.
```

## SECURITY.md

```markdown
# Security

Purpose: how this project is protected and what risk remains. Read when: touching authentication, input handling, secrets, dependencies, CI, or infrastructure.
Last verified: YYYY-MM-DD.

## Reporting

How to report a vulnerability.

## Threat Model

Assets, trust boundaries, entry points, main threats.

## Controls

Scanners, guardrails, and protections in place, and where each lives.

## Findings

Table: ID, severity, CWE, status, location, fix. No exploit details for unfixed findings.

## Residual Risks and Required Actions

What remains, and what the owner must do (rotate credentials, change settings).
```

## RESEARCH.md

One section per topic, newest information merged into the existing section rather than duplicated. Mark superseded findings.

```markdown
# Research

Purpose: dated evidence behind technology and design decisions. Read when: choosing or revisiting a library, service, model, dataset, or approach.

## <Topic> (YYYY-MM-DD)

**Brief:** the decision and its hard constraints.
**Scope:** what was searched, and when.
**Findings:** facts with sources; inferences marked.
**Decision:** Adopt, Adapt, Borrow, or Build, with the reason and alternatives considered.
**Sources:** grouped by type, opened links only.
```

## CONTRIBUTING.md

```markdown
# Contributing

Purpose: how outside contributors propose changes. Read when: preparing a contribution.
Last verified: YYYY-MM-DD.

## Setup

Link `README.md`; add only contributor-specific steps.

## Workflow

Branching, commit format, checks to run, pull request rules, review expectations.
```

## CHANGELOG.md

Every repository has one, in the [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) categories. It is for the people who use the project, so an entry says what changed for them, not which files changed. Refactors, test changes, and routine updates stay in the Git history.

```markdown
# Changelog

Purpose: what changed for users, and what they must do. Read when: updating, or tracing when behaviour changed.

## Unreleased

### Changed

- Exports use UTF-8. **Action needed**: reopen old files with the right encoding.

## 1.4.0 (YYYY-MM-DD)

### Fixed

- Totals include refunds made on the last day of the month.
```

- Categories, only those with entries: Added, Changed, Deprecated, Removed, Fixed, Security. Newest section first.
- Add the entry in the same change as the behaviour. A release renames `Unreleased` to the version and date.
- A repository used straight from its main branch has no versions: use one section per date.
- Start the part of an entry that users must act on with **Action needed**.
- **No changelog yet**: draft it from the history with `npx --yes git-cliff@2.14.2 --config keepachangelog --output .agent-local/tmp/changelog-draft.md`, then rewrite the draft into user-facing entries and drop what users never see. Never commit the raw draft: commit subjects describe code, not effects.
