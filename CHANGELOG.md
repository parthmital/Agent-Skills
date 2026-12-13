# Changelog

Purpose: what changed for people who use these skills, and what they must do after pulling. Read when: updating an installed copy.

People use this repository straight from `main`, so entries are grouped by date, in the [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) categories. Small wording changes are not listed.

## 2026-12-13

### Added

- `production-architecture`: complete end-to-end testing, with an inventory of every screen, control, role, and endpoint, a measured coverage gate in CI, and a seeded explorer.
- `AGENTS.md`: Critique First, Ambition, and Deterministic Tools.
- `frontend-design`: a critique before any design, one home per action, complete migration, limits on unique CSS values, and `scripts/check_title_case.py`.
- `check_paper.py --allow-books`, for theses and venues that accept scholarly books. `--check-links` fails on retracted references, and the report lists first-person words and semicolons.
- Checkers for steps that agents did by hand: `check_docs.py`, `check_commit_message.py`, `check_career_text.py`, `count_name_styles.py`, and `collect-page-facts.js`.
- Evaluation prompts in `evals/evals.json` for five skills.
- `LICENSE` (MIT), `CONTRIBUTING.md`, and this file.
- `scripts/check_all.py` runs every check. CI runs it on Ubuntu and Windows, with a weekly run and a dependency audit.

### Changed

- `project-docs` gives every repository a `CHANGELOG.md`, and `git-commit-and-push` updates it with each change that users notice.
- `AGENTS.md`: every workflow step that a program can do is automated, and critiques stay out of tracked files.
- All user-facing text uses Title Case, where `frontend-design` used sentence case before. The helper scripts now print Title Case too. **Action needed**: update anything that matches their old output.
- `AGENTS.md` asks for complete, measured end-to-end coverage with the fewest CI jobs. Before, it asked for minimal pipelines.
- `AGENTS.md` no longer lists the skills: each `description` decides when a skill loads. The descriptions are about 350 to 450 characters.
- `production-architecture` picks a launch command that fits the stack. `npm run dev` stays the choice wherever Node.js is already used.
- `notebook_doctor.py check-kaggle` accepts any flushed logging and no longer requires `tqdm`.
- `requirements.txt` holds only what the helper scripts need. **Action needed** to run the checks: install `requirements-dev.txt` and run `npm ci`.
- `check_paper.py` no longer passes `--reruns 3` to Tectonic.

### Fixed

- `resume-and-linkedin` creates the build folder before compiling.
- `notebook_doctor.py` names the cell that is not a JSON object, recognises aliased process pools, and ignores unrelated names such as `Pool`.
- `check_paper.py` reads `\include` files in subfolders, so citation order and uncited entries are right for papers with chapter folders.

## 2026-11-30

### Changed

- The worker definitions moved from `claude-code-agents/` to `subagent-delegation/assets/claude-code-agents/`. **Action needed**: create the `~/.claude/agents` junction again.

### Removed

- The Antigravity worker definitions. **Action needed**: delete `~/.gemini/config/agents.json`.

## 2026-11-13

### Changed

- Merged `research-driven-development` into `internet-research`, `readme-generator` into `project-docs`, and `resume-tailoring` with `linkedin-project-description` into `resume-and-linkedin`. **Action needed**: delete the old links and run the installation loop again.
