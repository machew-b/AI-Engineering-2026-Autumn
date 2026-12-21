#!/usr/bin/env python3
"""Build review sheets (private) and the before/after comparison (safe to commit)."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
MARKS = ("○", "△", "×")


def read_jsonl(path):
    if not Path(path).exists():
        return []
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]


def review_sheet(questions, records):
    """Markdown with everything needed to rate. Contains excerpts: do not commit."""
    by_id = {r["id"]: r for r in records}
    parts = []
    for q in questions:
        r = by_id.get(q["id"])
        if not r:
            continue
        chunks = [
            f"- {c['name']}({c['args'].get('query', '')!r}): "
            + ("; ".join(f"{x['block_id'][:8]} {x['title']}" for x in c["results"]) or "nothing")
            for c in r["tool_calls"]
        ]
        basis = r["answer_basis"]
        parts.append("\n".join([
            f"## {q['id']} ({q['angle']})", f"Question: {q['question']}",
            f"Expected: {q['expected']}", f"Pass if: {q['criterion']}", f"Source: {q['source']}",
            "", "Searches:", *chunks, "",
            f"Basis: {basis.get('answer_type', 'undeclared')}, "
            f"rejected IDs: {len(basis.get('rejected', []))}",
            "Citations: " + (" / ".join(c["title"] for c in r["citations"]) or "none"),
            "", "Answer:", r["answer"], "",
        ]))
    return "\n".join(parts)


def read_ratings(path):
    if not Path(path).exists():
        return {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        return {row["id"]: row for row in csv.DictReader(f)}


def metrics(r):
    return {
        "s": r["elapsed_s"],
        "in": r["usage"]["input_tokens"],
        "out": r["usage"]["output_tokens"],
        "searches": len(r["tool_calls"]),
        "chunks": sum(len(c["results"]) for c in r["tool_calls"]),
        "cites": len(r["citations"]),
    }


def compare(before, after, rb, ra):
    """Comparison over the questions present in both runs. No answer or material text."""
    b = {r["id"]: r for r in before}
    a = {r["id"]: r for r in after}
    ids = sorted(b.keys() & a.keys())
    if not ids:
        raise SystemExit("The two runs share no question.")
    missing = sorted(b.keys() ^ a.keys())
    lines = []
    if missing:
        lines += [f"**Incomplete:** only one run has {', '.join(missing)}.", ""]
    for name, run in (("before", b), ("after", a)):
        models = sorted({run[i]["versions"]["model"] for i in ids})
        prompts = sorted({run[i]["versions"]["system_prompt_sha256"] for i in ids})
        most = max((len(c["results"]) for i in ids for c in run[i]["tool_calls"]), default=0)
        lines.append(f"- {name}: model={', '.join(models)}; prompt={', '.join(prompts)}; "
                     f"most chunks returned by one search: {most}")
    lines += ["", "| # | Rating (before → after) | Seconds | Input tokens | Output tokens | Searches | Chunks |",
              "|---|---|---|---|---|---|---|"]
    total = {"before": Counter(), "after": Counter()}
    for i in ids:
        x, y = metrics(b[i]), metrics(a[i])
        total["before"].update(x)
        total["after"].update(y)
        marks = f"{rb.get(i, {}).get('rating') or '?'} → {ra.get(i, {}).get('rating') or '?'}"
        lines.append(f"| {i} | {marks} | {x['s']:.1f} → {y['s']:.1f} | {x['in']:,} → {y['in']:,} | "
                     f"{x['out']:,} → {y['out']:,} | {x['searches']} → {y['searches']} | "
                     f"{x['chunks']} → {y['chunks']} |")
    lines += ["", f"| Total over {len(ids)} questions | Before | After | Change |", "|---|---|---|---|"]
    for key, label in (("s", "Seconds"), ("in", "Input tokens"), ("out", "Output tokens"),
                       ("searches", "Searches"), ("chunks", "Chunks returned"), ("cites", "Citations")):
        x, y = total["before"][key], total["after"][key]
        pct = f"{(y - x) / x * 100:+.1f}%" if x else "n/a"
        lines.append(f"| {label} | {x:,.1f} | {y:,.1f} | {pct} |" if key == "s"
                     else f"| {label} | {x:,} | {y:,} | {pct} |")
    rated = all(rb.get(i, {}).get("rating") in MARKS and ra.get(i, {}).get("rating") in MARKS for i in ids)
    if rated:
        for mark in MARKS:
            x = sum(rb[i]["rating"] == mark for i in ids)
            y = sum(ra[i]["rating"] == mark for i in ids)
            lines.append(f"| {mark} | {x} | {y} | {y - x:+d} |")
        newly = [i for i in ids if ra[i]["rating"] == "×" and rb[i]["rating"] != "×"]
        fixed = [i for i in ids if rb[i]["rating"] == "×" and ra[i]["rating"] != "×"]
        lines += ["", f"Newly ×: {', '.join(newly) or 'none'}. No longer ×: {', '.join(fixed) or 'none'}."]
        for name, ratings in (("before", rb), ("after", ra)):
            cats = Counter(ratings[i]["category"] for i in ids if ratings[i]["category"])
            text = ", ".join(f"{k}: {v}" for k, v in cats.most_common()) or "none"
            lines.append(f"Failure categories {name}: {text}.")
    else:
        lines += ["", "Ratings are not complete, so no ○ / △ / × counts are given."]
    return "\n".join(lines) + "\n"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("command", choices=["sheet", "compare"])
    p.add_argument("--run", default="before")
    p.add_argument("--runs-dir", type=Path, default=HOME / "runs")
    p.add_argument("--results-dir", type=Path, default=HOME / "results")
    p.add_argument("--questions", type=Path, default=HOME / "questions.jsonl")
    a = p.parse_args(argv)
    a.results_dir.mkdir(parents=True, exist_ok=True)
    if a.command == "sheet":
        out = a.runs_dir / f"{a.run}_review.md"
        out.write_text(review_sheet(read_jsonl(a.questions), read_jsonl(a.runs_dir / f"{a.run}.jsonl")),
                       encoding="utf-8")
    else:
        out = a.results_dir / "comparison.md"
        out.write_text(compare(
            read_jsonl(a.runs_dir / "before.jsonl"), read_jsonl(a.runs_dir / "after.jsonl"),
            read_ratings(a.results_dir / "ratings_before.csv"),
            read_ratings(a.results_dir / "ratings_after.csv")), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
