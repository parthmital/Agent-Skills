#!/usr/bin/env python3
"""Inspect and Maintain Jupyter Notebooks Safely."""

from __future__ import annotations

import argparse
import ast
import difflib
import itertools
import json
import shutil
import sys
from collections import Counter
from pathlib import Path
from typing import Any

try:
    import nbformat
    from nbformat.corpus.words import generate_corpus_id
    from nbformat.validator import NotebookValidationError
except ImportError as exc:
    raise SystemExit(
        "Missing Dependency: Install nbformat in a Project-Local Virtual Environment, "
        "for Example `.venv/bin/python -m pip install nbformat`."
    ) from exc


PROCESS_POOLS = {
    "concurrent.futures.ProcessPoolExecutor",
    "concurrent.futures.process.ProcessPoolExecutor",
    "multiprocessing.Pool",
    "multiprocessing.pool.Pool",
    "torch.multiprocessing.Pool",
}


def load_notebook(path: Path) -> Any:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise SystemExit(f"Unable to Read {path}: {exc}") from exc
    cells = raw.get("cells", []) if isinstance(raw, dict) else None
    if not isinstance(cells, list):
        raise SystemExit(f"Invalid Notebook {path}: No List of Cells Found.")
    for index, cell in enumerate(cells):
        if not isinstance(cell, dict):
            raise SystemExit(
                f"Invalid Notebook {path}: Cell {index} Is Not a JSON Object. "
                "Restore It from Version Control or Remove It."
            )
    try:
        return nbformat.read(path, as_version=4)
    except Exception as exc:
        raise SystemExit(f"Unable to Read {path}: {exc}") from exc


def raw_cell_ids(path: Path) -> list[Any]:
    """Read cell IDs from disk, because nbformat.read silently repairs them."""
    with path.open(encoding="utf-8") as handle:
        return [cell.get("id") for cell in json.load(handle).get("cells", [])]


def backup_dir(path: Path) -> Path:
    """Use <repo>/.agent-local/backups when inside a Git repo, else the notebook folder."""
    for parent in path.resolve().parents:
        if (parent / ".git").exists():
            target = parent / ".agent-local" / "backups"
            target.mkdir(parents=True, exist_ok=True)
            return target
    return path.resolve().parent


def backup_file(path: Path) -> Path:
    folder = backup_dir(path)
    candidate = folder / (path.name + ".bak")
    index = 1
    while candidate.exists():
        candidate = folder / (path.name + f".bak.{index}")
        index += 1
    shutil.copy2(path, candidate)
    return candidate


def atomic_write(nb: Any, path: Path) -> None:
    """Validate, then write LF line endings on every OS (text mode would write CRLF on Windows)."""
    nbformat.validate(nb)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(nbformat.writes(nb) + "\n")
    tmp.replace(path)


def has_cell_ids(nb: Any) -> bool:
    """Cell IDs are part of the format from nbformat 4.5. Older notebooks have none."""
    return (nb.nbformat, nb.nbformat_minor) >= (4, 5)


def source_text(cell: Any) -> str:
    source = cell.get("source", "")
    return "".join(source) if isinstance(source, list) else str(source)


