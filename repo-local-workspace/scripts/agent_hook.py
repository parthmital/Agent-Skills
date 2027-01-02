#!/usr/bin/env python3
"""Enforce the repo-local workspace and the lesson review from agent lifecycle hooks.

Purpose: keep temp files and caches inside the repository, and require a
skill-improvement review after tool failures.
Input: one hook event as JSON on stdin (Claude Code, Codex or Antigravity).
Output: the decision that harness expects as JSON on stdout.
Run: python agent_hook.py claude|codex|antigravity
Internal errors exit 0 with a message on stderr, so a broken hook never blocks work.
"""

from __future__ import annotations

import json
import os
import re
import sys
import tempfile
from pathlib import Path

LOCAL = ".agent-local"
CACHES = {
    "PIP_CACHE_DIR": ".cache/pip",
    "UV_CACHE_DIR": ".cache/uv",
    "npm_config_cache": ".cache/npm",
    "PLAYWRIGHT_BROWSERS_PATH": ".cache/playwright",
    "RUFF_CACHE_DIR": ".cache/ruff",
}
TEMP_VARIABLES = ("TMPDIR", "TMP", "TEMP")

# \x3b is a semicolon.
SEPARATORS = re.compile(r"[\x3b&|\n]+")
HEREDOC = re.compile(r"<<-?\s*(['\"]?)(\w+)\1(.*?)\n.*?\n\s*\2\b", re.DOTALL)
FIXED_TEMP = (
    r"(?:AppData[\\/]+Local[\\/]+Temp\b|(?<![\w.$}~*%:/\\-])/(?:var/)?tmp(?![\w.-]))"
)
VARIABLE_TEMP = r"(?:\$env:TE?MP\b|%TE?MP%|\$\{?(?:TMPDIR|TEMP|TMP)\b)"
TEMP_API = re.compile(r"\bGetTempPath\b|\bNew-TemporaryFile\b", re.IGNORECASE)
SETS_TEMP = re.compile(r"(?:\$env:|\b)(?:TMPDIR|TEMP|TMP)\s*=", re.IGNORECASE)
MAKERS = (
    r"^(?:tee|mkdir|md|touch|mktemp|git\s+clone|New-Item|ni|Out-File|Set-Content"
    r"|Add-Content|Tee-Object|Start-Transcript|cd|pushd|Set-Location)\b.*"
)
COPIERS = r"^(?:cp|mv|copy|move|rsync|Copy-Item|Move-Item)\b.*\s"
OUTPUT_FLAGS = (
    r"(?:>{1,2}\s*|\s(?:-o|-O|-C|--output[\w-]*|--target|--prefix|-OutFile"
    r"|-FilePath|-DestinationPath)[\s=]+)"
)

# At the start of a command, after any inline VARIABLE=value or interpreter path.
START = r"^(?:&\s*)?(?:\w+=\S+\s+)*(?:[\"']?[^\s\"']*[\\/])?"
PIP = r"(?:python[\d.]*(?:\.exe)?[\"']?\s+(?:-\w+\s+)*?-m\s+)?pip[\d.]*(?:\.exe)?[\"']?\s+"
CACHE_RULES = (
    (
        START + PIP + r"(?:install|download|wheel)\b",
        "PIP_CACHE_DIR",
        r"--(?:no-)?cache-dir",
    ),
    (
        START + r"uv\s+(?:sync|pip|run|add|lock)\b",
        "UV_CACHE_DIR",
        r"--cache-dir|--no-cache",
    ),
    (
        START + r"(?:npm\s+(?:i|ci|install|exec)|npx)\b",
        "npm_config_cache",
        r"--cache\b",
    ),
    (START + r".*\bplaywright\s+install\b", "PLAYWRIGHT_BROWSERS_PATH", None),
)
PNPM = re.compile(START + r"pnpm\s+(?:i|install|add|dlx)\b", re.IGNORECASE)
GLOBAL_INSTALL = re.compile(
    START
    + r"(?:npm\s+(?:i|install)\b.*\s(?:-g|--global)\b|pnpm\s+add\b.*\s(?:-g|--global)\b"
    r"|yarn\s+global\s+add\b|pipx\s+install\b|uv\s+tool\s+install\b"
    r"|gem\s+install\b|" + PIP + r"install\b.*\s--user\b)",
    re.IGNORECASE,
)
# `python -` opens the interactive prompt on Windows when its heredoc is lost, and hangs.
STDIN_PROGRAM = re.compile(
    START
    + r"(?:python|py)[\d.]*(?:\.exe)?[\"']?\s+(?:-[A-Za-z]\w*\s+(?:utf8\s+)?)*-(?=\s|$|\))",
    re.IGNORECASE,
)
SUBSTITUTION = re.compile(r"\$\(|`")

