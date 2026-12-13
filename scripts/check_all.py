#!/usr/bin/env python3
"""Run Every Repository Check, the Same Way Locally and in CI.

Usage: python scripts/check_all.py [--audit]
Needs requirements-dev.txt in the active Python and `npm ci` for Prettier. Runs every check
even after a failure, then exits 1 if any failed. --audit runs the dependency
vulnerability audits instead, which need the network.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Console scripts of the running interpreter, so no activation is needed.
TOOLS = Path(sys.executable).parent
CHECKS = {
    "Python Lint": ["ruff", "check", "."],
    "Python Format": ["ruff", "format", "--check", "."],
    "Python Types": ["mypy"],
    "Tests and Coverage": ["pytest", "--cov"],
    "Skill Lint": ["skillsaw"],
    "Repository Conventions": ["python", "scripts/check_repo.py"],
    "Project Docs": ["python", "project-docs/scripts/check_docs.py"],
    "Workflow Security": ["zizmor", "--offline", "--persona", "pedantic", ".github"],
    "Markdown, JSON, YAML, and JavaScript Format": [
        "npm",
        "run",
        "--silent",
        "format:check",
    ],
}
AUDITS = {
    "Python Dependencies": [
        *("pip-audit", "--requirement", "requirements.txt"),
        *("--requirement", "requirements-dev.txt"),
    ],
    "Node.js Dependencies": ["npm", "audit"],
}


def resolve(command: list[str]) -> list[str]:
    """Replace the tool name by its full path: this interpreter's tools first, then PATH."""
    name, *rest = command
    if name == "python":
        return [sys.executable, *rest]
    found = shutil.which(name, path=str(TOOLS)) or shutil.which(name)
    if not found:
        raise SystemExit(
            f"{name} Not Found. Install requirements-dev.txt and Run `npm ci` First."
        )
    return [found, *rest]


def run(checks: dict[str, list[str]]) -> list[str]:
    cache = ROOT / ".cache"
    env = {
        **os.environ,
        "RUFF_CACHE_DIR": str(cache / "ruff"),
        "MYPY_CACHE_DIR": str(cache / "mypy"),
        "npm_config_cache": str(cache / "npm"),
        "PYTHONUTF8": "1",
    }
    failed = []
    for title, command in checks.items():
        print(f"\n== {title}: {' '.join(command)}", flush=True)
        # Commands are the constants above, never input.
        if subprocess.run(resolve(command), cwd=ROOT, env=env).returncode:  # noqa: S603
            failed.append(title)
    return failed


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument(
        "--audit", action="store_true", help="Audit Dependencies Instead."
    )
    checks = AUDITS if parser.parse_args().audit else CHECKS
    failed = run(checks)
    print(f"\n{len(checks) - len(failed)} of {len(checks)} Checks Passed.")
    for title in failed:
        print(f"- Failed: {title}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