def inspect_notebook(path: Path) -> int:
    nb = load_notebook(path)
    ids = raw_cell_ids(path)
    counts = [
        cell.get("execution_count") for cell in nb.cells if cell.cell_type == "code"
    ]
    numeric_counts = [value for value in counts if isinstance(value, int)]
    output_bytes = 0
    error_outputs = 0
    code_cells = 0
    markdown_cells = 0
    warnings: list[str] = []

    for index, cell in enumerate(nb.cells):
        if cell.cell_type == "code":
            code_cells += 1
            for output in cell.get("outputs", []):
                output_bytes += len(
                    json.dumps(output, ensure_ascii=False).encode("utf-8")
                )
                if output.get("output_type") == "error":
                    error_outputs += 1
            src = source_text(cell)
            if any(
                token in src
                for token in ("globals()", "locals()", "exec(", "eval(", "%run ")
            ):
                warnings.append(f"Cell {index}: Dynamic or Hidden-State Construct")
        elif cell.cell_type == "markdown":
            markdown_cells += 1

    duplicates = sorted(value for value, n in Counter(ids).items() if value and n > 1)
    missing_ids = sum(value is None for value in ids) if has_cell_ids(nb) else 0
    non_monotonic = any(b <= a for a, b in itertools.pairwise(numeric_counts))

    print(f"File: {path}")
    print(f"Format: {nb.nbformat}.{nb.nbformat_minor}")
    print(f"Cells: {len(nb.cells)} Total, {code_cells} Code, {markdown_cells} Markdown")
    print(f"Kernel: {nb.metadata.get('kernelspec', {}).get('name', 'Unspecified')}")
    print(f"Outputs: {output_bytes / 1024:.1f} KiB, {error_outputs} Error Output(s)")
    print(f"Cell IDs: {missing_ids} Missing, {len(duplicates)} Duplicate Value(s)")
    print(
        f"Execution Counts: {'Non-Monotonic or Repeated' if non_monotonic else 'Monotonic or Empty'}"
    )
    if "widgets" in nb.metadata:
        print("Widget State: Present")
    if duplicates:
        warnings.append("Duplicate Cell IDs: " + ", ".join(duplicates))
    if missing_ids:
        warnings.append(f"{missing_ids} Missing Cell ID(s)")
    if non_monotonic:
        warnings.append("Execution Counts Suggest Out-of-Order Execution")
    if output_bytes > 5 * 1024 * 1024:
        warnings.append("Embedded Outputs Exceed 5 MiB")
    if warnings:
        print("Warnings:")
        for warning in warnings:
            print(f"  - {warning}")
        return 1
    print("Warnings: None Detected")
    return 0


def validate_notebook(path: Path) -> int:
    nb = load_notebook(path)
    try:
        nbformat.validate(nb)
    except NotebookValidationError as exc:
        print(f"INVALID: {path}\n{exc}", file=sys.stderr)
        return 1
    ids = raw_cell_ids(path)
    duplicates = [value for value, n in Counter(ids).items() if value and n > 1]
    if duplicates:
        print(f"INVALID: Duplicate Cell IDs: {duplicates}", file=sys.stderr)
        return 1
    print(f"VALID: {path}")
    return 0


def repair_notebook(path: Path, make_backup: bool) -> int:
    nb = load_notebook(path)
    if make_backup:
        print(f"Backup: {backup_file(path)}")
    nb = nbformat.convert(nb, 4)
    _, normalized = nbformat.validator.normalize(nb)
    nb = nbformat.from_dict(normalized)
    # Adding IDs to a 4.0-4.4 notebook is only valid once it declares format 4.5.
    nb.nbformat_minor = max(nb.nbformat_minor, 5)
    seen: set[str] = set()
    for cell in nb.cells:
        cell_id = cell.get("id")
        if not cell_id or cell_id in seen:
            cell["id"] = generate_corpus_id()
        seen.add(cell["id"])
    atomic_write(nb, path)
    print(f"Repaired: {path}")
    return validate_notebook(path)


def clean_notebook(path: Path, make_backup: bool, drop_widgets: bool) -> int:
    nb = load_notebook(path)
    if make_backup:
        print(f"Backup: {backup_file(path)}")
    changed = 0
    for cell in nb.cells:
        if cell.cell_type == "code":
            if cell.get("outputs"):
                cell["outputs"] = []
                changed += 1
            if cell.get("execution_count") is not None:
                cell["execution_count"] = None
                changed += 1
    if drop_widgets and "widgets" in nb.metadata:
        del nb.metadata["widgets"]
        changed += 1
    atomic_write(nb, path)
    print(f"Cleaned: {path} ({changed} Field Group(s) Changed)")
    return 0


def export_code(path: Path, output: Path) -> int:
    nb = load_notebook(path)
    chunks = []
    for index, cell in enumerate(nb.cells):
        if cell.cell_type != "code":
            continue
        cell_id = cell.get("id", "missing-id")
        source = source_text(cell)
        chunks.append(f"# %% [cell {index}, id={cell_id}]\n{source.rstrip()}\n")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(chunks), encoding="utf-8", newline="\n")
    print(f"Exported {len(chunks)} Code Cells to {output}")
    return 0


