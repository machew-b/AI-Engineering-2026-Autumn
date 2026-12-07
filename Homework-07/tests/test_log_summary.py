"""Tests for tools/log_summary.py on SYNTHETIC log lines (made up for the test, not real output)."""
import log_summary

LOGS = """\
2026-12-07T01:00:00 2026/12/07/[1]aaaa Using model: us.amazon.nova-lite-v1:0
2026-12-07T01:00:00 2026/12/07/[1]aaaa Bedrock response: {"output": {}, "stopReason": "end_turn", "usage": {"inputTokens": 20, "outputTokens": 60, "totalTokens": 80}}
2026-12-07T01:00:01 2026/12/07/[1]aaaa REPORT RequestId: r1\tDuration: 900.00 ms\tBilled Duration: 901 ms\tMemory Size: 128 MB\tMax Memory Used: 90 MB\tInit Duration: 400.00 ms
2026-12-07T01:00:05 2026/12/07/[1]aaaa Using model: us.amazon.nova-lite-v1:0
2026-12-07T01:00:05 2026/12/07/[1]aaaa Bedrock response: {"stopReason": "end_turn", "usage": {"inputTokens": 40, "outputTokens": 100}}
2026-12-07T01:00:06 2026/12/07/[1]aaaa REPORT RequestId: r2\tDuration: 700.00 ms\tBilled Duration: 700 ms\tMemory Size: 128 MB\tMax Memory Used: 91 MB
2026-12-07T01:00:09 2026/12/07/[2]bbbb Using model: us.amazon.nova-micro-v1:0
2026-12-07T01:00:09 2026/12/07/[2]bbbb Bedrock response: {"stopReason": "max_tokens", "usage": {"inputTokens": 30, "outputTokens": 128}}
2026-12-07T01:00:10 2026/12/07/[2]bbbb REPORT RequestId: r3\tDuration: 300.50 ms\tBilled Duration: 301 ms\tMemory Size: 128 MB\tMax Memory Used: 80 MB
2026-12-07T01:00:12 2026/12/07/[2]bbbb Error: ThrottlingException
"""


def test_per_version_numbers():
    versions = log_summary.parse(LOGS.splitlines())
    one, two = versions["1"], versions["2"]
    assert one["reports"] == 2 and len(one["cold_ms"]) == 1 and one["warm_ms"] == [700.0]
    assert one["in_tokens"] == [20, 40] and one["out_tokens"] == [60, 100]
    assert dict(one["models"]) == {"us.amazon.nova-lite-v1:0": 2}
    assert dict(two["stop"]) == {"max_tokens": 1} and two["errors"] == 1
    assert two["warm_ms"] == [300.5]


def test_report_text():
    text = log_summary.summarize(log_summary.parse(LOGS.splitlines()))
    assert "version 1" in text and "version 2" in text
    assert "cold starts: 1" in text
    assert "input mean 30.0, output mean 80.0" in text


def test_gemini_lines():
    lines = ['x 2026/12/07/[3]cc Gemini response: {"candidates": [{"finishReason": "STOP"}], "usageMetadata": {"promptTokenCount": 11, "candidatesTokenCount": 22}}']
    entry = log_summary.parse(lines)["3"]
    assert entry["in_tokens"] == [11] and entry["out_tokens"] == [22] and dict(entry["stop"]) == {"STOP": 1}


def test_empty_input():
    assert log_summary.summarize(log_summary.parse(["nothing useful"])) == "no recognizable simplechat log lines"
