import ast
import json

import pytest

EXECUTOR = "from concurrent.futures import ProcessPoolExecutor\n"
KAGGLE_OK = [
    ("markdown", "# Overview"),
    ("markdown", "Setup"),
    ("code", 'from tqdm.auto import tqdm\nprint("start", flush=True)\n!pip list'),
    ("markdown", "Zip outputs"),
    (
        "code",
        'import zipfile\nfrom IPython.display import FileLink\nWORK = "/kaggle/working"\n'
        'FileLink("outputs.zip")',
    ),
]


def write_notebook(path, cells, minor=4, ids=None):
    raw = []
    for index, (kind, source) in enumerate(cells):
        cell = {"cell_type": kind, "metadata": {}, "source": source}
        if kind == "code":
            cell.update(outputs=[], execution_count=index + 1)
        if ids is not None:
            cell["id"] = ids[index]
        raw.append(cell)
    notebook = {"cells": raw, "metadata": {}, "nbformat": 4, "nbformat_minor": minor}
    path.write_bytes(json.dumps(notebook).encode())
    return path


def test_repair_upgrades_old_notebook_and_adds_ids(notebook_doctor, tmp_path):
    path = write_notebook(tmp_path / "old.ipynb", KAGGLE_OK, minor=4)
    assert notebook_doctor.repair_notebook(path, make_backup=False) == 0
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["nbformat_minor"] >= 5
    ids = [cell["id"] for cell in saved["cells"]]
    assert all(ids)
    assert len(set(ids)) == len(ids)


# The fixture duplicates IDs on purpose, so nbformat warns while validating it.
@pytest.mark.filterwarnings("ignore:Non-unique cell id")
def test_repair_replaces_duplicate_ids(notebook_doctor, tmp_path):
    cells = KAGGLE_OK[:2]
    path = write_notebook(tmp_path / "dup.ipynb", cells, minor=5, ids=["a", "a"])
    assert notebook_doctor.repair_notebook(path, make_backup=False) == 0
    assert notebook_doctor.validate_notebook(path) == 0


def test_writes_use_lf(notebook_doctor, tmp_path):
    path = write_notebook(tmp_path / "nb.ipynb", KAGGLE_OK)
    notebook_doctor.clean_notebook(path, make_backup=False, drop_widgets=False)
    assert b"\r\n" not in path.read_bytes()
    out = tmp_path / "cells.py"
    notebook_doctor.export_code(path, out)
    assert b"\r\n" not in out.read_bytes()


def test_clean_clears_outputs_and_counts(notebook_doctor, tmp_path):
    path = write_notebook(tmp_path / "nb.ipynb", KAGGLE_OK)
    notebook_doctor.clean_notebook(path, make_backup=False, drop_widgets=False)
    saved = json.loads(path.read_text(encoding="utf-8"))
    code = [cell for cell in saved["cells"] if cell["cell_type"] == "code"]
    assert all(cell["execution_count"] is None for cell in code)


def test_inspect_does_not_require_ids_before_4_5(notebook_doctor, tmp_path, capsys):
    path = write_notebook(tmp_path / "old.ipynb", KAGGLE_OK, minor=4)
    assert notebook_doctor.inspect_notebook(path) == 0
    assert "0 Missing" in capsys.readouterr().out


def test_backup_goes_to_agent_local_inside_git_repo(notebook_doctor, tmp_path):
    (tmp_path / ".git").mkdir()
    path = write_notebook(tmp_path / "nb.ipynb", KAGGLE_OK)
    first, second = notebook_doctor.backup_file(path), notebook_doctor.backup_file(path)
    assert first.parent == tmp_path / ".agent-local" / "backups"
    assert first.name == "nb.ipynb.bak"
    assert second.name == "nb.ipynb.bak.1"


def test_check_kaggle_passes_conforming_notebook(notebook_doctor, tmp_path):
    path = write_notebook(tmp_path / "ok.ipynb", KAGGLE_OK)
    assert notebook_doctor.check_kaggle(path) == 0