def mask_magics(source: str) -> str | None:
    """Replace IPython magics and shell escapes so the rest can be parsed as Python."""
    if source.lstrip().startswith("%%"):
        return None
    lines = []
    for line in source.splitlines():
        stripped = line.lstrip()
        if stripped.startswith(("!", "%")):
            lines.append(line[: len(line) - len(stripped)] + "pass")
        else:
            lines.append(line)
    return "\n".join(lines)


def cell_python(source: str) -> str | None:
    """Python source of a cell: the body of a `%%writefile *.py` cell, magics masked otherwise."""
    if source.lstrip().startswith("%%writefile"):
        header, _, body = source.lstrip().partition("\n")
        return body if header.rstrip().endswith(".py") else None
    return mask_magics(source)


def call_name(node: ast.Call) -> str | None:
    func = node.func
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return None


def imported_names(tree: ast.AST) -> dict[str, str]:
    """Local name -> the qualified name it stands for, so an unrelated `Pool` is not flagged."""
    names: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".")[0]
                names[alias.asname or root] = alias.name if alias.asname else root
        elif isinstance(node, ast.ImportFrom) and node.module:
            for alias in node.names:
                if alias.name == "*":
                    names.update(
                        (pool.rpartition(".")[2], pool)
                        for pool in PROCESS_POOLS
                        if pool.rpartition(".")[0] == node.module
                    )
                else:
                    names[alias.asname or alias.name] = f"{node.module}.{alias.name}"
        elif isinstance(node, ast.ClassDef | ast.FunctionDef):
            names[node.name] = node.name
    return names


def qualified_name(node: ast.expr, names: dict[str, str]) -> str | None:
    """Dotted name of a plain name or attribute chain, with its imports resolved."""
    if isinstance(node, ast.Name):
        return names.get(node.id)
    if isinstance(node, ast.Attribute):
        parent = qualified_name(node.value, names)
        return f"{parent}.{node.attr}" if parent else None
    return None


def fork_pool_lines(tree: ast.AST, names: dict[str, str]) -> list[int]:
    """Lines creating a process pool with the default (fork) start method on Linux."""
    lines = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = qualified_name(node.func, names)
        if name not in PROCESS_POOLS:
            continue
        # mp_context is the second positional parameter of ProcessPoolExecutor.
        has_context = name.endswith("ProcessPoolExecutor") and (
            len(node.args) > 1
            or any(keyword.arg == "mp_context" for keyword in node.keywords)
        )
        if not has_context:
            lines.append(node.lineno)
    return lines


def flushes_run_log(tree: ast.AST) -> bool:
    """True for `flush=True`, an explicit `.flush()`, or a logging handler on a stream.

    logging.StreamHandler flushes after every record, and basicConfig adds one unless it
    is given a filename.
    """
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = call_name(node)
        keywords = {keyword.arg: keyword.value for keyword in node.keywords}
        flush = keywords.get("flush")
        if isinstance(flush, ast.Constant) and flush.value is True:
            return True
        if name in {"flush", "StreamHandler"}:
            return True
        if name == "basicConfig" and "filename" not in keywords:
            return True
    return False


def silent_progress(tree: ast.AST) -> bool:
    """True when a cell shows progress only with tqdm, which a saved Kaggle run's log omits."""
    names = [call_name(node) for node in ast.walk(tree) if isinstance(node, ast.Call)]
    return any(name in {"tqdm", "trange"} for name in names) and not any(
        name in {"print", "log", "info", "warning", "write"} for name in names
    )


