import ast
import json
from pathlib import Path

import pytest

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


def test_bundled_cells_form_a_valid_kaggle_notebook(notebook_doctor, tmp_path):
    assets = Path(notebook_doctor.__file__).parents[1] / "assets"
    cells = [
        ("markdown", "# Overview"),
        ("markdown", "Configure progress logging."),
        ("code", (assets / "log_progress.py").read_text(encoding="utf-8")),
        ("markdown", "Archive outputs for download."),
        ("code", (assets / "zip_outputs.py").read_text(encoding="utf-8")),
    ]
    path = write_notebook(tmp_path / "templates.ipynb", cells)
    assert notebook_doctor.validate_notebook(path) == 0
    assert notebook_doctor.check_kaggle(path) == 0


def test_repair_upgrades_old_notebook_and_adds_ids(notebook_doctor, tmp_path):
    path = write_notebook(tmp_path / "old.ipynb", KAGGLE_OK, minor=4)
    assert notebook_doctor.repair_notebook(path, make_backup=False) == 0
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["nbformat_minor"] >= 5
    ids = [cell["id"] for cell in saved["cells"]]
    assert all(ids) and len(set(ids)) == len(ids)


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
    assert "0 missing" in capsys.readouterr().out


def test_backup_goes_to_agent_local_inside_git_repo(notebook_doctor, tmp_path):
    (tmp_path / ".git").mkdir()
    path = write_notebook(tmp_path / "nb.ipynb", KAGGLE_OK)
    first, second = notebook_doctor.backup_file(path), notebook_doctor.backup_file(path)
    assert first.parent == tmp_path / ".agent-local" / "backups"
    assert first.name == "nb.ipynb.bak" and second.name == "nb.ipynb.bak.1"


def test_check_kaggle_passes_conforming_notebook(notebook_doctor, tmp_path):
    path = write_notebook(tmp_path / "ok.ipynb", KAGGLE_OK)
    assert notebook_doctor.check_kaggle(path) == 0


def test_check_kaggle_reports_missing_markdown_and_zip(
    notebook_doctor, tmp_path, capsys
):
    path = write_notebook(tmp_path / "bad.ipynb", [("code", "x = 1")])
    assert notebook_doctor.check_kaggle(path) == 1
    out = capsys.readouterr().out
    assert "First cell is not a markdown overview" in out
    assert "does not create the output zip" in out


@pytest.mark.parametrize(
    ("source", "flagged"),
    [
        ("from multiprocessing import Pool\nPool(4)", True),
        ("import multiprocessing\nmultiprocessing.Pool(4)", True),
        ("ProcessPoolExecutor(4)", True),
        ("ProcessPoolExecutor(4, mp_context=ctx)", False),
        ("ProcessPoolExecutor(4, ctx)", False),
        ('get_context("spawn").Pool(4)', False),
    ],
)
def test_fork_pool_detection(notebook_doctor, source, flagged):
    assert bool(notebook_doctor.fork_pool_lines(ast.parse(source))) is flagged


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
    assert "1 error output(s)" in out
    assert "1 missing cell ID(s)" in out
    assert "out-of-order execution" in out
    assert "dynamic or hidden-state construct" in out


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
        "syntax error on line 1",
        "process pool without a spawn context",
        "progress shown only by tqdm",
        "Nothing prints with flush=True",
        "Nothing references /kaggle/working",
        "Machine-specific path found: C:\\",
        "does not create the output zip",
        "does not display a FileLink download link",
    ]:
        assert expected in out


def test_diff_reports_changes(notebook_doctor, tmp_path, capsys):
    before = write_notebook(tmp_path / "a.ipynb", KAGGLE_OK)
    changed = [*KAGGLE_OK[:-1], ("code", "print('changed')")]
    after = write_notebook(tmp_path / "b.ipynb", changed)
    assert notebook_doctor.diff_notebooks(before, before) == 0
    assert notebook_doctor.diff_notebooks(before, after) == 1
    assert "changed" in capsys.readouterr().out
