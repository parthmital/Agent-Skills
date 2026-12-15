---
name: kaggle-jupyter-notebooks
description: Creates, edits, validates, repairs, diffs, and merges notebooks. Use for .ipynb changes, notebook outputs or metadata, and notebook runs, hangs, logging, or resource budgets in Kaggle, Jupyter, or Colab.
---

# Kaggle Jupyter Notebooks

## Runtime Selection

- Identify the target from the request or the existing notebook. Apply Kaggle authoring, hardware, and budget rules to Kaggle targets. Default to Kaggle GPU T4 x2 only for new Kaggle GPU workloads without a specified accelerator.

## Rules

1. Keep local work to static inspection and editing. Skip local kernels, training, `nbconvert --execute`, and installs of notebook runtime dependencies. Claim successful execution, speed, or metrics only with evidence from the target runtime.
2. Never edit raw notebook JSON with text replacement. Use `nbformat` or `<doctor>`.
3. Back up before mutating unless the file is clean in version control (`--backup` writes to `<repo>/.agent-local/backups/`).
4. Preserve cell IDs, order, types, attachments, and unknown metadata unless the task or a fix requires a change.
   - Clear counts only when applying the output policy. Keep untouched outputs and metadata otherwise.
   - A notebook downloaded from a Kaggle run has new cell IDs: when its sources match the committed copy, restore the committed IDs by position.
5. For Kaggle runtime edits, verify affected cells in a fresh top-to-bottom Kaggle run with no state from earlier runs.
6. Kaggle notebooks must be self-contained. Supply modules absent on Kaggle through a Kaggle utility script or dataset.
7. For Kaggle, read from `/kaggle/input/` (read-only), and write every output to `/kaggle/working/`.
8. For affected long-running Kaggle stages, follow [liveness](references/kaggle-authoring.md#realtime-output-and-liveness). Log stage start, end, duration, and progress with ETA. Keep gaps under about 2 minutes.
9. For affected multiprocessing, follow [deadlock prevention](references/kaggle-authoring.md#prevent-deadlocks). Use spawn with importable workers, one DataLoader per run, and timeouts on all waits.
10. Budget changed Kaggle execution to finish in one session.
    - Read [references/runtime-budget.md](references/runtime-budget.md) before creating a Kaggle notebook or changing its epochs, folds, seeds, model size, or search budgets.

## Kaggle Structure

- First cell: markdown overview of goal, data sources, approach, model, hardware, estimated run time against the session limit, outputs and `/kaggle/working/` layout, and required Kaggle settings (accelerator, attached datasets, Internet if `pip install` is used).
- A markdown cell before every code cell: what it does, why, key choices, expected output. Update it when the code changes.
- Numbered sections (setup, configuration, data, exploration, preprocessing, model, training, evaluation, visualisation, inference, export).
- One configuration cell near the top for paths, seeds, hyperparameters, batch sizes, epochs.
- One job per code cell.

- Read [references/kaggle-authoring.md](references/kaggle-authoring.md) before creating a Kaggle notebook or changing its hardware, multiprocessing, training, inference, evaluation, plots, logging, or export.

## Process

- `<doctor>` denotes [scripts/notebook_doctor.py](scripts/notebook_doctor.py), run with repo-local Python 3.11+ and `nbformat`.

1. Choose the path for the task:
   - **Small edit.** Locate the cell by ID or unique source. Preserve unrelated cells, outputs, settings, and metadata.
   - **Repair or merge.** Inspect the defect. Keep each input version, merge by cell identity and meaning, and rebuild with `nbformat`. Use `repair --backup` when needed.
   - **New or runtime refactor.** Follow the target's established notebook conventions and apply [Kaggle Structure](#kaggle-structure) for Kaggle. Use `export-code` only when it improves cross-cell review.
   - **Stuck run.** Use logs from the target runtime to locate the last stage that made progress. For Kaggle, follow [the diagnosis workflow](references/kaggle-authoring.md#diagnosing-a-run-that-looks-stuck). Fix the affected stage and shared causes.
2. Clear stale or oversized outputs when needed. Preserve report outputs and widget state unless requested otherwise. Use `clean --backup` and add `--drop-widgets` only for widget cleanup.
3. Verify changed notebooks with `validate`. Use `check-kaggle` for affected Kaggle runtime or authoring contracts. Use `diff` for cell identity and unchanged scope when needed.

## Notebook Tools

- Use `<doctor> inspect` to locate cells and review saved outputs. Use nbformat for structural edits and validation, and nbdime for a notebook-aware diff or a Git merge view when the existing workflow needs one. Review conflict resolution and cell identities with `<doctor> diff`. [nbformat API](https://nbformat.readthedocs.io/en/latest/api.html), [nbdime](https://nbdime.readthedocs.io/en/latest/).
- For an authorised Kaggle run, use the Kaggle CLI's `kernels status` to check execution and `kernels output` to retrieve logs and deliverables from the relevant run. Review the settings, logs, saved metrics, and output paths against the intended notebook. [Kaggle CLI notebook commands](https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels.md).

## Verification

- [ ] Record the `validate` result and check the requested cell, ID, metadata, and output changes.
- [ ] For affected Kaggle contracts, record the `check-kaggle` result and relevant budget, liveness, hardware, and output evidence.
- [ ] If runtime behaviour changed, record the target run and affected outputs or state that execution remains unverified.
