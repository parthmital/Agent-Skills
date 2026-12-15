---
name: subagent-delegation
description: Decides whether a piece of work is cheaper inline or in a worker subagent across any supporting harness, picks the smallest capable worker tier and lowest effort that will succeed, writes a short brief, and validates the result cheaply. Ships optional `task-worker` and `research-worker` templates. Use before spawning any subagent, before reading many files, long logs, or many web pages in the main session, or when the user asks to delegate, parallelise, orchestrate, use subagents, or save usage limits.
---

# Subagent Delegation

## Overview

The goal is the lowest total usage for a correct result, not maximum delegation. A worker may use a smaller, cheaper model tier or lower effort than the main session, yet every spawn still pays fixed overhead:

- The orchestrator spends output tokens writing the brief and re-reads the returned report on later turns.
- Each worker starts cold (system rules, skill metadata, tool schemas) without the parent's prompt cache.
- The orchestrator validates every result, and a failed worker triggers retries or rework.

Delegation pays only when the worker absorbs substantially more reading or execution than brief, cold start, report, and validation cost. Inline is the default.

## When to Use

- Before every subagent spawn, and before reading many files, long logs, or many web pages in the main session.
- If the active harness does not support subagents, or does not expose cost-saving worker settings when context overflow is not at risk, work inline with the same bounded reading discipline.
- `AGENTS.md` gives standing permission to spawn qualifying workers without asking.

## Process

1. **Decide.** Delegate only when every condition holds, otherwise work inline:
   - The task would load heavy context into the main session (roughly 20+ files, 1,500+ lines, long logs/scanner output, or several web pages).
   - Output compresses to a short checkable report (about 25 lines) verified cheaply by a command, test, quoted URL, `path:line`, or short diff.
   - The brief is far shorter than the work itself (paths and decisions, never conversation history).
   - The task is not an architectural, scope, security, or user-facing decision, not high-risk (security fixes, migrations, public API changes, irreversible actions), and needs no interactive user back-and-forth.
2. **Size:** one worker per independent chunk of reading, batching small related tasks together. Never assign two workers to read the same files. Run workers in parallel only when independent and editing disjoint files (or isolated worktrees where supported).
3. **Pick tier and effort** supported by the active harness, starting at the lowest level that fits:
   - Prefer a smaller, lower-cost worker tier when the harness offers model or tier selection (else inherit only when context isolation alone pays off).
   - Raise effort by one step only after a reasoning failure, never for an unclear brief:

   | Effort   | Use for                                                                                               |
   | -------- | ----------------------------------------------------------------------------------------------------- |
   | `low`    | Mechanical recipes: bulk renames, formatting fixes, running checks and returning failures             |
   | `medium` | Default: bounded searches and summaries, routine edits from a clear spec, cited fact lookups          |
   | `high`   | Multi-step analysis, cross-source synthesis, debugging failing tests without a given root cause       |
   | `xhigh`  | Ceiling: hard analysis or debugging that failed at `high`. Avoid max effort unless strictly justified |

4. **Brief** in seven short parts:
   1. **Goal:** one sentence stating the outcome.
   2. **Context:** exact paths, decisions already made, and skills to load by name.
   3. **Scope:** what to change or answer, and what to leave untouched.
   4. **Constraints:** key negative rules (no extra dependencies, commits, weakened assertions, or notebook execution).
   5. **Deliverable:** the shortest structured summary format (never paste whole files or raw logs).
   6. **Done when:** exact check command and expected result.
   7. **If blocked:** stop and report the blocker instead of guessing or widening scope.
5. **Validate** with the cheapest proving check:
   - Code: rerun the done-when command and check `git diff --ignore-cr-at-eol --stat`, reading hunks only for risky files.
   - Research: open primary sources behind decisions and verify URLs or `path:line` evidence.
   - Run repository-wide checks once after all workers finish.
6. **Recover:** on a partial or wrong result, send one targeted follow-up to the same worker. On a second failure, take over inline and revert out-of-scope edits.
7. **Measure** subagent usage with the active harness's telemetry when available, reducing delegation if total usage rises.

## Harness Adapters

- Keep delegation logic model-agnostic and harness-agnostic: map tier and effort choices to whatever controls the active harness provides (`model`, `effort`, `tier`, or `inherit`).
- Optional markdown agent templates for harnesses that load directory-based agent definitions live in [assets/claude-code-agents/task-worker.md](assets/claude-code-agents/task-worker.md) and [assets/claude-code-agents/research-worker.md](assets/claude-code-agents/research-worker.md) with `model: inherit` so no model is hardcoded.

## Examples

Inline, not delegated: `Rename calc_total in 4 files and rerun tests.` (Reading 4 files costs less than a brief, cold start, and report.)

Delegated: `Find every environment variable read across 30 services under services/ and return a path:line table.` (Heavy reading compresses into a short table spot-checked with `git grep`.)

Bad brief: `Fix the billing tests.`

Good brief (task worker at `low` effort, illustrative Python project):

```text
Goal: update tests/billing after calc_total became compute_invoice_total in src/billing/totals.py (already done).
Context: ~40 call sites in src/ and tests/. Follow naming-conventions. Run checks with .venv/Scripts/python.
Scope: update call sites in src/ and tests/ only. Do not edit totals.py or assertions.
Constraints: no new dependencies, commits, or unrelated refactors.
Deliverable: changed files (one line each), final pytest summary line, unresolved items.
Done when: `.venv/Scripts/python -m pytest tests/billing -q` passes and `git grep -n calc_total` is empty.
If blocked: stop and report the failing test and error.
```

## Common Rationalisations

| Rationalisation                        | Reality                                                                                   |
| -------------------------------------- | ----------------------------------------------------------------------------------------- |
| "The worker tier is cheaper, delegate" | Only per token. Brief, cold start, report, validation, and retries often cost more total. |
| "Use maximum effort to be safe"        | High effort multiplies thinking tokens. Start at the lowest fitting level.                |
| "Parallel is faster, so spawn more"    | Parallelism cuts wall time, not total usage, and adds per-spawn startup overhead.         |
| "The worker said checks pass"          | Re-run the proving command once yourself.                                                 |
| "Re-read everything the worker read"   | Redoing the reading erases the saving. Verify claims cheaply.                             |
| "The worker will figure out context"   | Workers start cold. Missing context causes wrong work and expensive retries.              |

## Red Flags

- Spawning a worker for work smaller than its brief, or for a design/scope decision.
- Hardcoding a specific vendor model or assuming only one harness can delegate.
- Using `high` or `xhigh` effort on mechanical or fully specified edits.
- Multiple workers reading overlapping files, or returning whole files and raw logs.
- Resending the same brief after a failure instead of refining once or taking over inline.

## Verification

- [ ] Every spawn passed Decide and saved net context over inline execution.
- [ ] Each worker used the lowest fitting tier and effort available, with a seven-part brief.
- [ ] Parallel workers had independent scopes and disjoint file edits.
- [ ] Every result was validated cheaply, repository checks ran once at the end, and unverified items are stated.
