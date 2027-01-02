"""Run the hook as each harness does: one JSON event on stdin, one JSON decision on stdout."""

import json
import os
import subprocess
import sys

import pytest
from conftest import ROOT

SCRIPT = ROOT / "repo-local-workspace" / "scripts" / "agent_hook.py"


@pytest.fixture
def repo(tmp_path):
    root = tmp_path / "my repo"
    (root / ".git").mkdir(parents=True)
    return root


@pytest.fixture
def send(repo, tmp_path):
    """Send an event with an OS temp directory that is separate from the repository."""
    os_temp = tmp_path / "os-temp"
    os_temp.mkdir()

    def run(harness, event, **extra_env):
        env = os.environ | dict.fromkeys(("TMPDIR", "TMP", "TEMP"), str(os_temp))
        env.pop("CLAUDE_ENV_FILE", None)
        result = subprocess.run(
            [sys.executable, str(SCRIPT), harness],
            input=json.dumps({"cwd": str(repo), "session_id": "s1", **event}),
            capture_output=True,
            text=True,
            env=env | extra_env,
            check=True,
        )
        assert result.stderr == ""
        return json.loads(result.stdout)

    return run


def shell(command, tool="Bash"):
    return {
        "hook_event_name": "PreToolUse",
        "tool_name": tool,
        "tool_input": {"command": command},
    }


def decision(output):
    return output.get("hookSpecificOutput", {}).get("permissionDecision")


def test_session_start_points_bash_at_the_repository(send, repo, tmp_path):
    env_file = tmp_path / "env.sh"
    output = send(
        "claude", {"hook_event_name": "SessionStart"}, CLAUDE_ENV_FILE=str(env_file)
    )
    text = env_file.read_text(encoding="utf-8")
    assert f"export TMPDIR='{repo.as_posix()}/.agent-local/tmp'\n" in text
    assert f"export npm_config_cache='{repo.as_posix()}/.cache/npm'\n" in text
    assert (repo / ".agent-local" / "tmp").is_dir()
    assert (repo / ".agent-local" / ".gitignore").read_text(encoding="utf-8") == "*\n"
    context = output["hookSpecificOutput"]["additionalContext"]
    assert "repo-local-workspace" in context and "skill-improvement" in context


def test_session_start_keeps_an_existing_project_cache_folder_unchanged(send, repo):
    (repo / ".cache").mkdir()
    send("codex", {"hook_event_name": "SessionStart"})
    assert list((repo / ".cache").iterdir()) == []


def test_session_start_surfaces_saved_lessons(send, repo):
    event = {"hook_event_name": "SessionStart"}
    assert "lessons.md" not in json.dumps(send("codex", event))
    (repo / ".agent-local" / "lessons.md").write_text("- Lesson.\n", encoding="utf-8")
    assert "lessons.md" in json.dumps(send("codex", event))


def test_subfolder_uses_the_repository_root(send, repo):
    nested = repo / "src" / "app"
    nested.mkdir(parents=True)
    send("codex", {"hook_event_name": "SessionStart", "cwd": str(nested)})
    assert (repo / ".agent-local").is_dir()
    assert not (nested / ".agent-local").exists()


def test_home_folder_is_not_treated_as_a_project(send, tmp_path):
    home = tmp_path / "home"
    home.mkdir()
    env = {"HOME": str(home), "USERPROFILE": str(home)}
    event = {"hook_event_name": "SessionStart", "cwd": str(home)}
    # The pytest temp folder may sit inside this repository, so skip when it does.
    if any((parent / ".git").exists() for parent in home.parents):
        pytest.skip("The test folder is inside a repository.")
    assert send("claude", event, **env) == {}
    assert list(home.iterdir()) == []


def test_file_tool_is_denied_only_for_the_os_temp_directory(send, repo, tmp_path):
    def write(path):
        return send(
            "claude",
            {
                "hook_event_name": "PreToolUse",
                "tool_name": "Write",
                "tool_input": {"file_path": str(path)},
            },
        )

    assert decision(write(tmp_path / "os-temp" / "notes.md")) == "deny"
    assert decision(write(repo / ".agent-local" / "tmp" / "notes.md")) is None
    # The user may ask for edits in another project.
    assert decision(write(ROOT / "README.md")) is None


