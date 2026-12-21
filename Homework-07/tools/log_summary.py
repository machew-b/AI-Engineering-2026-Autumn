#!/usr/bin/env python3
"""Summarize simplechat Lambda logs, per Lambda version.

Input: text from `aws logs tail ... --format detailed` (a file or stdin).
Each line is "<timestamp> <log stream> <message>". The log stream of a Lambda
function looks like `2026/12/07/[2]0123abcd...`, and the number in brackets is
the version that ran (`[$LATEST]` when the function is not published).

What it reads (nothing is invented; a value that is not in the log is left out):
  * REPORT lines: Duration, Max Memory Used, Init Duration (a cold start)
  * `Using model:` lines: the model name
  * Bedrock `usage` (inputTokens / outputTokens) and `stopReason`
  * Gemini `usageMetadata` (promptTokenCount / candidatesTokenCount) and `finishReason`
  * `Error:` lines (the handler's own errors)

Usage:
  aws logs tail "/aws/lambda/$FN" --since 10m --format detailed > logs.txt
  python tools/log_summary.py logs.txt
"""
import argparse
import re
import statistics
import sys
from collections import defaultdict

STREAM_VERSION = re.compile(r"\[(\d+|\$LATEST)\]")
REPORT = re.compile(r"REPORT RequestId:.*?Duration:\s*([\d.]+) ms")
MEMORY = re.compile(r"Max Memory Used:\s*(\d+) MB")
INIT = re.compile(r"Init Duration:\s*([\d.]+) ms")
MODEL = re.compile(r"Using model:\s*(\S+)")
IN_TOKENS = re.compile(r'"(?:inputTokens|promptTokenCount)":\s*(\d+)')
OUT_TOKENS = re.compile(r'"(?:outputTokens|candidatesTokenCount)":\s*(\d+)')
STOP = re.compile(r'"(?:stopReason|finishReason)":\s*"([^"]+)"')


def blank():
    return {
        "warm_ms": [], "cold_ms": [], "memory_mb": [], "models": defaultdict(int),
        "in_tokens": [], "out_tokens": [], "stop": defaultdict(int), "errors": 0, "reports": 0,
    }


def parse(lines):
    versions = defaultdict(blank)
    for line in lines:
        match = STREAM_VERSION.search(line)
        version = match.group(1) if match else "unknown"
        entry = versions[version]
        report = REPORT.search(line)
        if report:
            entry["reports"] += 1
            duration = float(report.group(1))
            entry["cold_ms" if INIT.search(line) else "warm_ms"].append(duration)
            memory = MEMORY.search(line)
            if memory:
                entry["memory_mb"].append(int(memory.group(1)))
            continue
        model = MODEL.search(line)
        if model:
            entry["models"][model.group(1)] += 1
        if "Bedrock response:" in line or "Gemini response:" in line:
            for regex, key in ((IN_TOKENS, "in_tokens"), (OUT_TOKENS, "out_tokens")):
                found = regex.search(line)
                if found:
                    entry[key].append(int(found.group(1)))
            stop = STOP.search(line)
            if stop:
                entry["stop"][stop.group(1)] += 1
        if re.search(r"\bError:", line):
            entry["errors"] += 1
    return versions


def mean(values):
    return f"{statistics.mean(values):.1f}" if values else "-"


def summarize(versions):
    lines = []
    for version in sorted(versions, key=lambda v: (v == "unknown", v == "$LATEST", int(v) if v.isdigit() else 0)):
        e = versions[version]
        if not (e["reports"] or e["models"] or e["errors"]):
            continue
        warm = e["warm_ms"]
        lines.append(f"version {version}")
        lines.append(f"  invocations (REPORT lines): {e['reports']}  (cold starts: {len(e['cold_ms'])})")
        lines.append(f"  model(s): {', '.join(f'{m} x{n}' for m, n in e['models'].items()) or '-'}")
        if warm:
            lines.append(f"  warm duration ms: mean {mean(warm)}, median {statistics.median(warm):.1f}, max {max(warm):.1f}")
        else:
            lines.append("  warm duration ms: -")
        if e["cold_ms"]:
            lines.append(f"  cold-start duration ms (excluded above): mean {mean(e['cold_ms'])}")
        lines.append(f"  max memory used MB: {max(e['memory_mb']) if e['memory_mb'] else '-'}")
        lines.append(f"  tokens per call: input mean {mean(e['in_tokens'])}, output mean {mean(e['out_tokens'])} "
                     f"(from {len(e['in_tokens'])} model responses)")
        lines.append(f"  stop reasons: {', '.join(f'{k} x{n}' for k, n in e['stop'].items()) or '-'}")
        lines.append(f"  handler errors (lines with 'Error:'): {e['errors']}")
    return "\n".join(lines) if lines else "no recognizable simplechat log lines"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("file", nargs="?", help="log text file (default: stdin)")
    args = parser.parse_args(argv)
    handle = open(args.file, encoding="utf-8", errors="replace") if args.file else sys.stdin
    with handle:
        print(summarize(parse(handle)))


if __name__ == "__main__":
    main()
