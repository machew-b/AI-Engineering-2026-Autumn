# lambda/index.py (Homework 7, Advanced 1: Gemini API instead of Amazon Bedrock)
#
# The frontend contract is unchanged: POST {message, conversationHistory} ->
# {success, response, conversationHistory}. Only the model call differs.
# Bedrock invoke_model + IAM role  ->  Gemini generateContent + x-goog-api-key.
import json
import os
import time
import urllib.error
import urllib.request

import boto3

# Model name, set by Terraform through model_id = "gemini-3.5-flash-lite"
MODEL_ID = os.environ.get("MODEL_ID", "gemini-3.5-flash-lite")

# ARN of the Secrets Manager secret that holds the Gemini API key.
# The key itself is never in the code, the environment or Terraform state.
GEMINI_SECRET_ARN = os.environ.get("GEMINI_SECRET_ARN", "")

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

# Lambda times out at 30 s and API Gateway at 29 s, so wait for Gemini less than that.
GEMINI_TIMEOUT_SECONDS = 25

# Number of tries per request. 1 = no retry. Raise it (for example to 3) only if
# 429 or 503 errors are seen in the logs; see answer.md, Advanced 1.
GEMINI_MAX_ATTEMPTS = 1
RETRYABLE_STATUS = (429, 500, 503)

# Limits per request (keeps the cost of a call bounded)
MAX_MESSAGE_CHARS = 4000     # characters in one message
MAX_HISTORY_MESSAGES = 20    # messages of history sent to the model (oldest dropped first)

# Generation settings. Same values as the Bedrock version (inferenceConfig).
MAX_OUTPUT_TOKENS = 512
TEMPERATURE = 0.7
TOP_P = 0.9

# HTTP headers returned to the browser (CORS)
RESPONSE_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
    "Access-Control-Allow-Methods": "OPTIONS,POST"
}

# The API key is read once per warm Lambda instance and cached here
gemini_api_key = None


class BadRequest(Exception):
    """The request from the browser is wrong (HTTP 400)."""


class GeminiError(Exception):
    """Gemini answered with an HTTP error, or could not be reached (status 0)."""

    def __init__(self, status, detail):
        super().__init__(f"Gemini HTTP {status}: {detail}")
        self.status = status
        self.detail = detail


def make_response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": RESPONSE_HEADERS,
        "body": json.dumps(body)
    }


# Check the request body and pull out the message and the conversation history
def parse_request(event):
    try:
        body = json.loads(event.get('body') or '')
    except json.JSONDecodeError:
        raise BadRequest("request body must be JSON")
    if not isinstance(body, dict):
        raise BadRequest("request body must be a JSON object")

    message = body.get('message')
    if not isinstance(message, str) or not message.strip():
        raise BadRequest("message must be a non-empty string")
    if len(message) > MAX_MESSAGE_CHARS:
        raise BadRequest(f"message must be at most {MAX_MESSAGE_CHARS} characters")

    conversation_history = body.get('conversationHistory', [])
    if not isinstance(conversation_history, list):
        raise BadRequest("conversationHistory must be a list")
    for msg in conversation_history:
        if (not isinstance(msg, dict)
                or msg.get("role") not in ("user", "assistant")
                or not isinstance(msg.get("content"), str)
                or len(msg["content"]) > MAX_MESSAGE_CHARS):
            raise BadRequest("conversationHistory has an invalid message")

    # Use only the newest MAX_HISTORY_MESSAGES. A conversation must start with
    # the user, so drop any assistant message at the front.
    history = conversation_history[-MAX_HISTORY_MESSAGES:]
    while history and history[0]["role"] != "user":
        history = history[1:]

    return message, history


def get_gemini_api_key():
    # Read the key from Secrets Manager the first time, then reuse it
    global gemini_api_key
    if gemini_api_key is None:
        if not GEMINI_SECRET_ARN:
            raise Exception("GEMINI_SECRET_ARN is not set")
        secrets = boto3.client("secretsmanager")
        gemini_api_key = secrets.get_secret_value(SecretId=GEMINI_SECRET_ARN)["SecretString"].strip()
    return gemini_api_key


