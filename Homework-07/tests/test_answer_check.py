"""Tests for tools/answer_check.py on SYNTHETIC saved responses."""
import json

import answer_check


def save(folder, n, version, status, text):
    body = json.dumps({"success": status == 200, "response": text})
    (folder / f"resp_{n}.json").write_text(json.dumps({"statusCode": status, "body": body}))
    (folder / f"ver_{n}.txt").write_text(version + "\n")


def test_groups_by_version_and_flags_long_answers(tmp_path):
    save(tmp_path, 1, "1", 200, "One. Two. Three. Four.")
    save(tmp_path, 2, "2", 200, "Short answer.")
    save(tmp_path, 3, "2", 200, "Two sentences. Fine.")
    save(tmp_path, 4, "2", 500, "")
    rows = answer_check.load(tmp_path)
    assert [r["version"] for r in rows] == ["1", "2", "2", "2"]
    text = answer_check.report(rows, 2)
    assert "version 1: 1 calls, 0 failed" in text
    assert "answers over 2 sentences: 1 [1]" in text
    assert "version 2: 3 calls, 1 failed" in text


def test_sentence_counter():
    assert answer_check.sentences("A. B! C?") == 3
    assert answer_check.sentences("  ") == 0


def test_empty_folder(tmp_path):
    assert answer_check.report(answer_check.load(tmp_path), 2) == "no saved answers found"
