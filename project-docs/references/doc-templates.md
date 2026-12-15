# Doc Templates

- Use the file and owner from the `project-docs` Documentation Map.
- Use its Format Rules for the header and omit empty sections.

## README.md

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

## AGENTS.md

- Aim for 60 lines or fewer. Include rules most tasks need.

```markdown
# Agent Guide

Purpose: rules and commands every agent task in this repository needs. Read when: always.
Last verified: YYYY-MM-DD.

## Commands

- Install, run, test (all, and one file), lint, format, type-check, build: one line each, exactly as run.

## Conventions

- Use the `naming-conventions` table for kind, convention, example, and exceptions.
- Document rules linters cannot enforce, such as error handling, file placement, and test style.

## Gotchas

- Non-obvious traps, each as `- **<symptom>**: <cause>. <fix>.`

## Docs

- One line per other doc: when to read it.
```

## ARCHITECTURE.md

```markdown
# Architecture

Purpose: how the code is organised and why. Read when: adding a module, moving code, or changing dependencies between parts.
Last verified: YYYY-MM-DD.

## Overview

- Runtime model (processes, services, jobs) and the main data flow, with a small diagram if it helps.

## Module Map

- Table columns: module or path, responsibility, public API, and permitted dependencies.

## Dependency Rules

- Allowed directions and how they are enforced.

## Where New Code Goes

- One line per kind of change.

## Decisions

- `<decision>: <reason>`, linking `RESEARCH.md` where researched.

## Allowed Duplication

- Each exception and its reason.

## Growth Signals

- Measurable signs that the next restructuring is due.
```

## DATABASE.md

```markdown
# Database

Purpose: what data is stored and which rules hold. Read when: changing schema, queries, migrations, or data access.
Last verified: YYYY-MM-DD.

## Stores

- Table columns: store, engine and version, contents, and config path.

## Entities

- Use one table or one per entity. Give entity, key, relevant columns, relations, and a link to the schema.

## Invariants

- Rules the data must always satisfy, and where each is enforced (constraint, code, or both).

## Indexes and Queries

- Hot queries and the indexes that serve them.

## Migrations

- How to create, apply, and roll back, exactly as run, and the rules (never edit an applied migration).

## Data Lifecycle

- Seeding, retention, deletion, backups, personal data handling.
```

## DESIGN.md

```markdown
# Design

Purpose: how the UI looks and behaves. Read when: changing any user-facing UI.
Last verified: YYYY-MM-DD.

## Tokens

- Palette with roles and light and dark values, type scale, spacing and grid, breakpoints.

## Components

- Inventory with states, and the library each is built on.

## Patterns

- Icons, motion rules, copy terminology, layout patterns, the signature idea.

## Decisions

- `<decision>: <reason>`, with references and libraries reused.
```

## SECURITY.md

```markdown
# Security

Purpose: how this project is protected and what risk remains. Read when: touching authentication, input handling, secrets, dependencies, CI, or infrastructure.
Last verified: YYYY-MM-DD.

## Reporting

- How to report a vulnerability.

## Threat Model

- Assets, trust boundaries, entry points, main threats.

## Controls

- Scanners, guardrails, and protections in place, and where each lives.

## Findings

- Table columns: ID, severity, CWE, status, location, and fix. Omit exploit details for unfixed findings.

## Residual Risks and Required Actions

- What remains, and what the owner must do (rotate credentials, change settings).
```

## RESEARCH.md

- One section per topic, newest information merged into the existing section rather than duplicated. Mark superseded findings.

```markdown
# Research

Purpose: dated evidence behind technology and design decisions. Read when: choosing or revisiting a library, service, model, dataset, or approach.
Last verified: YYYY-MM-DD.

## <Topic> (YYYY-MM-DD)

- **Brief:** the decision and its hard constraints.
- **Scope:** what was searched, and when.
- **Findings:** facts with sources; inferences marked.
- **Decision:** Adopt, Adapt, Borrow, or Build, with the reason and alternatives considered.
- **Sources:** grouped by type, opened links only.
```

## CONTRIBUTING.md

```markdown
# Contributing

Purpose: how outside contributors propose changes. Read when: preparing a contribution.
Last verified: YYYY-MM-DD.

## Setup

- Link `README.md`; add only contributor-specific steps.

## Workflow

- Branching, commit format, checks to run, pull request rules, review expectations.
```

## CHANGELOG.md

- [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format: an `Unreleased` section, then one section per version with date, grouped as Added, Changed, Deprecated, Removed, Fixed, Security.
