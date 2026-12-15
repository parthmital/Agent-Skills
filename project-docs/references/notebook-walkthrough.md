# Notebook Repository Walkthrough

- Use for a requested walkthrough or affected notebook documentation.

- Read the cells and saved results needed for the scope. Reuse current metrics. Verify all cells and outputs only for a full walkthrough. Do not execute locally.
- One subsection per notebook, in execution order.
- Per code cell or small group doing one job: what, why, key parameters, and what it produced, quoting exact printed or saved results (shapes, class counts, hyperparameters, per-epoch or per-fold scores, final values).
- Results section: relevant metrics in tables of metric, value, split or fold, and source, including per-class, per-fold, and per-epoch values.
- Embed relevant output images with a relative path (spaces as `%20`) beside the cell or result that produced it, with a caption on what it shows. Unattached images go in results.
- Describe prediction and submission files (contents, shape, columns). List weights and checkpoints with size and purpose, not embedded.
- Interpret only as far as the numbers go. If a notebook has no saved outputs, say so.
