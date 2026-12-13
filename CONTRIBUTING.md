# Contributing

Purpose: how to propose a change to these skills. Read when: preparing a contribution.
Last verified: 2026-12-13.

## Setup

Install the tools as shown in [README.md](README.md#checks), then run `scripts/check_all.py` once before changing anything, so that later failures are yours.

## Workflow

1. Open an issue first for a new skill or a change in what a skill does. A typo or a broken command needs no issue.
2. Branch as `<type>/<kebab-summary>`, such as `fix/tectonic-install`.
3. Follow the Skill Anatomy and steps in [skill-improvement](skill-improvement/SKILL.md). Change an existing rule rather than adding a second one beside it.
4. A script fix starts with a test in `tests/` that fails without it.
5. Update the README, the skill's `agents/openai.yaml`, and [CHANGELOG.md](CHANGELOG.md) in the same change. A new fact from outside gets a source in [RESEARCH.md](RESEARCH.md).
6. Run `scripts/check_all.py` until everything passes in one run.
7. Commit in the format of [git-commit-and-push](git-commit-and-push/SKILL.md), one logical change per commit.

## Review

A reviewer checks that the change solves a problem that really occurred, that every step ends in something checkable, and that always-loaded text (`AGENTS.md` and the `description` fields) did not grow without a reason. Contributions are accepted under the [MIT License](LICENSE).
