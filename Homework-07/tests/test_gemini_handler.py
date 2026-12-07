"""Offline tests for the Advanced 1 Lambda handler (simplechat-changes/advanced1/index.py).

Nothing here calls Gemini or AWS: urllib's urlopen and boto3 are replaced by fakes.
"""
import importlib.util
import io
import json
import sys
import types
import urllib.error
from pathlib import Path

import pytest

HANDLER = Path(__file__).resolve().parent.parent / "simplechat-changes" / "advanced1" / "index.py"
FAKE_KEY = "test-key-not-real-0123456789"


class FakeSecrets:
    def __init__(self):
        self.calls = 0

    def get_secret_value(self, SecretId):
        self.calls += 1
        return {"SecretString": FAKE_KEY + "\n"}


class FakeResponse:
    def __init__(self, body):
        self._body = json.dumps(body).encode()

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def gemini_ok(text="Hello there.", prompt_tokens=7, output_tokens=3):
    return {
        "candidates": [{"content": {"role": "model", "parts": [{"text": text}]}, "finishReason": "STOP"}],
        "usageMetadata": {"promptTokenCount": prompt_tokens, "candidatesTokenCount": output_tokens,
                          "totalTokenCount": prompt_tokens + output_tokens},
    }


def http_error(code, body="{}"):
    return urllib.error.HTTPError("https://example.invalid", code, "err", {}, io.BytesIO(body.encode()))


