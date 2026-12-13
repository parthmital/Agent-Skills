import pytest


def test_every_check_runs_and_only_failures_are_reported(check_all, capfd):
    checks = {
        "Breaks": ["python", "-c", "raise SystemExit(3)"],
        "Still Runs": ["python", "-c", "print('ran after the failure')"],
    }
    assert check_all.run(checks) == ["Breaks"]
    assert "ran after the failure" in capfd.readouterr().out


def test_failure_sets_the_exit_code(check_all, monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["check_all.py"])
    monkeypatch.setattr(check_all, "run", lambda _checks: ["Skill Lint"])
    assert check_all.main() == 1
    assert "- Failed: Skill Lint" in capsys.readouterr().out
    monkeypatch.setattr(check_all, "run", lambda _checks: [])
    assert check_all.main() == 0


def test_missing_tool_names_the_fix(check_all):
    with pytest.raises(SystemExit, match=r"requirements-dev\.txt"):
        check_all.resolve(["no-such-tool"])
