import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import check_submission  # noqa: E402
import report  # noqa: E402
import run_questions  # noqa: E402

HW = Path(__file__).resolve().parent.parent


def record(qid="q01", seconds=2.0, tokens=100, chunks=5, model="m", prompt="p"):
    result = {"block_id": "abcdef0123", "title": "t", "excerpt": "SECRET-EXCERPT"}
    return {
        "id": qid, "question": "?", "answer": "SECRET-ANSWER", "elapsed_s": seconds,
        "usage": {"input_tokens": tokens, "output_tokens": 10},
        "versions": {"model": model, "system_prompt_sha256": prompt},
        "tool_calls": [{"name": "vector_search", "args": {"query": "x"}, "results": [result] * chunks}],
        "answer_basis": {"declared": False}, "citations": [],
    }


def rating(mark, category=""):
    return {"q01": {"id": "q01", "rating": mark, "category": category}}


def test_questions_are_complete_and_unique():
    rows = [json.loads(x) for x in (HW / "questions.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(rows) >= 20
    assert len({r["id"] for r in rows}) == len(rows) == len({r["question"] for r in rows})
    assert all(r[k] for r in rows for k in ("question", "expected", "source", "criterion"))


def test_compare_totals_and_newly_wrong_without_leaking_text():
    text = report.compare([record()], [record(seconds=1.0, tokens=60, chunks=3)],
                          rating("○"), rating("×", "needed chunk not retrieved"))
    assert "| Input tokens | 100 | 60 | -40.0% |" in text
    assert "Newly ×: q01" in text
    assert "needed chunk not retrieved: 1" in text
    assert "SECRET" not in text


def test_compare_gives_no_counts_without_ratings():
    text = report.compare([record()], [record()], {}, {})
    assert "Ratings are not complete" in text
    assert "| ○ |" not in text


def test_compare_needs_a_shared_question():
    with pytest.raises(SystemExit):
        report.compare([record("q01")], [record("q02")], {}, {})


@pytest.mark.parametrize("rec,args,kind", [
    (record(chunks=0), (5, None, None, None), "retry"),
    (record(chunks=5), (3, None, None, None), "stop"),
    (record(model="other"), (5, "m", None, None), "stop"),
    (record(prompt="new"), (5, "m", "p", None), "stop"),
    (record(prompt="p"), (5, "m", None, "p"), "stop"),
    (record(chunks=3), (3, "m", "p", None), None),
])
def test_run_guards(rec, args, kind):
    assert run_questions.problem_with(rec, *args)[0] == kind


def test_check_finds_keys_raw_traces_and_markers(tmp_path):
    (tmp_path / "answer.md").write_text("TODO" + "(live)", encoding="utf-8")
    (tmp_path / "note.txt").write_text("AIza" + "a" * 35, encoding="utf-8")
    (tmp_path / "traces.jsonl").write_text("{}", encoding="utf-8")
    leaks, todo = check_submission.check(tmp_path)
    assert len(leaks) == 2 and len(todo) == 1