def test_check_kaggle_reports_missing_markdown_and_zip(
    notebook_doctor, tmp_path, capsys
):
    path = write_notebook(tmp_path / "bad.ipynb", [("code", "x = 1")])
    assert notebook_doctor.check_kaggle(path) == 1
    out = capsys.readouterr().out
    assert "First Cell Is Not a Markdown Overview" in out
    assert "Does Not Create the Output Zip" in out


@pytest.mark.parametrize(
    ("source", "flagged"),
    [
        ("from multiprocessing import Pool\nPool(4)", True),
        ("import multiprocessing\nmultiprocessing.Pool(4)", True),
        ("import multiprocessing as mp\nmp.Pool(4)", True),
        ("import multiprocessing.pool\nmultiprocessing.pool.Pool(4)", True),
        ("from multiprocessing.pool import Pool as P\nP(4)", True),
        ("from multiprocessing import *\nPool(4)", True),
        ("import torch.multiprocessing as mp\nmp.Pool(4)", True),
        (EXECUTOR + "ProcessPoolExecutor(4)", True),
        ("from concurrent.futures import ProcessPoolExecutor as E\nE(4)", True),
        ("import concurrent.futures as cf\ncf.ProcessPoolExecutor(4)", True),
        (EXECUTOR + "ProcessPoolExecutor(4, mp_context=ctx)", False),
        (EXECUTOR + "ProcessPoolExecutor(4, ctx)", False),
        ('import multiprocessing as mp\nmp.get_context("spawn").Pool(4)', False),
        ("from psycopg_pool import Pool\nPool(4)", False),
        ("class Pool:\n    pass\nPool()", False),
        ("import asyncpg\nasyncpg.Pool(4)", False),
    ],
)
def test_fork_pool_detection(notebook_doctor, source, flagged):
    tree = ast.parse(source)
    names = notebook_doctor.imported_names(tree)
    assert bool(notebook_doctor.fork_pool_lines(tree, names)) is flagged


@pytest.mark.parametrize(
    ("source", "silent"),
    [
        ("for x in tqdm(items):\n    pass", True),
        ("for x in tqdm(items):\n    log(x)", False),
        ("for x in items:\n    pass", False),
    ],
)
def test_silent_progress(notebook_doctor, source, silent):
    assert notebook_doctor.silent_progress(ast.parse(source)) is silent


def test_cell_python_masks_magics(notebook_doctor):
    assert (
        notebook_doctor.cell_python("!pip install x\n%time y = 1\nz = 2")
        == "pass\npass\nz = 2"
    )
    assert notebook_doctor.cell_python("%%writefile lib.py\ndef f():\n    pass") == (
        "def f():\n    pass"
    )
    assert notebook_doctor.cell_python("%%writefile notes.txt\nhello") is None
    assert notebook_doctor.cell_python("%%bash\nls") is None


# The fixture omits an ID on purpose so inspect_notebook flags it on a 4.5 notebook.
@pytest.mark.filterwarnings("ignore:Cell is missing an id field")
def test_inspect_flags_non_monotonic_counts_errors_hidden_state_and_missing_ids(
    notebook_doctor, tmp_path, capsys
):
    cells = [
        ("markdown", "# Title"),
        ("code", "globals()['x'] = 1"),
        ("code", "y = 2"),
    ]
    path = write_notebook(tmp_path / "bad.ipynb", cells, minor=5, ids=["a", "b", "c"])
    data = json.loads(path.read_text(encoding="utf-8"))
    del data["cells"][1]["id"]
    data["cells"][1]["execution_count"] = 3
    data["cells"][2]["execution_count"] = 1
    data["cells"][2]["outputs"] = [
        {
            "output_type": "error",
            "ename": "ValueError",
            "evalue": "boom",
            "traceback": [],
        }
    ]
    path.write_bytes(json.dumps(data).encode())

    assert notebook_doctor.inspect_notebook(path) == 1
    out = capsys.readouterr().out
    assert "1 Error Output(s)" in out
    assert "1 Missing Cell ID(s)" in out
    assert "Out-of-Order Execution" in out
    assert "Dynamic or Hidden-State Construct" in out


