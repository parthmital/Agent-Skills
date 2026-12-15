# Notebook Repository Walkthrough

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
