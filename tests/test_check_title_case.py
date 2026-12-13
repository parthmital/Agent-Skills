import pytest


@pytest.mark.parametrize(
    "text",
    [
        "Save Changes",
        "Could Not Save Changes. Check Your Connection, Then Select Save Changes Again.",
        "Log In to Continue",
        "Sign In",
        "Terms of Service",
        "Upload a File from iOS or macOS",
        "Install with npm",
        "Updated 9 min Ago",
        "Send the Invoice to asha@example.com",
        "Open report_final.csv",
        "'??' in the PDF",
        "Read the .aux File",
        "Export PDF",
        "PDF",
        "24",
        "",
    ],
)
def test_accepts_title_case(check_title_case, text):
    assert check_title_case.title_case_problems(text) == []


@pytest.mark.parametrize(
    ("text", "wrong"),
    [
        ("Save changes", ["changes"]),
        ("save Changes", ["save"]),
        ("Could Not Save. check Again.", ["check"]),
        ("Terms Of Service", ["Of"]),
        ("What Are You Looking for", ["for"]),
        ("Note: the Queue Is Empty", ["the"]),
        ("ADD NEW USER", ["ADD", "NEW", "USER"]),
        ("3 new Orders", ["new"]),
    ],
)
def test_reports_words_that_break_title_case(check_title_case, text, wrong):
    assert check_title_case.title_case_problems(text) == wrong


def test_main_reports_the_failing_line_and_honours_allow(
    check_title_case, tmp_path, monkeypatch, capsys
):
    strings = tmp_path / "strings.txt"
    strings.write_text("Save Changes\nInstall nginx\n", encoding="utf-8")
    monkeypatch.setattr("sys.argv", ["check_title_case.py", str(strings)])
    assert check_title_case.main() == 1
    assert "Line 2: Install nginx  >> nginx" in capsys.readouterr().out
    monkeypatch.setattr(
        "sys.argv", ["check_title_case.py", str(strings), "--allow", "nginx"]
    )
    assert check_title_case.main() == 0