@pytest.mark.filterwarnings("ignore:Non-unique cell id")
def test_validate_rejects_duplicate_ids_and_invalid_schema(notebook_doctor, tmp_path):
    dup = write_notebook(tmp_path / "dup.ipynb", KAGGLE_OK[:2], minor=5, ids=["x", "x"])
    assert notebook_doctor.validate_notebook(dup) == 1

    bad = write_notebook(tmp_path / "invalid.ipynb", KAGGLE_OK[:1], minor=5, ids=["x"])
    raw = json.loads(bad.read_text(encoding="utf-8"))
    raw["cells"][0]["cell_type"] = "not_a_type"
    bad.write_bytes(json.dumps(raw).encode())
    assert notebook_doctor.validate_notebook(bad) == 1


def test_clean_drop_widgets_removes_widget_metadata_and_keeps_ids(
    notebook_doctor, tmp_path
):
    path = write_notebook(
        tmp_path / "w.ipynb", KAGGLE_OK, minor=5, ids=["a", "b", "c", "d", "e"]
    )
    raw = json.loads(path.read_text(encoding="utf-8"))
    raw["metadata"]["widgets"] = {"state": {}}
    raw["cells"][2]["outputs"] = [
        {"output_type": "stream", "name": "stdout", "text": "hi\n"}
    ]
    path.write_bytes(json.dumps(raw).encode())

    assert (
        notebook_doctor.clean_notebook(path, make_backup=False, drop_widgets=True) == 0
    )
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert "widgets" not in saved["metadata"]
    assert [c["id"] for c in saved["cells"]] == ["a", "b", "c", "d", "e"]
    assert saved["cells"][2]["outputs"] == []


@pytest.mark.filterwarnings("ignore:Non-unique cell id")
def test_repair_preserves_valid_ids_and_writes_backup(notebook_doctor, tmp_path):
    (tmp_path / ".git").mkdir()
    path = write_notebook(
        tmp_path / "part.ipynb", KAGGLE_OK[:3], minor=5, ids=["keep-1", "dup", "dup"]
    )
    assert notebook_doctor.repair_notebook(path, make_backup=True) == 0
    saved = json.loads(path.read_text(encoding="utf-8"))
    ids = [c["id"] for c in saved["cells"]]
    assert ids[0] == "keep-1"
    assert len(set(ids)) == 3
    assert (tmp_path / ".agent-local" / "backups" / "part.ipynb.bak").exists()


def test_check_kaggle_catches_syntax_fork_pool_silent_tqdm_and_machine_paths(
    notebook_doctor, tmp_path, capsys
):
    cells = [
        ("markdown", "# Overview"),
        ("markdown", "Broken syntax"),
        ("code", "def broken(:\n    pass"),
        ("markdown", "Import in one cell, pool in the next"),
        ("code", "from multiprocessing import Pool"),
        ("markdown", "Pool"),
        ("code", "Pool(2)"),
        ("markdown", "Fork pool in %%writefile module"),
        (
            "code",
            "%%writefile worker.py\nimport multiprocessing\nmultiprocessing.Pool(2)",
        ),
        ("markdown", "Silent tqdm and machine path"),
        (
            "code",
            "from tqdm import tqdm\npath = 'C:\\\\data'\nfor x in tqdm([1]):\n    pass",
        ),
    ]
    path = write_notebook(
        tmp_path / "fails.ipynb",
        cells,
        minor=5,
        ids=[f"c{i}" for i in range(len(cells))],
    )
    assert notebook_doctor.check_kaggle(path) == 1
    out = capsys.readouterr().out
    for expected in [
        "Syntax Error on Line 1",
        "Cell 6 Line 1: Process Pool Without a Spawn Context",
        "Cell 8 Line 2: Process Pool Without a Spawn Context",
        "Progress Shown Only by tqdm",
        "Nothing Flushes the Run Log",
        "Nothing References /kaggle/working",
        "Machine-Specific Path Found: C:\\",
        "Does Not Create the Output Zip",
        "Does Not Display a FileLink Download Link",
    ]:
        assert expected in out


