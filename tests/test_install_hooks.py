import json

import pytest


@pytest.fixture
def home(tmp_path):
    for folder in (".claude", ".codex", ".gemini/config"):
        (tmp_path / "home" / folder).mkdir(parents=True)
    return tmp_path / "home"


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_install_preserves_settings_and_is_repeatable(install_hooks, home, tmp_path):
    settings = home / ".claude" / "settings.json"
    other = {"matcher": "Bash", "hooks": [{"type": "command", "command": "other"}]}
    original = {"model": "opus", "hooks": {"PreToolUse": [other]}}
    settings.write_text(json.dumps(original), encoding="utf-8")
    backups = tmp_path / "backups"

    install_hooks.install(home, False, backups)
    merged = read(settings)
    assert merged["model"] == "opus"
    assert merged["hooks"]["PreToolUse"][0] == other
    assert len(merged["hooks"]["PreToolUse"]) == 2
    assert "SessionStart" in read(home / ".codex" / "hooks.json")["hooks"]
    assert "Stop" in read(home / ".gemini" / "config" / "hooks.json")["agent-skills"]
    assert [read(path) for path in backups.iterdir()] == [original]

    results = install_hooks.install(home, False, backups)
    assert all(line.endswith("unchanged.") for line in results)

    install_hooks.install(home, True, backups)
    assert read(settings) == original


def test_missing_harness_is_skipped(install_hooks, tmp_path):
    results = install_hooks.install(tmp_path, False, tmp_path / "backups")
    assert all("skipped" in line for line in results)
    assert list(tmp_path.iterdir()) == []


def test_invalid_settings_are_not_overwritten(install_hooks, home, tmp_path):
    settings = home / ".claude" / "settings.json"
    settings.write_text("{broken", encoding="utf-8")
    with pytest.raises(json.JSONDecodeError):
        install_hooks.install(home, False, tmp_path / "backups")
    assert settings.read_text(encoding="utf-8") == "{broken"
