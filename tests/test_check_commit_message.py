import shutil
import subprocess

import pytest

SEMICOLON, EM_DASH = chr(0x3B), chr(0x2014)


@pytest.mark.parametrize(
    "message",
    [
        "Add CSV export",
        "Add CSV export\n\n- Write one row per order.\n- Escape commas.\n",
        "Add CSV export\n\n- Write one row.\n\nSigned-off-by: Asha Rao <a@example.com>\n",
        f"Split commands\n\n- Run `a{SEMICOLON} b` as two steps.\n",
        "Support Claude models\n\n- Read the model name from the environment.\n",
    ],
)
def test_accepts_the_documented_format(check_commit_message, message):
    assert check_commit_message.message_problems(message) == []


@pytest.mark.parametrize(
    ("message", "problem"),
    [
        ("", "Subject Is Empty"),
        ("A" * 73, "Over 72"),
        ("- Add export", "Start with a Letter"),
        ("Add export.", "Full Stop"),
        ("Add export\n- Write rows.", "Line 2 Must Be Blank"),
        ("Add export\n\nWrites rows.", "Not a `- ` Bullet"),
        ("Add export\n\n- One.\n\n- Two.", "Not a `- ` Bullet"),
        (
            "Add\n\n- One.\n\nCo-Authored-By: Claude <noreply@anthropic.com>",
            "AI Attribution",
        ),
        ("Add\n\n- Generated with Claude Code.", "AI Attribution"),
        (f"Add\n\n- One{SEMICOLON} two.", "Semicolon"),
        (f"Add one {EM_DASH} two", "Em Dash"),
    ],
)
def test_reports_each_broken_rule(check_commit_message, message, problem):
    assert any(problem in p for p in check_commit_message.message_problems(message))


def test_range_reads_every_commit(check_commit_message, tmp_path, monkeypatch, capsys):
    def git(*arguments):
        subprocess.run(  # noqa: S603 (fixed arguments)
            [shutil.which("git"), *arguments],
            cwd=tmp_path,
            check=True,
            capture_output=True,
        )

    git("init", "--quiet")
    identity = ("-c", "user.name=T", "-c", "user.email=t@example.com")
    for subject in ("Add one", "Add two."):
        git(
            *identity,
            "commit",
            "--quiet",
            "--no-gpg-sign",
            "--allow-empty",
            "-m",
            subject,
        )
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("sys.argv", ["check", "--range", "HEAD"])
    assert check_commit_message.main() == 1
    output = capsys.readouterr().out
    assert "2 Message(s) Checked, 1 Problem(s)." in output


def test_range_rejects_git_options(check_commit_message):
    with pytest.raises(SystemExit, match="Revision Range"):
        check_commit_message.range_messages("--output=file")
