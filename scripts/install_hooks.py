#!/usr/bin/env python3
"""Register the agent hook in the user settings of each installed harness.

Purpose: merge repo-local-workspace/scripts/agent_hook.py into Claude Code, Codex and
Antigravity settings. Other settings and hooks are preserved, and reruns change nothing.
Inputs: --home (default: the user's home) and --remove to unregister.
Output: updated settings, with the previous file copied to .agent-local/backups/.
Run: python scripts/install_hooks.py
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = "repo-local-workspace/scripts/agent_hook.py"
HOOK_NAME = "agent-skills"
TIMEOUT = 30
CLAUDE_EVENTS = {
    "SessionStart": None,
    "SubagentStart": None,
    "PreToolUse": "Bash|PowerShell|Write|Edit|NotebookEdit|Skill",
    "PostToolUseFailure": None,
    "Stop": None,
}
CODEX_EVENTS = {
    "SessionStart": None,
    "SubagentStart": None,
    "PreToolUse": "Bash|apply_patch",
    "PostToolUse": "Bash",
    "Stop": None,
}
ANTIGRAVITY_EVENTS = {
    "SessionStart": None,
    "PreToolUse": "run_command|write_file|edit_file|read_file",
    "PostToolUse": "run_command|write_file|edit_file",
    "Stop": None,
}


def interpreter() -> str:
    """Return the base Python, which outlives this repository's virtual environment."""
    return str(Path(getattr(sys, "_base_executable", sys.executable)).resolve())


def shell_command(script: Path, harness: str) -> str:
    # An unquoted first word runs in both cmd.exe and PowerShell.
    words = [interpreter(), str(script), harness]
    return " ".join(f'"{word}"' if " " in word else word for word in words)


def is_ours(group: dict) -> bool:
    return "agent_hook.py" in json.dumps(group)


def merge_groups(settings: dict, events: dict, handler: dict, remove: bool) -> None:
    """Replace this bundle's matcher groups and keep every other group."""
    hooks = settings.setdefault("hooks", {})
    for event in list(dict.fromkeys([*hooks, *events])):
        groups = [group for group in hooks.get(event, []) if not is_ours(group)]
        if event in events and not remove:
            matcher = {"matcher": events[event]} if events[event] else {}
            groups.append({**matcher, "hooks": [handler]})
        if groups:
            hooks[event] = groups
        else:
            hooks.pop(event, None)
    if not hooks:
        del settings["hooks"]


def antigravity_hook(handler: dict) -> dict:
    return {
        event: [{"matcher": matcher, "hooks": [handler]}] if matcher else [handler]
        for event, matcher in ANTIGRAVITY_EVENTS.items()
    }


def update(path: Path, change, backups: Path) -> str:
    text = path.read_text(encoding="utf-8-sig") if path.is_file() else ""
    settings = json.loads(text) if text.strip() else {}
    before = json.dumps(settings)
    change(settings)
    if json.dumps(settings) == before:
        return "unchanged"
    if path.is_file():
        backups.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y-%m-%d_%H%M%S")
        shutil.copy2(path, backups / f"{stamp}_{path.parent.name}_{path.name}")
    path.write_text(
        json.dumps(settings, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    return "updated"


def install(home: Path, remove: bool, backups: Path) -> list[str]:
    results = []
    # Prefer the installed skill links: their paths stay valid if the link target moves.
    linked = home / ".agents" / "skills" / SCRIPT
    script = linked if linked.is_file() else ROOT / SCRIPT

    def shell_handler(harness: str) -> dict:
        command = shell_command(script, harness)
        return {"type": "command", "command": command, "timeout": TIMEOUT}

    claude_handler = {
        "type": "command",
        "command": interpreter(),
        "args": [str(script), "claude"],
        "timeout": TIMEOUT,
        "onFailure": "continue",
    }

    def change_antigravity(settings: dict) -> None:
        if remove:
            settings.pop(HOOK_NAME, None)
        else:
            settings[HOOK_NAME] = antigravity_hook(shell_handler("antigravity"))

    targets = (
        (
            home / ".claude" / "settings.json",
            lambda data: merge_groups(data, CLAUDE_EVENTS, claude_handler, remove),
        ),
        (
            home / ".codex" / "hooks.json",
            lambda data: merge_groups(
                data, CODEX_EVENTS, shell_handler("codex"), remove
            ),
        ),
        (home / ".gemini" / "config" / "hooks.json", change_antigravity),
    )
    for path, change in targets:
        if not path.parent.is_dir():
            results.append(f"{path}: skipped because the harness is not installed.")
            continue
        results.append(f"{path}: {update(path, change, backups)}.")
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description="Register the agent hook.")
    parser.add_argument(
        "--home", type=Path, default=Path.home(), help="Home directory."
    )
    parser.add_argument("--remove", action="store_true", help="Unregister the hook.")
    options = parser.parse_args()
    backups = ROOT / ".agent-local" / "backups"
    print("\n".join(install(options.home, options.remove, backups)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
