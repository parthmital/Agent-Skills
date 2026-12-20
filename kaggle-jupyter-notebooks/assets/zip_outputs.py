"""Paste into the final Kaggle cell after the progress helpers to archive outputs."""

import os
import shutil
import zipfile
from pathlib import Path
from typing import TYPE_CHECKING

from IPython.display import FileLink, display

if TYPE_CHECKING:
    from log_progress import log, progress

WORK = Path("/kaggle/working")
ZIP_PATH = WORK / "outputs.zip"
EXCLUDE_PARTS = {"__pycache__", ".cache", ".ipynb_checkpoints", "cache", "tmp", "wandb"}
STORED_SUFFIXES = {
    ".zip",
    ".png",
    ".jpg",
    ".jpeg",
    ".pt",
    ".pth",
    ".bin",
    ".safetensors",
    ".gz",
    ".npz",
}

files = [
    path
    for path in WORK.rglob("*")
    if path.is_file()
    and path != ZIP_PATH
    and not EXCLUDE_PARTS.intersection(path.relative_to(WORK).parts)
]
total_bytes = sum(path.stat().st_size for path in files)
free_bytes = shutil.disk_usage(WORK).free
assert free_bytes > total_bytes * 1.05, (
    f"Not enough disk space to zip {total_bytes / 1e9:.2f} GB "
    f"with {free_bytes / 1e9:.2f} GB free."
)

with zipfile.ZipFile(ZIP_PATH, "w", allowZip64=True) as archive:
    for path in progress(files, "Zipping outputs"):
        method = (
            zipfile.ZIP_STORED
            if path.suffix.lower() in STORED_SUFFIXES
            else zipfile.ZIP_DEFLATED
        )
        archive.write(path, path.relative_to(WORK), compress_type=method)

log(f"Zipped {len(files)} files ({total_bytes / 1e9:.2f} GB) into {ZIP_PATH}")
display(FileLink(os.path.relpath(ZIP_PATH)))
