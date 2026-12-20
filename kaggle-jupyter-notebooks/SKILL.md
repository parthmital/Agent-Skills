---
name: kaggle-jupyter-notebooks
description: Creates, edits, validates, repairs, diffs, and merges notebooks. Use for .ipynb changes, notebook outputs or metadata, and notebook runs, hangs, logging, or resource budgets in Kaggle, Jupyter, or Colab.
---

# Kaggle Jupyter Notebooks

## Process

1. Identify the target from the request or notebook. Apply the Kaggle sections below only to Kaggle workloads.
   - Default new Kaggle GPU workloads to T4 x2 when no accelerator is specified.
   - Work locally on structure and source only. Never run kernels, training, `nbconvert --execute` or install notebook runtime dependencies locally.
2. Run [scripts/notebook_doctor.py](scripts/notebook_doctor.py) with repo-local Python 3.11+ and `nbformat`.
   - Use `inspect` for cells and saved outputs, `export-code` for cross-cell review.
   - Unless clean in Git, back up before mutation (`--backup` uses `.agent-local/backups/`).
3. Edit by ID or unique source with [nbformat](https://nbformat.readthedocs.io/en/latest/api.html) or the doctor. Never replace raw JSON text.
   - Preserve unrelated IDs, order, types, attachments, metadata, counts and outputs.
   - For matching downloaded Kaggle sources, restore committed IDs by position.
   - For repairs or merges, retain each input, inspect defects and use `repair --backup` or [nbdime](https://nbdime.readthedocs.io/en/latest/).
   - Resolve by identity and meaning. Rebuild with nbformat.
   - Clear stale or oversized outputs as needed with `clean --backup`. Preserve report outputs and widgets unless requested (`--drop-widgets`).
4. Run `validate` on changed notebooks, `diff` for identity or scope checks and `check-kaggle` for affected Kaggle contracts.
5. Verify runtime changes on the target. For Kaggle, run top to bottom in a fresh session when authorised.
   - Use [Kaggle CLI](https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels.md) `kernels status` and `kernels output`. Check settings, logs, paths, metrics and deliverables.
   - Claim execution, throughput or results only from target evidence.

## Kaggle Structure

- Open with goal, data, approach, model, accelerator, attached inputs, Internet requirements, estimated runtime versus limit and output layout.
- Number sections from setup through configuration, exploration, preprocessing, training, evaluation, plots, inference and export.
- Give each code cell one job. Precede it with Markdown explaining purpose, choices and expected output. Update both together.
- Centralise paths, seeds, hyperparameters, batch sizes and epochs near the top. Seed splits.
- Keep notebooks self-contained. Supply missing modules via utility scripts or datasets. Read `/kaggle/input/` and write only under `/kaggle/working/`.
- Embed the two Python templates below in their cells. Never depend on the installed skill directory at runtime.

## Runtime Budget

1. Verify session limits and weekly quota for the accelerator. Historical estimates are 12 hours for CPU/GPU and 9 for TPU.
   - List required stages, models, folds and outputs. Estimate from logs or data size and throughput, then multiply by 1.3.
   - Subtract the larger of 45 minutes or 10% from the session limit for setup and variance.
2. If required work exceeds budget, split independent models, seeds, folds, experiments or shards before coding. Preserve scope.
   - Name in order (`<project>-01-<part>.ipynb`). Explain dependencies and report individual and total GPU hours against quota.
   - Each saved run starts from original inputs, completes evaluation and exports independently. Attach finished outputs before ensemble or inference runs.
   - Never rely on manual uploads mid-run or resuming unfinished sessions. Use checkpoints within the run.
3. Set `RUN_START = time.time()` before installs. After batch probing, time representative steps using `time.perf_counter()` and synchronised accelerator boundaries.
   - Log step and epoch timings. Reserve 1.5 times measured validation time for evaluation, inference, plots and archiving, increasing for known costs.
   - Plan `min(max_useful, floor((budget - elapsed - reserve) / unit_seconds))` units. Log the plan and finish estimate before configuring cosine or OneCycle schedules.
4. Before each unit, check elapsed time plus unit time and reserve against budget.
   - When exhausted, log why, evaluate the best checkpoint and finish exports. Report any missed requirement.
   - Schedule required units first. Only add requested, useful work supported by timings and validation.
   - Consider extra folds, seeds, larger models or inputs, timed Optuna trials, augmentation or full refits. Respect early stopping.

## Hardware and Throughput

- After imports, report CPU count, RAM available and total, working disk space, GPU count, names and VRAM via `nvidia-smi`.
- Confirm device access through the framework inside workers when needed. Require two GPUs only for explicit dual-GPU workloads.
- Benchmark before changing parallelism. For PyTorch DDP or Hugging Face, use one process per GPU.
  - Write an importable script with `%%writefile` and run `!torchrun --nproc_per_node=2 train.py`.
  - Use `accelerate.notebook_launcher(train_fn, num_processes=2)` only before any CUDA initialisation. Keep DataParallel as fallback.
  - Use Keras MirroredStrategy or supported GPU modes for XGBoost, LightGBM, CatBoost and cuML.
  - Distribute independent single-device models, folds, seeds, inference or embedding shards across available GPUs.
- Probe per-device batches, catch OOM and leave about 10% headroom. Accumulate gradients for effective batch size.
- On T4 use fp16 autocast with gradient scaling. Avoid bf16. Log peak allocation after initial steps and each epoch.
- Split CPU workers across ranks. Reuse loaders across epochs with pinned memory, persistent workers and tuned prefetch when multiprocessing.
- Parallelise CPU decoding and feature work. Back logged RAM caches with disk. Move expensive augmentation to GPU when CPU-bound.
- Consider CNN `channels_last`, cuDNN benchmarking for fixed shapes without bitwise reproducibility requirements and compilation only for net session gains.
- Investigate limiting idle devices with bounded [PyTorch profiling](https://docs.pytorch.org/docs/stable/profiler.html). Compare operator time, activity and memory on matched workloads.
- **Post-training OOM with reserved memory.** Set `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` before importing torch in every process. Spread models across devices.
  - Outside the exception handler collect garbage, clear unused CUDA cache and retry once. Warn and record skipped items as failures.
  - For Grad-CAM freeze weights, return `output.detach().requires_grad_()` from the hook and use `torch.autograd.grad(target, leaf)`.
  - Compare against full backward maps on CPU within the target runtime.

## Progress and Stall Recovery

- Embed [assets/log_progress.py](assets/log_progress.py) in configuration. Keep timestamped, flushed stdout and `logs/notebook.log`. Log stage boundaries, duration and counts.
- Wrap slow loops in `progress` for interactive tqdm, decile logs and ETA. Put it first in equal-length `zip` calls.
- Wrap blocking downloads, builds, installs, reads and fits in `heartbeat`. Aim for two-minute updates. Supply changing status for stalled thread dumps.
- Log loss, main metric, learning rate, throughput, duration and per-device utilisation and memory each epoch. Refresh curves inline.
- Use Keras `verbose=2` or Trainer `disable_tqdm=True` with `logging_steps`. Keep redirected logs plain. Rank zero summarises all ranks.
- Use importable workers with `multiprocessing.get_context("spawn")` in pools or joblib loky. Prefer ProcessPoolExecutor to surface killed workers.
- Keep CUDA, torch and thread-pool calls out of CPU workers. Avoid forking after threads or CUDA start.
- Bound futures, joins, process waits, polling and distributed collectives with timeouts. All ranks must reach every collective, including during evaluation.
- Enable [faulthandler](https://docs.python.org/3/library/faulthandler.html) per worker. Re-arm repeating stack dumps after steps and cancel on exit.
- Poll subprocesses each cycle. Relay complete log lines from binary offsets, retaining partial lines. Report worker job, step, loss and memory every five minutes.
- Warn with log tails after prolonged inactivity. On nonzero exit stop peers and raise with the last 40 lines.
- For hangs, locate the last logged cell and silent stretch. Compare past durations and diff the last successful run.
- Check stacks, dead workers, forked locks, skipped collectives, OOM, prompts and pip resolution. Fix shared causes and instrument silent stages.
- Distinguish inference from confirmed causes. Explain when to stop and restart the affected session.

## Evaluation and Export

- Save splits, features, checkpoints in `weights/`, fold outputs in `predictions/`, and JSON or CSV results in `metrics/`. Include `submission.csv` for competitions.
- Track train and validation metrics per epoch and fold, cross-validation mean and standard deviation, and applicable competition metrics.
- For classification report accuracy, per-class and averaged precision, recall and F1, confusion matrix, ROC and PR curves.
- For regression report RMSE, MAE, R2, residuals and predicted versus actual. Use standard metrics for other tasks.
- Show loss, metrics, learning rate, distributions and error analysis inline as relevant. Save PNGs in `plots/`. Summarise results and resource use.
- Guard each post-training metric, plot and export stage. Log tracebacks, record failures in the manifest and continue to archive available results.
- Explain the saved run's Output tab. End with [assets/zip_outputs.py](assets/zip_outputs.py) to check space, archive relative paths and display a download link.
- Budget roughly twice the output size. Exclude caches and the archive itself. Store already compressed files without recompression.

## Verification

- [ ] Record the `validate` result and check the requested cell, ID, metadata, and output changes.
- [ ] For affected Kaggle contracts, record the `check-kaggle` result and relevant budget, liveness, hardware, and output evidence.
- [ ] If runtime behaviour changed, record the target run and affected outputs or state that execution remains unverified.