def test_codex_patch_is_denied_when_any_file_is_in_temp(send, tmp_path):
    bad = tmp_path / "os-temp" / "x.py"
    patch = f"*** Begin Patch\n*** Add File: ok.py\n+a\n*** Add File: {bad}\n+b\n"
    assert decision(send("codex", shell(patch, "apply_patch"))) == "deny"
    safe = "*** Begin Patch\n*** Add File: ok.py\n+see > /tmp/x\n*** End Patch\n"
    assert send("codex", shell(safe, "apply_patch")) == {}


@pytest.mark.parametrize(
    "command",
    [
        "echo hi > /tmp/out.txt",
        "cat <<'EOF' > /tmp/a.py\nprint(1)\nEOF",
        "npm test 2>&1 | tee /tmp/test.log",
        "mkdir -p /tmp/work && ls",
        "git clone https://example.com/r.git /tmp/r",
        "cp report.md /tmp/",
        "curl -sSL -o /tmp/page.html https://example.com",
        r'Set-Content "C:\Users\me\AppData\Local\Temp\a.txt" hi',
        "cd /tmp && python x.py",
        "python - <<'EOF'\nprint(1)\nEOF",
        "x=$(.venv/Scripts/python - 2>/dev/null <<'X' || true\nX\n)",
        "ls && python3 -I -X utf8 - </dev/null",
    ],
)
def test_shell_writes_to_temp_are_denied(send, command):
    assert decision(send("claude", shell(command))) == "deny"


@pytest.mark.parametrize(
    "command",
    [
        "cat /tmp/existing.log",
        "cp /tmp/existing.log .agent-local/logs/",
        "rm -rf /tmp/old",
        "echo hi > .agent-local/tmp/out.txt",
        "echo hi > /dev/null",
        'echo hi > "$TMPDIR/out.txt"',
        "cat <<'EOF' > notes.md\nmkdir /tmp/example\nEOF",
        "npm ci",
        'git commit -m "document npm install"',
        "python -m pytest -q",
        "python -I -X utf8 scripts/a.py - x",
        "grep 'python - ' notes.md",
    ],
)
def test_ordinary_commands_are_allowed(send, command):
    assert send("claude", shell(command)) == {}


def test_repository_inside_the_temp_directory_stays_writable(send, repo):
    command = f'echo hi > "{repo.as_posix()}/out.txt"'
    assert send("claude", shell(command)) == {}


@pytest.mark.parametrize(
    ("command", "variable"),
    [
        ("npm ci", "npm_config_cache"),
        (r".venv\Scripts\python.exe -m pip install -r r.txt", "PIP_CACHE_DIR"),
        ("cd web\x3b uv sync --locked", "UV_CACHE_DIR"),
        ("npx cowsay hi", "npm_config_cache"),
    ],
)
def test_installs_need_a_local_cache_where_the_shell_is_not_preset(
    send, command, variable
):
    denied = send("codex", shell(command))
    assert decision(denied) == "deny"
    assert variable in denied["hookSpecificOutput"]["permissionDecisionReason"]
    assert decision(send("claude", shell(command, "PowerShell"))) == "deny"
    assert send("codex", shell(f"$env:{variable} = '.cache/x'\x3b {command}")) == {}


def test_all_missing_cache_variables_are_reported_together(send):
    output = send("codex", shell("npx playwright install chromium"))
    reason = output["hookSpecificOutput"]["permissionDecisionReason"]
    assert "npm_config_cache" in reason and "PLAYWRIGHT_BROWSERS_PATH" in reason


def test_powershell_temp_variable_is_allowed_only_after_redirection(send):
    write = r'"hi" > "$env:TEMP\out.txt"'
    assert decision(send("codex", shell(write))) == "deny"
    assert send("codex", shell("$env:TEMP = '.agent-local/tmp'\x3b " + write)) == {}


def test_global_install_asks_or_denies_by_harness(send):
    event = shell("npm install -g typescript")
    assert decision(send("claude", event)) == "ask"
    assert decision(send("codex", event)) == "deny"


