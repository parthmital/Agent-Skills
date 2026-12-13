# Notebook Maintenance

Read when a notebook has hidden state, outputs to keep or clear, merge conflicts, or the same change in many cells. `<doctor>` is this skill's `scripts/notebook_doctor.py`.

## Hidden State

Look for names used before their defining cell, irregular execution counts, `globals()`, `locals()`, `exec`, `eval`, `%run` or cross-notebook dependencies, mutable globals changed across cells, late imports, paths outside `/kaggle/input/` and `/kaggle/working/`, and cells relying on a previously displayed object. Reorder, initialise explicitly, or merge coupled cells. Check: reading top to bottom, every name is defined before its first use.

## Output Policy

- Source-controlled Kaggle notebook: clear outputs and counts before committing unless the user wants Kaggle outputs kept.
- Report notebook whose outputs are the deliverable: keep outputs, remove stale errors.
- Remove large binary or base64 outputs. They belong in `/kaggle/working/` and the zip. Keep widget metadata unless cleaning it.
- `python <doctor> clean nb.ipynb --backup` clears outputs and counts. `--drop-widgets` also drops widget state.

## Merge Conflicts

Keep every version, summarise each per cell, merge by cell ID and meaning, and rebuild with `nbformat`. For teams, suggest `nbdime config-git --enable` for notebook-aware diffs and `nbstripout --install` when outputs need not be kept, both installed in `.venv` and repo-scoped (no `--global` unless asked), and never stripping intentional output deliverables. Check: `validate` passes and no merge marker is left.

## Delegation

Only bulk mechanical edits across many cells or notebooks (markdown explanations, logging calls, path fixes) may go to a `task-worker`, when `subagent-delegation` shows it is cheaper, with `validate` and `check-kaggle` as its done-when check. Runtime budgets, hardware and multiprocessing design, and stuck-run diagnosis stay in the main session.
