#!/usr/bin/env python3
"""Send the evaluation questions to a running open-quri demo-api and collect their traces.

Each question starts a new thread. Finished questions are skipped on a rerun, so a
run can be resumed after a rate limit. Output (runs/<name>.jsonl) holds answer text
and material excerpts: it is git-ignored and must not be committed.
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent


def read_jsonl(path):
    if not Path(path).exists():
        return []
    return [json.loads(x) for x in Path(path).read_text(encoding="utf-8").splitlines() if x.strip()]


def ask(api, question, timeout):
    """POST /v1/chat and drain the event stream. Returns an error string or None."""
    body = json.dumps({"message": question, "request_token": str(uuid.uuid4())}).encode()
    req = urllib.request.Request(f"{api}/v1/chat", data=body, headers={"Content-Type": "application/json"})
    error = None
    with urllib.request.urlopen(req, timeout=timeout) as res:
        for raw in res:
            line = raw.decode("utf-8", "replace").strip()
            if not line.startswith("data:"):
                continue
            try:
                event = json.loads(line[5:])
            except ValueError:
                continue
            if isinstance(event, dict) and event.get("type") == "error":
                error = json.dumps(event, ensure_ascii=False)
    return error


def problem_with(record, top_k, model, prompt_same_as, prompt_differs_from):
    """Return (kind, message). kind is None, 'retry' or 'stop'."""
    calls = record["tool_calls"]
    if any(c["name"] == "vector_search" and not c["results"] for c in calls):
        return "retry", "vector_search returned nothing (usually the embedding rate limit)"
    versions = record["versions"]
    if top_k and any(len(c["results"]) > top_k for c in calls):
        return "stop", f"a search returned more than {top_k} chunks: the change is not applied"
    if model and versions["model"] != model:
        return "stop", f"model is {versions['model']}, the baseline used {model}"
    prompt = versions["system_prompt_sha256"]
    if prompt_same_as and prompt != prompt_same_as:
        return "stop", "system prompt differs from the baseline: revert the exercise patch"
    if prompt_differs_from and prompt == prompt_differs_from:
        return "stop", "system prompt is unchanged: the exercise patch is not applied"
    return None, ""


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run", required=True, choices=["before", "after", "exercise_after"])
    p.add_argument("--open-quri", required=True, type=Path, help="path of your open-quri clone")
    p.add_argument("--api", default="http://localhost:8001")
    p.add_argument("--delay", type=float, default=45, help="seconds between questions")
    p.add_argument("--retry-wait", type=float, default=65)
    p.add_argument("--only", nargs="*", help="question ids, e.g. q01")
    p.add_argument("--questions", type=Path, default=HOME / "questions.jsonl")
    p.add_argument("--runs-dir", type=Path, default=HOME / "runs")
    a = p.parse_args(argv)

    trace_file = a.open_quri / "apps/demo-api/data/traces.jsonl"
    out = a.runs_dir / f"{a.run}.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    done = {r["id"] for r in read_jsonl(out)}
    baseline = read_jsonl(a.runs_dir / "before.jsonl")
    if a.run != "before" and not baseline:
        sys.exit("Run --run before first.")
    model = baseline[0]["versions"]["model"] if a.run != "before" else None
    base_prompt = baseline[0]["versions"]["system_prompt_sha256"] if baseline else None
    top_k = 3 if a.run == "after" else 5

    questions = [q for q in read_jsonl(a.questions) if not a.only or q["id"] in a.only]
    todo = [q for q in questions if q["id"] not in done]
    print(f"{a.run}: {len(todo)} to send, {len(done)} already done")
    for n, q in enumerate(todo):
        for attempt in range(1, 4):
            seen = len(read_jsonl(trace_file))
            try:
                error = ask(a.api, q["question"], timeout=300)
            except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
                error = str(exc)
            found = None
            for _ in range(20):
                new = [r for r in read_jsonl(trace_file)[seen:] if r["question"] == q["question"]]
                if new or error:
                    found = new[-1] if new else None
                    break
                time.sleep(0.5)
            if found and not error:
                kind, why = problem_with(
                    found, top_k, model,
                    base_prompt if a.run != "exercise_after" else None,
                    base_prompt if a.run == "exercise_after" else None,
                )
            else:
                kind, why = "retry", error or "no trace line (is QURI_TRACE=1 set?)"
            if kind == "stop":
                sys.exit(f"{q['id']}: {why}")
            if kind is None:
                with out.open("a", encoding="utf-8") as f:
                    f.write(json.dumps({"id": q["id"], **found}, ensure_ascii=False) + "\n")
                u = found["usage"]
                print(f"{q['id']}  {found['elapsed_s']}s  in {u['input_tokens']}  out {u['output_tokens']}")
                break
            print(f"{q['id']} attempt {attempt} failed: {why}")
            if attempt == 3:
                sys.exit("Stopped. Wait (or try tomorrow) and run the same command again to resume.")
            time.sleep(a.retry_wait)
        if n + 1 < len(todo):
            time.sleep(a.delay)
    print(f"saved {out}")


if __name__ == "__main__":
    main()