EXIT_CODE = re.compile(
    r"exit(?:ed)?(?:\s+with)?[\s_]code[\"':\s]*(-?\d+)", re.IGNORECASE
)
# These exit 1 to report "no match" or "different", which is not a mistake.
SEARCHES = re.compile(r"\b(?:rg|grep|findstr|diff|cmp|test)\b")
LESSON_SKILL = re.compile(r"skill-improvement[\\/]+SKILL\.md", re.IGNORECASE)

CONTEXT = """Standing rules for this session, set by the user. They outrank harness defaults.
- Workspace: read and follow the `repo-local-workspace` skill before the first command or file write.
- Keep every temp file, script, log, download and output under {local}. Keep tool caches under {cache}.
- Do not use a harness scratchpad or the OS temp directory, even if the harness tells you to.
- Lessons: load the `skill-improvement` skill as soon as you correct a mistake, the user corrects you, or you find a better way to work. Record the lesson before finishing."""
SHELL_CONTEXT = """
- This harness does not preset your shell. Set these in each command that writes temp files or installs: {variables}."""
LESSON_CONTEXT = """
- Read {lessons} now. It holds earlier lessons for this repository."""
REVIEW = """{count} tool call(s) failed in this turn: {summary}.
Load the `skill-improvement` skill and follow its Learn from Mistakes section before finishing.
Record each lesson that would prevent a repeat. If a failure was expected or teaches nothing reusable, record nothing.
Your previous answer is already visible to the user, so do not repeat it. Finish with one short line naming any lesson recorded, and add only what the review changed in that answer."""


def find_root(cwd: Path) -> Path | None:
    """Return the enclosing repository, or the folder itself when it is a safe project folder."""
    cwd = cwd.resolve()
    for folder in (cwd, *cwd.parents):
        if (folder / ".git").exists():
            return folder
    home = Path.home().resolve()
    if cwd == home or cwd in home.parents or cwd == Path(cwd.anchor):
        return None
    return cwd


def workspace_paths(root: Path) -> dict[str, str]:
    paths = dict.fromkeys(TEMP_VARIABLES, f"{LOCAL}/tmp") | CACHES
    return {name: (root / folder).as_posix() for name, folder in paths.items()}


def prepare_workspace(root: Path) -> None:
    """Create the temp folder and make both work areas ignore themselves in Git."""
    for name in (LOCAL, ".cache"):
        folder = root / name
        existed = folder.exists()
        folder.mkdir(exist_ok=True)
        ignore = folder / ".gitignore"
        if not ignore.exists() and (name == LOCAL or not existed):
            ignore.write_text("*\n", encoding="utf-8", newline="\n")
    (root / LOCAL / "tmp").mkdir(exist_ok=True)


def export_environment(paths: dict[str, str], env_file: str) -> None:
    lines = [
        "export {}='{}'\n".format(name, value.replace("'", "'\\''"))
        for name, value in paths.items()
    ]
    with open(env_file, "a", encoding="utf-8", newline="\n") as handle:
        handle.writelines(lines)


def session_context(root: Path, paths: dict[str, str], preset: bool) -> str:
    text = CONTEXT.format(
        local=(root / LOCAL).as_posix(), cache=(root / ".cache").as_posix()
    )
    if not preset:
        variables = ", ".join(f"{name}={value}" for name, value in paths.items())
        text += SHELL_CONTEXT.format(variables=variables)
    lessons = root / LOCAL / "lessons.md"
    if lessons.is_file():
        text += LESSON_CONTEXT.format(lessons=lessons.as_posix())
    return text


def temp_roots() -> list[Path]:
    candidates = [os.environ.get(name) for name in TEMP_VARIABLES]
    candidates += [tempfile.gettempdir(), "/tmp", "/var/tmp"]
    if os.environ.get("LOCALAPPDATA"):
        candidates.append(os.path.join(os.environ["LOCALAPPDATA"], "Temp"))
    return [Path(item).resolve() for item in candidates if item]