def fail(send, error="Exit code 2\nboom", command="make --token=secret"):
    event = {"hook_event_name": "PostToolUseFailure", "tool_name": "Bash"}
    send("claude", {**event, "tool_input": {"command": command}, "error": error})


STOP = {"hook_event_name": "Stop"}


def test_stop_requires_one_lesson_review_per_batch_of_failures(send, repo):
    assert send("claude", STOP) == {}
    fail(send)
    output = send("claude", STOP)
    assert output["decision"] == "block"
    assert "skill-improvement" in output["reason"]
    assert send("claude", STOP) == {}
    fail(send)
    assert send("claude", STOP)["decision"] == "block"
    logs = list((repo / ".agent-local" / "logs" / "agent-hooks").iterdir())
    assert "secret" not in logs[0].read_text(encoding="utf-8")


def test_loading_the_lesson_skill_satisfies_the_review(send):
    fail(send)
    skill = {"tool_name": "Skill", "tool_input": {"skill": "skill-improvement"}}
    send("claude", {"hook_event_name": "PreToolUse", **skill})
    assert send("claude", STOP) == {}


def test_mentioning_the_lesson_skill_does_not_satisfy_the_review(send):
    fail(send)
    send("claude", shell("git diff skill-improvement/SKILL.md"))
    assert send("claude", STOP)["decision"] == "block"


def test_codex_reading_the_lesson_skill_satisfies_the_review(send):
    event = {**shell("make"), "hook_event_name": "PostToolUse"}
    send("codex", {**event, "tool_response": "Process exited with code 1"})
    send("codex", shell("Get-Content skills/skill-improvement/SKILL.md"))
    assert send("codex", STOP) == {}


def test_stop_never_loops_or_interrupts_background_work(send):
    fail(send)
    assert send("claude", {**STOP, "stop_hook_active": True}) == {}
    assert send("claude", {**STOP, "background_tasks": [{"id": "1"}]}) == {}
    assert send("claude", STOP)["decision"] == "block"


def test_search_without_matches_is_not_a_failure(send):
    fail(send, "Exit code 1", "rg missing src")
    assert send("claude", STOP) == {}
    fail(send, "Exit code 2\nregex parse error", "rg '(' src")
    assert send("claude", STOP)["decision"] == "block"


@pytest.mark.parametrize(
    ("response", "blocked"),
    [
        ("Process exited with code 1\nOutput:\nboom", True),
        ({"exit_code": 3, "output": ""}, True),
        ("Process exited with code 0\nOutput:\nok", False),
    ],
)
def test_codex_failures_come_from_the_exit_code(send, response, blocked):
    event = {**shell("make"), "hook_event_name": "PostToolUse"}
    send("codex", {**event, "tool_response": response})
    assert bool(send("codex", STOP)) is blocked


def test_antigravity_uses_its_own_field_names(send, tmp_path):
    common = {"conversationId": "c1"}
    start = send("antigravity", {**common, "hookEventName": "SessionStart"})
    assert "systemMessage" in start["injectSteps"][0]
    call = {"name": "run_command", "args": {"CommandLine": "echo a > /tmp/a"}}
    event = {**common, "hookEventName": "PreToolUse", "toolCall": call}
    assert send("antigravity", event)["decision"] == "deny"
    call = {
        "name": "write_file",
        "args": {"Path": str(tmp_path / "os-temp" / "a.md"), "Content": "x"},
    }
    assert send("antigravity", {**event, "toolCall": call})["decision"] == "deny"
    event = {**event, "hookEventName": "PostToolUse", "error": "failed"}
    assert send("antigravity", event) == {}
    stop = {**common, "hookEventName": "Stop", "fullyIdle": True}
    assert send("antigravity", {**stop, "terminationReason": "USER_CANCELED"}) == {}
    assert send("antigravity", stop)["decision"] == "continue"


def test_invalid_input_does_not_block_the_agent():
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "claude"],
        input="not json",
        capture_output=True,
        text=True,
    )
    assert (result.returncode, result.stdout) == (0, "")
    assert "agent_hook.py failed" in result.stderr
