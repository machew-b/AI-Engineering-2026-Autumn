#!/usr/bin/env python3
"""Read the answers saved by tools/canary_run.sh and compare them per Lambda version.

Counts alone can look fine while the answers are wrong (too long, cut off, off topic).
This prints, per version: calls, calls that failed, sentence counts, and one sample answer, and
flags answers longer than --max-sentences. It does NOT judge relevance: read the samples yourself.

  python ../../Homework-07/tools/answer_check.py canary_out --max-sentences 2
"""
import argparse
import json
import re
import statistics
import sys
from collections import defaultdict
from pathlib import Path


def sentences(text):
    return len([part for part in re.split(r"(?<=[.!?。！？])\s+", text.strip()) if part])


def load(folder):
    rows = []
    for ver_file in sorted(Path(folder).glob("ver_*.txt"), key=lambda p: int(p.stem.split("_")[1])):
        number = ver_file.stem.split("_")[1]
        version = ver_file.read_text().strip()
        resp_file = Path(folder) / f"resp_{number}.json"
        status, text = None, ""
        try:
            outer = json.loads(resp_file.read_text(encoding="utf-8"))
            status = outer.get("statusCode")
            inner = json.loads(outer.get("body") or "{}")
            text = inner.get("response", "") if inner.get("success") else ""
        except (OSError, json.JSONDecodeError, AttributeError):
            status = None
        rows.append({"n": int(number), "version": version, "status": status, "text": text})
    return rows


def report(rows, max_sentences):
    by_version = defaultdict(list)
    for row in rows:
        by_version[row["version"]].append(row)
    lines = []
    for version in sorted(by_version):
        group = by_version[version]
        ok = [r for r in group if r["status"] == 200 and r["text"]]
        counts = [sentences(r["text"]) for r in ok]
        too_long = [r["n"] for r, c in zip(ok, counts) if c > max_sentences]
        lines.append(f"version {version}: {len(group)} calls, {len(group) - len(ok)} failed")
        if counts:
            lines.append(f"  sentences per answer: mean {statistics.mean(counts):.1f}, max {max(counts)}")
            lines.append(f"  answers over {max_sentences} sentences: {len(too_long)} {too_long if too_long else ''}".rstrip())
            lines.append(f"  sample (call {ok[0]['n']}): {ok[0]['text'][:300]!r}")
    return "\n".join(lines) if lines else "no saved answers found"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", help="folder written by canary_run.sh (resp_N.json, ver_N.txt)")
    parser.add_argument("--max-sentences", type=int, default=2)
    args = parser.parse_args(argv)
    print(report(load(args.folder), args.max_sentences))


if __name__ == "__main__":
    sys.exit(main())
