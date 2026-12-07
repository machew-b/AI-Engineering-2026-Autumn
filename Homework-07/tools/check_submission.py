#!/usr/bin/env python3
"""Check Homework-07 before pushing.

Fails (exit 1) if a text file contains something the slides say not to submit:
account IDs (12 digits), email addresses, CloudFront and API Gateway URLs, Cognito pool IDs,
API keys, tokens, AWS access keys, or a state / plan / tfvars file.
Reports (exit 2) if `TODO(live)` markers are still in the files, meaning a part of the
write-up that needs a live run has not been filled in yet. Exit 0 = clean.

Your own values are not stored in this repo, so pass them on the command line:
  python tools/check_submission.py --forbid "$(aws sts get-caller-identity --query Account --output text)" \\
                                   --forbid "your-name@example.ac.jp"
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".venv", "node_modules"}
TEXT_SUFFIXES = {".md", ".txt", ".py", ".sh", ".tf", ".json", ".patch", ".hcl", ".toml", ".yml", ".yaml", ".gitignore", ""}
FORBIDDEN_FILES = ("*.tfplan", "terraform.tfvars", "backend.hcl", "*.tfstate", "*.tfstate.backup", ".env")
# checker's own files describe the patterns, so they are not scanned for them
SELF = {"check_submission.py", "test_check_submission.py", "test_redact.py"}
# unfinished markers only count in the write-up and the results; other files only describe the marker
TODO_PLACES = ("answer.md", "results")

PATTERNS = {
    "12-digit number (AWS account ID?)": re.compile(r"(?<![\d.])\d{12}(?![\d.])"),
    "email address": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+\b"),
    "CloudFront URL": re.compile(r"\b[a-z0-9]{10,16}\.cloudfront\.net\b"),
    "API Gateway URL": re.compile(r"[a-z0-9]{10}\.execute-api\.[a-z0-9-]+\.amazonaws\.com"),
    "Cognito pool or client ID": re.compile(r"\b[a-z]{2}-[a-z]+-\d_[A-Za-z0-9]{9}\b"),
    "Google API key": re.compile(r"AIza[0-9A-Za-z_\-]{30,}"),
    "AWS access key": re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "JWT / bearer token": re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]*"),
    "AWS secret key": re.compile(r"aws_secret_access_key|AWS_SECRET_ACCESS_KEY\s*="),
}
# placeholders and example addresses that are fine
EMAIL_OK = re.compile(r"(@example\.(com|org|ac\.jp)$)|(^<EMAIL>$)|(^no-reply@login\.awsapps\.com$)", re.I)


def iter_files(root):
    for path in sorted(root.rglob("*")):
        if path.is_dir() or any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        yield path


def scan(root, forbid=()):
    problems, todos = [], []
    for path in iter_files(root):
        rel = path.relative_to(root)
        for pattern in FORBIDDEN_FILES:
            if path.match(pattern):
                problems.append(f"{rel}: this file must not be committed ({pattern})")
        if path.name in SELF or path.suffix.lower() not in TEXT_SUFFIXES:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for number, line in enumerate(text.splitlines(), start=1):
            if "TODO(live)" in line and rel.parts[0] in TODO_PLACES:
                todos.append(f"{rel}:{number}: {line.strip()[:100]}")
            for label, regex in PATTERNS.items():
                for match in regex.finditer(line):
                    found = match.group(0)
                    if label == "email address" and EMAIL_OK.search(found):
                        continue
                    problems.append(f"{rel}:{number}: {label}: {found}")
            for value in forbid:
                if value and value.lower() in line.lower():
                    problems.append(f"{rel}:{number}: contains one of your own values passed with --forbid")
    return problems, todos


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--forbid", action="append", default=[], help="a value that must not appear (account ID, email)")
    parser.add_argument("--root", default=str(ROOT), help="folder to check (default: Homework-07)")
    args = parser.parse_args(argv)

    problems, todos = scan(Path(args.root), args.forbid)
    for item in problems:
        print("LEAK  ", item)
    for item in todos:
        print("TODO  ", item)
    if problems:
        print(f"\n{len(problems)} problem(s). Remove or redact them before pushing.")
        return 1
    if todos:
        print(f"\n{len(todos)} unfinished marker(s). Fill them from your live runs, then delete the marker.")
        return 2
    print("clean: no leaks and no unfinished markers")
    return 0


if __name__ == "__main__":
    sys.exit(main())
