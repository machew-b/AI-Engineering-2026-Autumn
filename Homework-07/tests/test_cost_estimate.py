import pytest

import cost_estimate


def test_lecture_slide_example():
    # Lecture 7 slide 95: 20,000 questions, 2,000 input and 500 output tokens, $0.06 / $0.24 -> $4.80
    parts = cost_estimate.estimate(20000, 2000, 500)
    assert parts["model input"] == pytest.approx(2.40)
    assert parts["model output"] == pytest.approx(2.40)
    assert parts["model input"] + parts["model output"] == pytest.approx(4.80)


def test_quiz_5_ratio_is_88x():
    # slide 98: (4.40 + 22.00) / (0.06 + 0.24) = 88
    assert (4.40 + 22.00) / (0.06 + 0.24) == pytest.approx(88)


def test_scaling_is_linear_in_calls():
    a = cost_estimate.estimate(1000, 100, 100)["TOTAL"]
    b = cost_estimate.estimate(10000, 100, 100)["TOTAL"]
    assert b == pytest.approx(a * 10)


def test_micro_is_cheaper_than_lite():
    lite = cost_estimate.estimate(20000, 2000, 500, model="nova-lite")["TOTAL"]
    micro = cost_estimate.estimate(20000, 2000, 500, model="nova-micro")["TOTAL"]
    assert micro < lite


def test_app_parts_by_hand():
    parts = cost_estimate.estimate(1_000_000, 0, 0, lambda_ms=1000, memory_mb=1024, log_kb_per_call=0)
    assert parts["Lambda requests"] == pytest.approx(0.20)
    assert parts["Lambda duration"] == pytest.approx(1_000_000 * 1 * 1 * 0.0000166667)
    assert parts["API Gateway calls"] == pytest.approx(3.50)


def test_cli_requires_tokens(capsys):
    with pytest.raises(SystemExit):
        cost_estimate.main([])


def test_cli_scenarios(capsys):
    cost_estimate.main(["--scenarios"])
    out = capsys.readouterr().out
    assert "20,000 calls/month" in out and "ASSUMPTIONS" in out