def test_diff_reports_changes(notebook_doctor, tmp_path, capsys):
    before = write_notebook(tmp_path / "a.ipynb", KAGGLE_OK)
    changed = [*KAGGLE_OK[:-1], ("code", "print('changed')")]
    after = write_notebook(tmp_path / "b.ipynb", changed)
    assert notebook_doctor.diff_notebooks(before, before) == 0
    assert notebook_doctor.diff_notebooks(before, after) == 1
    assert "changed" in capsys.readouterr().out


@pytest.mark.parametrize("bad_cell", ["just text", None])
@pytest.mark.parametrize("command", ["inspect_notebook", "validate_notebook"])
def test_non_object_cells_are_reported_not_crashed_on(
    notebook_doctor, tmp_path, bad_cell, command
):
    path = write_notebook(tmp_path / "bad.ipynb", KAGGLE_OK[:1])
    raw = json.loads(path.read_text(encoding="utf-8"))
    raw["cells"].append(bad_cell)
    path.write_bytes(json.dumps(raw).encode())
    with pytest.raises(SystemExit, match="Cell 1 Is Not a JSON Object"):
        getattr(notebook_doctor, command)(path)


def test_repair_refuses_non_object_cells_and_leaves_the_file_alone(
    notebook_doctor, tmp_path
):
    path = write_notebook(tmp_path / "bad.ipynb", KAGGLE_OK[:1])
    raw = json.loads(path.read_text(encoding="utf-8"))
    raw["cells"].append("just text")
    path.write_bytes(json.dumps(raw).encode())
    before = path.read_bytes()
    with pytest.raises(SystemExit, match="Cell 1 Is Not a JSON Object"):
        notebook_doctor.repair_notebook(path, make_backup=False)
    assert path.read_bytes() == before


@pytest.mark.parametrize(
    ("source", "flushes"),
    [
        ('print("x", flush=True)', True),
        ('import sys\nprint("x")\nsys.stdout.flush()', True),
        ("import logging\nlogging.basicConfig(level=logging.INFO)", True),
        ("import logging\nlogging.StreamHandler()", True),
        ("from functools import partial\nprint = partial(print, flush=True)", True),
        ('import logging\nlogging.basicConfig(filename="run.log")', False),
        ('print("x", flush=False)', False),
        ('print("flush=True")', False),
    ],
)
def test_kaggle_log_flushing_forms(notebook_doctor, tmp_path, capsys, source, flushes):
    cells = [*KAGGLE_OK[:2], ("code", source), *KAGGLE_OK[3:]]
    path = write_notebook(tmp_path / "log.ipynb", cells)
    assert notebook_doctor.check_kaggle(path) == (0 if flushes else 1)
    assert ("Nothing Flushes the Run Log" in capsys.readouterr().out) is not flushes


@pytest.mark.parametrize(
    ("arguments", "expected"),
    [
        (["inspect", "{nb}"], "Kernel: Unspecified"),
        (["validate", "{nb}"], "VALID"),
        (["check-kaggle", "{nb}"], "KAGGLE CHECK PASSED"),
        (["repair", "{nb}", "--backup"], "Backup:"),
        (["clean", "{nb}", "--drop-widgets"], "Cleaned:"),
        (["export-code", "{nb}", "--output", "{out}"], "Exported 2 Code Cells"),
        (["diff", "{nb}", "{nb}"], "No Semantic Differences."),
    ],
)
def test_every_subcommand_runs_from_the_command_line(
    notebook_doctor, tmp_path, monkeypatch, capsys, arguments, expected
):
    path = write_notebook(tmp_path / "nb.ipynb", KAGGLE_OK)
    filled = [a.format(nb=path, out=tmp_path / "cells.py") for a in arguments]
    monkeypatch.setattr("sys.argv", ["notebook_doctor.py", *filled])
    assert notebook_doctor.main() == 0
    assert expected in capsys.readouterr().out