@pytest.fixture
def handler(monkeypatch):
    secrets = FakeSecrets()
    fake_boto3 = types.SimpleNamespace(client=lambda name, **kw: secrets)
    monkeypatch.setitem(sys.modules, "boto3", fake_boto3)
    monkeypatch.setenv("GEMINI_SECRET_ARN", "arn:aws:secretsmanager:us-east-1:ACCOUNT:secret:test")
    monkeypatch.setenv("MODEL_ID", "gemini-test-model")
    spec = importlib.util.spec_from_file_location("simplechat_gemini_index", HANDLER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.secrets = secrets
    module.sent = []

    def install(*outcomes):
        queue = list(outcomes)

        def fake_urlopen(request, timeout=None):
            module.sent.append(request)
            outcome = queue.pop(0)
            if isinstance(outcome, Exception):
                raise outcome
            return FakeResponse(outcome)

        monkeypatch.setattr(module.urllib.request, "urlopen", fake_urlopen)

    module.install = install
    monkeypatch.setattr(module.time, "sleep", lambda s: None)
    return module


def event(message="hi", history=None):
    body = {"message": message}
    if history is not None:
        body["conversationHistory"] = history
    return {"body": json.dumps(body)}


def test_success_keeps_the_frontend_contract(handler):
    handler.install(gemini_ok("Konnichiwa."))
    result = handler.lambda_handler(event("hi", [{"role": "user", "content": "a"}, {"role": "assistant", "content": "b"}]), None)
    body = json.loads(result["body"])
    assert result["statusCode"] == 200
    assert body["success"] is True and body["response"] == "Konnichiwa."
    assert body["conversationHistory"] == [
        {"role": "user", "content": "a"}, {"role": "assistant", "content": "b"},
        {"role": "user", "content": "hi"}, {"role": "assistant", "content": "Konnichiwa."}]


def test_request_is_converted_to_gemini_format(handler):
    handler.install(gemini_ok())
    handler.lambda_handler(event("third", [{"role": "user", "content": "first"}, {"role": "assistant", "content": "second"}]), None)
    request = handler.sent[0]
    payload = json.loads(request.data)
    assert [c["role"] for c in payload["contents"]] == ["user", "model", "user"]
    assert payload["contents"][2]["parts"] == [{"text": "third"}]
    assert payload["generationConfig"] == {"maxOutputTokens": 512, "temperature": 0.7, "topP": 0.9}
    assert "messages" not in payload and "inferenceConfig" not in payload


def test_url_and_key_header(handler):
    handler.install(gemini_ok())
    handler.lambda_handler(event(), None)
    request = handler.sent[0]
    assert request.full_url.endswith("/models/gemini-test-model:generateContent")
    assert request.get_method() == "POST"
    assert request.get_header("X-goog-api-key") == FAKE_KEY       # stripped of the trailing newline
    assert FAKE_KEY not in request.full_url                        # never in the URL


def test_key_is_not_logged_and_is_cached(handler, capsys):
    handler.install(gemini_ok(), gemini_ok())
    handler.lambda_handler(event(), None)
    handler.lambda_handler(event(), None)
    assert handler.secrets.calls == 1
    out = capsys.readouterr().out
    assert FAKE_KEY not in out
    assert "Using model: gemini-test-model" in out and "Gemini response:" in out and "promptTokenCount" in out


def test_leading_assistant_message_in_history_is_dropped(handler):
    handler.install(gemini_ok())
    handler.lambda_handler(event("q", [{"role": "assistant", "content": "x"}, {"role": "user", "content": "y"}]), None)
    roles = [c["role"] for c in json.loads(handler.sent[0].data)["contents"]]
    assert roles[0] == "user"


@pytest.mark.parametrize("bad", [
    {"body": "not json"},
    {"body": json.dumps([1])},
    {"body": json.dumps({"message": "  "})},
    {"body": json.dumps({"message": "x" * 4001})},
    {"body": json.dumps({"message": "ok", "conversationHistory": "no"})},
    {"body": json.dumps({"message": "ok", "conversationHistory": [{"role": "system", "content": "x"}]})},
])
def test_bad_requests_return_400_without_calling_gemini(handler, bad):
    handler.install()
    result = handler.lambda_handler(bad, None)
    assert result["statusCode"] == 400
    assert handler.sent == []


def test_429_is_passed_on_as_429(handler):
    handler.install(http_error(429, '{"error": {"status": "RESOURCE_EXHAUSTED"}}'))
    result = handler.lambda_handler(event(), None)
    assert result["statusCode"] == 429
    assert "RESOURCE_EXHAUSTED" not in result["body"]            # details stay in the log


def test_server_error_is_500_with_no_retry_by_default(handler):
    handler.install(http_error(503))
    result = handler.lambda_handler(event(), None)
    assert result["statusCode"] == 500
    assert len(handler.sent) == 1


def test_retry_when_enabled(handler, monkeypatch):
    monkeypatch.setattr(handler, "GEMINI_MAX_ATTEMPTS", 3)
    handler.install(http_error(503), http_error(429), gemini_ok("third time"))
    result = handler.lambda_handler(event(), None)
    assert result["statusCode"] == 200 and json.loads(result["body"])["response"] == "third time"
    assert len(handler.sent) == 3


def test_retry_gives_up_and_does_not_retry_client_errors(handler, monkeypatch):
    monkeypatch.setattr(handler, "GEMINI_MAX_ATTEMPTS", 3)
    handler.install(http_error(400))
    assert handler.lambda_handler(event(), None)["statusCode"] == 500
    assert len(handler.sent) == 1                                  # 400 is not retried
    handler.sent.clear()
    handler.install(http_error(503), http_error(503), http_error(503))
    assert handler.lambda_handler(event(), None)["statusCode"] == 500
    assert len(handler.sent) == 3


def test_network_error_is_500(handler):
    handler.install(urllib.error.URLError("connection refused"))
    assert handler.lambda_handler(event(), None)["statusCode"] == 500


@pytest.mark.parametrize("body", [
    {},
    {"candidates": []},
    {"candidates": [{"finishReason": "SAFETY"}]},
    {"candidates": [{"content": {"parts": [{"text": "   "}]}}]},
    {"promptFeedback": {"blockReason": "SAFETY"}},
])
def test_empty_or_blocked_answer_is_500(handler, body):
    handler.install(body)
    assert handler.lambda_handler(event(), None)["statusCode"] == 500


def test_multiple_parts_are_joined(handler):
    handler.install({"candidates": [{"content": {"parts": [{"text": "Hel"}, {"text": "lo"}]}}]})
    assert json.loads(handler.lambda_handler(event(), None)["body"])["response"] == "Hello"


def test_missing_secret_arn_is_500(handler, monkeypatch):
    monkeypatch.setattr(handler, "GEMINI_SECRET_ARN", "")
    handler.install(gemini_ok())
    assert handler.lambda_handler(event(), None)["statusCode"] == 500
