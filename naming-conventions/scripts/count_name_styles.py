#!/usr/bin/env python3
"""Count the Casing Styles of a Repository's File and Folder Names.

Usage: python count_name_styles.py [ROOT] [--show STYLE]
Prints one line per kind (folders, and files by extension) with the count of each style in
Git's file list. --show also lists the names with that style, to find the outliers.
Single lowercase words fit kebab-case, snake_case, and camelCase, so they count as `word`.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath

STYLES = {
    "word": r"[a-z0-9]+",
    "kebab-case": r"[a-z0-9]+(-[a-z0-9]+)+",
    "snake_case": r"_*[a-z0-9]+(_[a-z0-9]+)*_*",
    "camelCase": r"[a-z]+[a-z0-9]*([A-Z][a-z0-9]*)+",
    "UPPERCASE": r"[A-Z0-9]+([_-][A-Z0-9]+)*",
    "PascalCase": r"([A-Z][a-z0-9]*)+",
}


def name_style(name: str) -> str:
    """The style of a name without its extension, or `other`."""
    return next((s for s, p in STYLES.items() if re.fullmatch(p, name)), "other")


def count_styles(files: list[str]) -> dict[str, dict[str, list[str]]]:
    """kind -> style -> sorted paths. Names that start with a dot are left out."""
    found: dict[str, dict[str, set[str]]] = defaultdict(lambda: defaultdict(set))
    for file in files:
        path = PurePosixPath(file)
        for folder in path.parents:
            if folder.name and not folder.name.startswith("."):
                found["folders"][name_style(folder.name)].add(str(folder))
        if not path.name.startswith("."):
            stem = path.name.split(".")[0]
            found[path.suffix or "no extension"][name_style(stem)].add(file)
    return {
        kind: {style: sorted(paths) for style, paths in styles.items()}
        for kind, styles in sorted(found.items())
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("root", nargs="?", type=Path, default=Path())
    parser.add_argument("--show", choices=[*STYLES, "other"], help="Style to List.")
    args = parser.parse_args()
    files = subprocess.run(  # noqa: S603 (fixed arguments)
        [shutil.which("git") or "git", "ls-files", "-z"],
        cwd=args.root,
        capture_output=True,
        check=True,
        encoding="utf-8",
    ).stdout.split("\0")
    for kind, styles in count_styles([f for f in files if f]).items():
        counts = Counter({style: len(paths) for style, paths in styles.items()})
        print(f"{kind}: " + ", ".join(f"{s} {n}" for s, n in counts.most_common()))
        for path in styles.get(args.show, []):
            print(f"  {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