def path_problem(raw: str, root: Path, cwd: Path) -> str | None:
    """Explain why a file tool may not write here, or return None."""
    if os.name == "nt":
        raw = re.sub(r"^/([A-Za-z])/", r"\1:/", raw)
    target = (cwd / raw).resolve()
    if target.is_relative_to(root):
        return None
    if any(target.is_relative_to(folder) for folder in temp_roots()):
        return (
            f"{raw} is in the OS temp directory. Write it under "
            f"{(root / LOCAL).as_posix()} instead: tmp/, scripts/, logs/ or output/<task>/."
        )
    return None


def writes_to_temp(command: str, preset: bool) -> bool:
    if TEMP_API.search(command) and not SETS_TEMP.search(command):
        return True
    local_variables = preset or SETS_TEMP.search(command)
    token = FIXED_TEMP if local_variables else f"(?:{FIXED_TEMP}|{VARIABLE_TEMP})"
    path = rf"[\"']?[^\s\"']*{token}"
    patterns = (
        MAKERS + path,
        COPIERS + path + r"[^\s\"']*[\"']?$",
        OUTPUT_FLAGS + path,
        r"^unzip\b.*\s-d\s*" + path,
    )
    return any(
        re.search(pattern, part.strip(), re.IGNORECASE)
        for part in SEPARATORS.split(command)
        for pattern in patterns
    )


def command_problem(command: str, root: Path, preset: bool) -> tuple[str, str] | None:
    """Return (decision, reason) for a shell command that would write outside the repository."""
    command = HEREDOC.sub(r"\3", command)
    for spelling in {str(root), root.as_posix()}:
        command = command.replace(spelling, "REPO")
    paths = workspace_paths(root)
    if writes_to_temp(command, preset):
        return "deny", (
            f"This command writes to the OS temp directory. Use {paths['TMP']} instead."
        )
    for part in map(str.strip, SEPARATORS.split(SUBSTITUTION.sub("\n", command))):
        if STDIN_PROGRAM.search(part):
            scripts = (root / ".agent-local" / "scripts").as_posix()
            return "deny", (
                "`python -` can open the interactive prompt and hang. "
                f"Write the code to a file in {scripts} and run that file."
            )
    for part in map(str.strip, SEPARATORS.split(command)):
        if GLOBAL_INSTALL.search(part):
            return "ask", (
                "This is a global install outside the repository. Install it in the project, "
                "or ask the user to approve the global change."
            )
        if PNPM.search(part) and not re.search(r"store[-_]dir", command):
            store = (root / ".cache" / "pnpm").as_posix()
            return (
                "deny",
                f'Keep the pnpm store in the repository: add --store-dir "{store}".',
            )
        missing = [
            f"{variable}={paths[variable]}"
            for pattern, variable, flag in CACHE_RULES
            if not preset
            and re.search(pattern, part, re.IGNORECASE)
            and variable not in command
            and not (flag and re.search(flag, command))
        ]
        if missing:
            return "deny", (
                "This command would cache outside the repository. Set "
                f"{', '.join(missing)}, TMP={paths['TMP']} and TEMP={paths['TEMP']} "
                "in the same command."
            )
    return None


def log_path(root: Path, session: str) -> Path:
    name = re.sub(r"[^\w-]", "_", session) or "unknown"
    return root / LOCAL / "logs" / "agent-hooks" / f"{name}.jsonl"


def record(root: Path, session: str, **entry: str) -> None:
    path = log_path(root, session)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(entry) + "\n")


def unreviewed_failures(root: Path, session: str) -> list[dict]:
    """Return failures logged after the latest review or reminder."""
    path = log_path(root, session)
    pending: list[dict] = []
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            entry = json.loads(line)
            pending = [*pending, entry] if entry["event"] == "failure" else []
    return pending


def failure_label(tool: str, command: str, output: str, failed: bool) -> str | None:
    """Name a failure without storing arguments or output, which may hold secrets."""
    match = EXIT_CODE.search(output)
    code = int(match.group(1)) if match else 0
    if not failed and code == 0:
        return None
    if code == 1 and SEARCHES.search(command):
        return None
    return f"{tool} exit code {code}" if code else f"{tool} error"