def build_gemini_request(messages):
    # Gemini names differ from the frontend contract only on the wire:
    #   messages -> contents, content -> parts[].text, assistant -> model
    #   inferenceConfig/maxTokens -> generationConfig/maxOutputTokens
    contents = []
    for msg in messages:
        contents.append({
            "role": "model" if msg["role"] == "assistant" else "user",
            "parts": [{"text": msg["content"]}]
        })
    return {
        "contents": contents,
        "generationConfig": {
            "maxOutputTokens": MAX_OUTPUT_TOKENS,
            "temperature": TEMPERATURE,
            "topP": TOP_P
        }
    }


def call_gemini(payload):
    # One generateContent call. The key goes in a header, never in the URL, so it is not logged.
    url = GEMINI_URL.format(model=MODEL_ID)
    data = json.dumps(payload).encode("utf-8")
    last_error = None
    for attempt in range(1, GEMINI_MAX_ATTEMPTS + 1):
        request = urllib.request.Request(
            url,
            data=data,
            method="POST",
            headers={
                "Content-Type": "application/json",
                "x-goog-api-key": get_gemini_api_key()
            }
        )
        try:
            with urllib.request.urlopen(request, timeout=GEMINI_TIMEOUT_SECONDS) as response:
                return json.loads(response.read())
        except urllib.error.HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")[:500]
            last_error = GeminiError(error.code, detail)
        except (urllib.error.URLError, TimeoutError) as error:
            last_error = GeminiError(0, str(error)[:500])
        print(f"Gemini call failed (attempt {attempt}/{GEMINI_MAX_ATTEMPTS}):", last_error)
        if last_error.status in RETRYABLE_STATUS and attempt < GEMINI_MAX_ATTEMPTS:
            time.sleep(2 ** (attempt - 1))   # 1 s, then 2 s
            continue
        break
    raise last_error


def extract_text(response_body):
    # candidates[0].content.parts[*].text. A blocked or empty answer has no parts.
    candidates = response_body.get("candidates") or []
    parts = []
    if candidates:
        parts = (candidates[0].get("content") or {}).get("parts") or []
    text = "".join(part.get("text", "") for part in parts if isinstance(part, dict))
    if not text.strip():
        finish = candidates[0].get("finishReason") if candidates else None
        feedback = response_body.get("promptFeedback")
        raise Exception(f"No response content from the model (finishReason={finish}, promptFeedback={feedback})")
    return text


def lambda_handler(event, context):
    try:
        # The event holds the sign-in token and the email address, so it is not logged as is.
        message, conversation_history = parse_request(event)

        print("Processing message:", message)
        print("Using model:", MODEL_ID)

        messages = conversation_history.copy()
        messages.append({"role": "user", "content": message})

        request_payload = build_gemini_request(messages)
        print("Calling Gemini generateContent with payload:", json.dumps(request_payload, ensure_ascii=False))

        response_body = call_gemini(request_payload)
        # usageMetadata has promptTokenCount and candidatesTokenCount (the token counts)
        print("Gemini response:", json.dumps(response_body, default=str, ensure_ascii=False))

        assistant_response = extract_text(response_body)

        messages.append({"role": "assistant", "content": assistant_response})

        return make_response(200, {
            "success": True,
            "response": assistant_response,
            "conversationHistory": messages
        })

    except BadRequest as error:
        print("Bad request:", str(error))
        return make_response(400, {"success": False, "error": str(error)})

    except GeminiError as error:
        # Details only in the log. A 429 from Gemini is passed on as 429 so it can be told apart from a bug.
        print("Error:", str(error))
        if error.status == 429:
            return make_response(429, {"success": False, "error": "The model is busy or over its quota. Try again later."})
        return make_response(500, {"success": False, "error": "Internal server error"})

    except Exception as error:
        print("Error:", str(error))
        return make_response(500, {"success": False, "error": "Internal server error"})
