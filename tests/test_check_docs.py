import pytest

PURPOSE = "Purpose: how it works. Read when: changing it.\n"


def write_docs(root, **docs):
    """A repository whose docs pass, with the given files replaced or added."""
    files = {
        "README": "# App\n\n[Changes](CHANGELOG.md) and [design](DESIGN.md#colours)\n",
        "CHANGELOG": f"# Changelog\n\n{PURPOSE}",
        "DESIGN": f"# Design\n\n{PURPOSE}\n## Colours\n",
        **docs,
    }
    for name, text in files.items():
        if text is not None:
            (root / f"{name}.md").write_text(text, encoding="utf-8")


def test_complete_docs_pass(check_docs, tmp_path):
    write_docs(tmp_path)
    assert check_docs.check(tmp_path) == ([], [])


@pytest.mark.parametrize(
    ("docs", "problem"),
    [
        (
            {"CHANGELOG": None, "README": "[design](DESIGN.md)"},
            "CHANGELOG.md Is Missing",
        ),
        ({"README": "[c](CHANGELOG.md)"}, "DESIGN.md: README.md Does Not Link It"),
        ({"DESIGN": "# Design\n\n## Colours\n"}, "No `Purpose:` Line"),
        ({"DESIGN": f"# Design\n{PURPOSE}"}, "Missing Heading"),
        ({"AGENTS": "[x](gone.md)"}, "AGENTS.md: Link `gone.md`"),
        ({"AGENTS": "Run:\n```\nnpm test\n```\n"}, "Line 2: Code Fence"),
        ({"AGENTS": "Use `npm run deploy` to ship."}, "Has No `deploy` Script"),
        ({"AGENTS": "Caf" + chr(0xE9)}, "Line 1: Non-ASCII"),
        ({"AGENTS": "One" + chr(0x3B) + " two"}, "Line 1: Semicolon"),
        ({"AGENTS": "One " + chr(0x2014) + " two"}, "Line 1: Em Dash"),
    ],
)
def test_reports_each_broken_rule(check_docs, tmp_path, docs, problem):
    (tmp_path / "package.json").write_text(
        '{"scripts": {"dev": "x"}}', encoding="utf-8"
    )
    write_docs(tmp_path, **docs)
    problems, _warnings = check_docs.check(tmp_path)
    assert any(problem in p for p in problems), problems


def test_known_and_workspace_npm_scripts_pass(check_docs, tmp_path):
    (tmp_path / "package.json").write_text(
        '{"scripts": {"dev": "x", "test:ui": "x"}}', encoding="utf-8"
    )
    text = "`npm run dev`, npm run test:ui. `npm run build --workspace web`"
    assert check_docs.missing_npm_scripts(text, tmp_path) == []


def test_docs_folder_is_checked_and_old_facts_warn(
    check_docs, tmp_path, monkeypatch, capsys
):
    write_docs(tmp_path)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "limits.md").write_text(
        "Last verified: 2020-01-01. [x](gone.md)", encoding="utf-8"
    )
    monkeypatch.setattr("sys.argv", ["check_docs.py", str(tmp_path)])
    assert check_docs.main() == 1
    output = capsys.readouterr().out
    assert "docs/limits.md: Link `gone.md`" in output
    assert "1 Problem(s), 1 Warning(s)." in output