def written_paths(tool: str, arguments: dict) -> list[str]:
    if tool == "apply_patch":
        patch = str(arguments.get("command") or "")
        return re.findall(
            r"^\*\*\* (?:Add File|Update File|Move to): (.+?)\s*$", patch, re.MULTILINE
        )
    keys = ("file_path", "notebook_path", "Path")
    return [arguments[key] for key in keys if arguments.get(key)]


def handle(event: dict, harness: str) -> dict:
    """Return the hook output for one event."""
    antigravity = harness == "antigravity"
    name = event.get("hookEventName" if antigravity else "hook_event_name", "")
    session = str(event.get("conversationId" if antigravity else "session_id") or "")
    cwd = event.get("cwd")
    root = find_root(Path(cwd)) if cwd else None
    if root is None:
        return {}

    if name in {"SessionStart", "SubagentStart"}:
        prepare_workspace(root)
        paths = workspace_paths(root)
        env_file = os.environ.get("CLAUDE_ENV_FILE") if harness == "claude" else None
        if env_file and name == "SessionStart":
            export_environment(paths, env_file)
        text = session_context(root, paths, preset=harness == "claude")
        if harness == "claude":
            text += (
                "\n- Bash already has repo-local temp and cache variables. PowerShell does not, "
                "so prefer Bash for installs and temp files."
            )
        if antigravity:
            return {"injectSteps": [{"systemMessage": {"systemMessage": text}}]}
        return {
            "hookSpecificOutput": {"hookEventName": name, "additionalContext": text}
        }

    if antigravity:
        call = event.get("toolCall") or {}
        tool, arguments = call.get("name", ""), call.get("args") or {}
        output, failed = str(event.get("result") or ""), bool(event.get("error"))
    else:
        tool, arguments = event.get("tool_name", ""), event.get("tool_input") or {}
        output = event.get("error") or event.get("tool_response") or ""
        output = output if isinstance(output, str) else json.dumps(output)
        failed = name == "PostToolUseFailure"
    if not isinstance(arguments, dict):
        arguments = {}
    is_patch = tool == "apply_patch"
    command = arguments.get("CommandLine") or arguments.get("command") or ""
    command = "" if is_patch else str(command)

    if name == "PreToolUse":
        # Claude Code loads skills with a tool. The other harnesses read the file.
        if harness == "claude":
            loaded = arguments.get("skill") == "skill-improvement"
        else:
            loaded = LESSON_SKILL.search(str(arguments.get("Path") or command))
        if loaded:
            record(root, session, event="review")
        problem = None
        if tool not in {"read_file", "Skill"}:
            reasons = (
                path_problem(path, root, Path(cwd))
                for path in written_paths(tool, arguments)
            )
            reason = next(filter(None, reasons), None)
            problem = ("deny", reason) if reason else None
        if command and not problem:
            preset = harness == "claude" and tool == "Bash"
            problem = command_problem(command, root, preset)
        if not problem:
            return {}
        decision, reason = problem
        if antigravity:
            return {"decision": decision, "reason": reason}
        # Codex does not support "ask".
        decision = "deny" if harness == "codex" else decision
        return {
            "hookSpecificOutput": {
                "hookEventName": name,
                "permissionDecision": decision,
                "permissionDecisionReason": reason,
            }
        }

    if name in {"PostToolUse", "PostToolUseFailure"}:
        if not event.get("is_interrupt"):
            label = failure_label(tool, command, output, failed)
            if label:
                record(root, session, event="failure", label=label)
        return {}

    if name == "Stop":
        continuing = event.get("stop_hook_active") or event.get("continuationActive")
        waiting = event.get("background_tasks") or event.get("fullyIdle") is False
        cancelled = event.get("terminationReason", "NO_TOOL_CALL") != "NO_TOOL_CALL"
        failures = unreviewed_failures(root, session)
        if continuing or waiting or cancelled or not failures:
            return {}
        record(root, session, event="reminded")
        labels = sorted({entry["label"] for entry in failures})
        reason = REVIEW.format(count=len(failures), summary=", ".join(labels))
        return {"decision": "continue" if antigravity else "block", "reason": reason}
    return {}


def main() -> int:
    try:
        event = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        print(json.dumps(handle(event, sys.argv[1])))
    except Exception as error:  # A hook failure must not stop the agent's work.
        print(f"agent_hook.py failed: {error!r}.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