def check_kaggle(path: Path) -> int:
    """Static checks for the Kaggle notebook conventions. Nothing is executed."""
    nb = load_notebook(path)
    cells = nb.cells
    problems: list[str] = []
    kernel_names: dict[str, str] = {}  # imports carry over between kernel cells
    flushed = False
    if not cells or cells[0].cell_type != "markdown":
        problems.append("First Cell Is Not a Markdown Overview")
    code_indices = [i for i, cell in enumerate(cells) if cell.cell_type == "code"]
    for index in code_indices:
        previous = cells[index - 1] if index > 0 else None
        if (
            previous is None
            or previous.cell_type != "markdown"
            or not source_text(previous).strip()
        ):
            problems.append(
                f"Cell {index}: Code Cell Without an Explanatory Markdown Cell Before It"
            )
        source = source_text(cells[index])
        python = cell_python(source)
        if python is None:
            continue
        try:
            tree = ast.parse(python)
        except SyntaxError as exc:
            problems.append(
                f"Cell {index}: Syntax Error on Line {exc.lineno}: {exc.msg}"
            )
            continue
        flushed = flushed or flushes_run_log(tree)
        is_kernel_cell = not source.lstrip().startswith("%%")
        names = imported_names(tree)
        if is_kernel_cell:
            kernel_names.update(names)
            names = kernel_names
        for line in fork_pool_lines(tree, names):
            problems.append(
                f"Cell {index} Line {line}: Process Pool Without a Spawn Context "
                "(Forking a Kernel with CUDA or Threads Can Deadlock Silently)"
            )
        if is_kernel_cell and silent_progress(tree):
            problems.append(
                f"Cell {index}: Progress Shown Only by tqdm, Which a Saved Kaggle Run's "
                "Log Does Not Show. Log Progress Lines Too"
            )
    all_code = "\n".join(source_text(cells[i]) for i in code_indices)
    if not flushed:
        problems.append(
            "Nothing Flushes the Run Log, So It May Lag or Stay Empty. Use "
            "print(..., flush=True), sys.stdout.flush(), or a Logging StreamHandler"
        )
    if "/kaggle/working" not in all_code:
        problems.append("Nothing References /kaggle/working as the Output Location")
    for marker in ("C:\\", "/Users/", "/home/"):
        if marker in all_code:
            problems.append(f"Machine-Specific Path Found: {marker}")
    last_code = source_text(cells[code_indices[-1]]) if code_indices else ""
    if not any(token in last_code for token in ("zipfile", "make_archive")):
        problems.append("Final Code Cell Does Not Create the Output Zip")
    if "FileLink" not in last_code:
        problems.append("Final Code Cell Does Not Display a FileLink Download Link")
    if problems:
        print(f"KAGGLE CHECK FAILED: {path}")
        for problem in problems:
            print(f"  - {problem}")
        return 1
    print(f"KAGGLE CHECK PASSED: {path}")
    return 0


def semantic_lines(path: Path) -> list[str]:
    nb = load_notebook(path)
    lines: list[str] = []
    for index, cell in enumerate(nb.cells):
        cell_id = cell.get("id", "missing-id")
        lines.append(f"@@ cell {index} id={cell_id} type={cell.cell_type} @@\n")
        source = source_text(cell)
        lines.extend(line + "\n" for line in source.splitlines())
        if cell.cell_type == "code":
            lines.append(
                f"[outputs={len(cell.get('outputs', []))}, execution_count={cell.get('execution_count')}]\n"
            )
    return lines


def diff_notebooks(before: Path, after: Path) -> int:
    diff = difflib.unified_diff(
        semantic_lines(before),
        semantic_lines(after),
        fromfile=str(before),
        tofile=str(after),
    )
    text = "".join(diff)
    print(text or "No Semantic Differences.")
    return 1 if text else 0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    for command in ("inspect", "validate"):
        p = sub.add_parser(command)
        p.add_argument("notebook", type=Path)

    p = sub.add_parser("repair")
    p.add_argument("notebook", type=Path)
    p.add_argument("--backup", action="store_true")

    p = sub.add_parser("clean")
    p.add_argument("notebook", type=Path)
    p.add_argument("--backup", action="store_true")
    p.add_argument("--drop-widgets", action="store_true")

    p = sub.add_parser("export-code")
    p.add_argument("notebook", type=Path)
    p.add_argument("--output", type=Path, required=True)

    p = sub.add_parser("check-kaggle")
    p.add_argument("notebook", type=Path)

    p = sub.add_parser("diff")
    p.add_argument("before", type=Path)
    p.add_argument("after", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.command == "inspect":
        return inspect_notebook(args.notebook)
    if args.command == "validate":
        return validate_notebook(args.notebook)
    if args.command == "repair":
        return repair_notebook(args.notebook, args.backup)
    if args.command == "clean":
        return clean_notebook(args.notebook, args.backup, args.drop_widgets)
    if args.command == "export-code":
        return export_code(args.notebook, args.output)
    if args.command == "check-kaggle":
        return check_kaggle(args.notebook)
    if args.command == "diff":
        return diff_notebooks(args.before, args.after)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
