#!/usr/bin/env python3
"""Exit 1 on a leak (key, raw trace, index file), 2 on unfinished TODO(live), else 0."""
import re
import subprocess
import sys
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
KEYS = re.compile(r"sk-[A-Za-z0-9_-]{20,}|AIza[0-9A-Za-z_-]{30,}|AKIA[0-9A-Z]{16}")
FORBIDDEN = re.compile(r"(\.sqlite3?|\.zip|\.pdf|traces\.jsonl|\.env|_review\.md)$")
MARKER = "TODO" + "(live)"


def files(root):
    """Files git would commit; every file when root is not in a repository."""
    r = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=root,
                       capture_output=True, text=True)
    if r.returncode == 0:
        return [root / x for x in r.stdout.splitlines()]
    return [x for x in root.rglob("*") if x.is_file() and "__pycache__" not in x.parts]


def check(root):
    leaks, todo = [], []
    for path in files(root):
        if not path.is_file():
            continue
        name = path.relative_to(root).as_posix()
        if FORBIDDEN.search(name):
            leaks.append(f"{name}: this kind of file must not be committed")
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if KEYS.search(text):
            leaks.append(f"{name}: looks like an API key")
        if name.startswith("results/") and '"excerpt"' in text:
            leaks.append(f"{name}: contains material excerpts")
        if name == "answer.md" and MARKER in text:
            todo.append(f"{name}: {text.count(MARKER)} unfinished {MARKER} markers")
    return leaks, todo


if __name__ == "__main__":
    leaks, todo = check(HOME)
    for message in leaks + todo:
        print(message)
    print("clean" if not (leaks or todo) else "not ready")
    sys.exit(1 if leaks else 2 if todo else 0)
