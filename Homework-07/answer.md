# Lecture 7 Answer

Course: AI Engineering Practice Course 2026 (Matsuo-Iwasawa Lab, UTokyo)
Submission: this repository (`machew-b/AI-Engineering-2026-Autumn`), folder `Homework-07`
Level attempted: **Advanced** (Advanced 1 and Advanced 2, after Basic and Implementation, because the slides ask for the four levels in order)

> Status of this file: complete. Every level (Basic, Implementation, Advanced 1, Advanced 2-1 and 2-2) and the cleanup are done and recorded from my own runs in my own AWS account.
> Predictions are labeled as predictions. Where something went wrong or I am not sure, the text says so.

## Exercise

The exercise deploys the course's `simplechat` app (CloudFront, S3, Cognito, API Gateway, Lambda, Bedrock Nova Lite, CloudWatch Logs) to my own AWS account with Terraform, after reading the plan.
The Preparation and STEP 6 of the slides (Sync fork, the `lec07` branch, the pull request) are done in a fork of the course repo in Codespaces for the AWS work only; the write-up is submitted from this standalone repo's `main`, as in Homeworks 1 to 6.
The course files were used at the tag `lec07-start` (commit `b2da2ad`); its `simplechat` and `lectures/07` files are identical to the newest course commit I looked at (`5457dff`).
No account ID, email address, public URL, password or key is in this folder; `tools/check_submission.py` checks that before I push.

- **STEP 3 final plan line:** `Plan: 36 to add, 0 to change, 0 to destroy.` This is the count the course text gives for one email. `terraform validate` said `Success! The configuration is valid.` (AWS provider 6.73.0), and the provider is limited to my account with `allowed_account_ids`.
- **STEP 3 `aws_lambda_function.chat` block** (account IDs and emails redacted with the course's `sed` command; I checked the function name, runtime, `MODEL_ID`, `SHARED_BEDROCK_ROLE_ARN` and timeout):

```text
# aws_lambda_function.chat will be created
+ resource "aws_lambda_function" "chat" {
    + filename                       = "./.build/chat_lambda.zip"
    + function_name                  = "simplechat-chat"
    + handler                        = "index.lambda_handler"
    + memory_size                    = 128
    + package_type                   = "Zip"
    + publish                        = false
    + reserved_concurrent_executions = -1
    + runtime                        = "python3.14"
    + source_code_hash               = "97za2F2JQ5p2DkQFhVZZKgsRebHPG5rElraaqnXIPoM="
    + timeout                        = 30
    + environment {
        + variables = {
            + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
            + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
          }
      }
    (other attributes are "known after apply", omitted here)
  }
```

- **STEP 4 final apply line:** `Apply complete! Resources: 36 added, 0 changed, 0 destroyed.` The CloudFront distribution took 2 minutes 49 seconds to create.
- **STEP 4 `cloudfront_distribution_id`:** `E17BSZ3F4F4PRP`
- **STEP 5 unauthenticated API result (first curl line):** `HTTP/2 401`. API Gateway refused the call because there was no sign-in token, and Lambda did not run.
- **STEP 5 Lambda logs** (filtered with `?"Using model" ?"Bedrock response" ?REPORT ?Switching ?Error`; the long CDN answer text is shortened with `[...]`, everything else is as logged):

```text
08:43:09.148 [$LATEST]  Using model: us.amazon.nova-lite-v1:0
08:43:10.619 [$LATEST]  Switching to the shared Bedrock role (temporary, for lecture 7): arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock
08:43:12.110 [$LATEST]  Bedrock response: {... "stopReason": "end_turn", "usage": {"inputTokens": 11, "outputTokens": 60, "totalTokens": 71, ...}}
08:43:12.112 [$LATEST]  REPORT ... Duration: 4706.14 ms  Billed Duration: 5031 ms  Memory Size: 128 MB  Max Memory Used: 92 MB  Init Duration: 323.95 ms
08:43:21.826 [$LATEST]  Using model: us.amazon.nova-lite-v1:0
08:43:24.276 [$LATEST]  Bedrock response: {... [...] "stopReason": "max_tokens", "usage": {"inputTokens": 95, "outputTokens": 512, "totalTokens": 607, ...}}
08:43:24.278 [$LATEST]  REPORT ... Duration: 2451.98 ms  Billed Duration: 2452 ms  Memory Size: 128 MB  Max Memory Used: 92 MB
```

- **Observations and questions** (the first four come from reading the Terraform and the Lambda source, not from running anything):
  - The browser can reach only CloudFront. The S3 bucket blocks all public access and its policy allows `s3:GetObject` only to the CloudFront service principal when `AWS:SourceArn` is this distribution (origin access control with SigV4), so the bucket cannot be read directly.
  - CloudFront has no sign-in of its own, so anyone who has the URL can load the page and its `config.js` (API URL, user pool ID and client ID). Those values are not secret; the protection is on the API. A missing path returns `index.html` with status 200 (custom error responses for 403 and 404), so a typo in the URL still shows the app shell.
  - `chat_lambda_bedrock` allows `bedrock:InvokeModel` and `bedrock:InvokeModelWithResponseStream` on resource `*`, so the Lambda could call any Bedrock model, not only Nova Lite. The slide says to stop on a broad permission; this one is the course's baseline and the account's own permissions limit the models, so I did not change it, but a tighter policy would list the inference profile and model ARNs. The Gemini phase of Advanced 1 removes it altogether, which shows the narrow version (one action on one secret).
  - The shared Bedrock role (`shared_bedrock_role_arn`) adds an `sts:AssumeRole` statement and an environment variable. It is temporary and expires after the homework deadline, so anything that depends on it is not a design to copy.
  - **Which Bedrock path answered (from the logs):** my own account first, then the shared role. My account's Bedrock returned the "too many tokens per day" `ThrottlingException` when I tried the CLI test in STEP 2 (my own account has no daily token allowance yet). In the Lambda, the first request printed `Using model`, then 1.5 seconds later `Switching to the shared Bedrock role`, then the answer 1.5 seconds after that. That is the course's temporary fallback. The second request, on the same warm instance, printed no `Switching` line and went straight to the shared role, which matches "a warm instance keeps using the shared role".
  - The first request took 4,706 ms against 2,452 ms for the second. The first one includes a cold start (324 ms of initialization), one failed call to my own account and the switch. The second answer was 512 tokens, so the 2.4 s is mostly generation time.
  - The sign-in email with the temporary password arrived and I signed in and set a new password. The Cognito invitation is sent only to the one address in `allowed_emails`.
  - The log stream name shows `[$LATEST]`, because the function is not published (`publish = false`). That changes in Advanced 2, where each version gets its own number.

## Homework

- **Levels completed:** all four, in order. Basic and Implementation on December 7, 2026; Advanced 1 on December 14 and 15; Advanced 2-1 and 2-2 on December 19 and 20; cleanup on December 20, 2026. The work is late (the due date was December 7) and is spread over several days because my AWS sign-in expired twice while a Codespace sat idle and I later moved to my own PC.
- **Work performed:**
  1. Read the Lecture 7 slides and `lectures/07/problem.md`; read every `simplechat` file the homework touches (`lambda.tf`, `api_gateway.tf`, `cognito.tf`, `frontend_hosting.tf`, `variables.tf`, `outputs.tf`, `index.py`).
  2. Wrote every change as a patch or file in `simplechat-changes/` and checked, offline, that each applies to `lec07-start` and that the resulting Terraform files parse (`results/offline_checks.txt`). `terraform validate` was not run offline (it needs the AWS provider); it runs in STEP 3.
  3. Wrote and tested the helper tools (`tools/`, 45 offline tests): log summary per Lambda version, the canary loop and answer check, the cost estimate, a redaction script and a leak check.
  4. Ran the live steps in my account in order. Done: Exercise STEP 1 to STEP 5, Basic and Implementation (December 7, 2026), then Advanced 1 (December 14 and 15), all in a GitHub Codespace on the course tag. Then Advanced 2 and the cleanup (December 19 and 20), from my own Windows PC in Git Bash with a fresh clone of the course repo at `lec07-start`, because the Codespace hit its monthly limit. The Terraform state is in S3, so both machines saw the same deployment.
- **Where I used AI and what I verified myself:** see "Use of AI tools" at the end.

### Basic

- **Time, model, token counts and execution time from the logs** (`tools/log_summary.py` on the logs of the two questions I asked in the browser; both calls went to `us.amazon.nova-lite-v1:0`):

| | Question 1: "Tell me the story of Momotaro in three lines." | Question 2: "Explain what a CDN, an API gateway and a Lambda function each do in a web app." |
|---|---|---|
| Time (UTC) | 08:43:09 | 08:43:21 |
| Input tokens | 11 | 95 (it includes the first question and answer as history) |
| Output tokens | 60 | 512 |
| Stop reason | `end_turn` | `max_tokens` (the answer was cut off in the middle of the summary) |
| Lambda duration | 4,706 ms (cold start) | 2,452 ms (warm) |
| Billed duration | 5,031 ms | 2,452 ms |
| Memory used | 92 MB of 128 MB | 92 MB of 128 MB |

  Means over the two calls: 53 input tokens and 286 output tokens. Output tokens are the cost: they are 4 times the input price per token, and one long question produced 512 of them. The 512 limit (`maxTokens`) stopped that answer, so a tight limit protects the bill but can cut an answer short. That is the thing the Implementation step changes.
- **Who can do what** (from the Terraform; what I checked myself is in the paragraph under the table):

| Question | Answer | Where it comes from |
|---|---|---|
| Who can see the page? | Anyone with the CloudFront URL (HTTPS only). The files are public through CloudFront only, never directly from S3. | `frontend_hosting.tf`: public access block, OAC, `redirect-to-https`, no viewer authentication |
| Who can call the API? | `POST /chat` needs a valid Cognito ID token in the `Authorization` header; without it API Gateway answers 401 and Lambda does not run. `OPTIONS` (CORS preflight) needs no token. | `api_gateway.tf`: `COGNITO_USER_POOLS` authorizer on `POST`, `NONE` on `OPTIONS` |
| Who can sign up? | Nobody. Only the addresses in `allowed_emails` exist as users, created by Terraform with a temporary password. | `cognito.tf`: `allow_admin_create_user_only = true`; the app client allows only SRP sign-in and refresh |
| What requires login? | Asking a question (the API). Loading the page does not. | the two rows above |

  What I saw myself: in a private window the CloudFront page loads without signing in and shows only Email, Password, Sign in and "Forgot your password?". There is no Create Account option, which fits `allow_admin_create_user_only = true`. The unauthenticated `curl` to the chat API got `HTTP/2 401`.
- **Architecture roles mapped to `terraform state list`** (36 managed resources, the same number as the apply, plus 8 `data.` lookups that create nothing):

| Role in the slides | Service | Resources in my `terraform state list` |
|---|---|---|
| CDN | CloudFront | `aws_cloudfront_distribution.website`, `aws_cloudfront_origin_access_control.website` (2) |
| Static files | S3 | `aws_s3_bucket.website`, `_cors_configuration`, `_policy`, `_public_access_block`; objects `index_html`, `config_js` and two `frontend[...]` files, one CSS and one JS (8) |
| Sign-in | Cognito | `aws_cognito_user_pool.chatbot`, `aws_cognito_user_pool_client.chatbot`, `aws_cognito_user.allowed[0]` (3) |
| API entry | API Gateway | `rest_api`, `resource.chat`, `authorizer.cognito`, `method.chat_post`, `integration.chat_post`, the `options` method, integration, method response and integration response for `chat` and `root`, `gateway_response.cors` for 4XX and 5XX, `deployment`, `stage.prod` (17) |
| Request handling | Lambda | `aws_lambda_function.chat`, `aws_lambda_permission.api_gateway`, `aws_iam_role.chat_lambda`, `aws_iam_role_policy.chat_lambda_bedrock`, `aws_iam_role_policy_attachment.chat_lambda_basic` (5) |
| Answers | Bedrock | no resource; the permission is in `chat_lambda_bedrock`, the model in the `MODEL_ID` variable |
| Logs | CloudWatch Logs | `aws_cloudwatch_log_group.chat_lambda` (1) |

  The counts add up to 2 + 8 + 3 + 17 + 5 + 1 = 36.

- **Monthly estimate.** Usage assumed as in the slides: 100 users x 10 questions x 20 days = 20,000 calls a month. Formula: calls x (input tokens x input rate + output tokens x output rate), plus the other services. All figures are USD **before any free-tier discount**; rates are in `tools/cost_estimate.py` with their sources (Nova Lite $0.06 in / $0.24 out per 1M tokens from slide 95; Lambda, API Gateway from the AWS pricing pages read on December 6, 2026; CloudWatch Logs $0.50 per GB is recalled and not re-checked, and is a few cents here).

| Scenario (tokens are assumptions, not measurements) | Model | Lambda | API Gateway | Logs | Total |
|---|---|---|---|---|---|
| A. 150 in / 200 out per call | $1.14 | $0.13 | $0.07 | $0.04 | **$1.38** |
| B. Slide 95 example, 2,000 in / 500 out | $4.80 | $0.13 | $0.07 | $0.04 | **$5.04** |
| C. Scenario B at 10x usage (200,000 calls) | $48.00 | $1.29 | $0.70 | $0.38 | **$50.37** |
| D. Scenario B with Nova Micro ($0.035 / $0.14) | $2.80 | $0.13 | $0.07 | $0.04 | **$3.04** |
| E. **My measured tokens**, 53 in / 286 out, 2,452 ms | $1.44 | $0.11 | $0.07 | $0.04 | **$1.65** |

  What the table says: the model dominates (95% of scenario B); the app around it costs about $0.24 a month at this volume. Output tokens cost four times input tokens, so a long answer matters more than a long question, but a growing conversation history makes every later input longer, which is why B is more realistic than A for a chat that continues.
  Not priced: CloudFront, S3 and Cognito (small for one user and a small UI), data transfer, and the Gemini secret ($0.40 a month while it exists, Advanced 1). The Lambda duration line assumes 3 seconds a call; scenario E uses my logged duration.
  Scenario E comes from `python tools/cost_estimate.py --in-tokens 53 --out-tokens 286 --lambda-ms 2452` (output in `results/live_runs.txt`). Treat it as a rough figure: it rests on only two calls, one answer was cut off at 512 tokens (so the true output would be longer), and a real conversation sends the whole history each time, so input tokens grow with every turn. It is lower than scenario B mainly because my input was tiny (53 against 2,000 tokens).
  The shared Bedrock role answered these calls, so I could not check what a call costs on my own account; the estimate is the price the same tokens would have at the Nova Lite rate.

### Implementation

- **Change and reason:** `maxTokens` in `simplechat/lambda/index.py` from 512 to 128 (`simplechat-changes/implementation/maxtokens-128.patch`). Reason: the slides list generation length as a change whose effect on the same input should be checked; output tokens are the expensive part of a call (4x input); and a cut-off answer is easy to see, so a before/after comparison is unambiguous. It is a different kind of change from Advanced 2's Green changes (a model, a system prompt).
- **Prediction made before running:** the plan changes only `aws_lambda_function.chat` (new `source_code_hash`), `Plan: 0 to add, 1 to change, 0 to destroy.`; on the long question, output tokens stop at 128 and `stopReason` is `max_tokens`, so the answer ends mid-sentence.
  Correction after Basic (written before the Implementation run): the same long question already stopped at the 512-token limit with `max_tokens`, so the answer was already cut off. The comparison is therefore 512 against 128 output tokens, with both answers cut off, and what I expect to see is how much earlier it stops and how much faster and cheaper the call is.
- **Plan differences (final line and changed resources):** `Plan: 0 to add, 1 to change, 0 to destroy.` Only `aws_lambda_function.chat` was updated in place: `source_code_hash` changed from `97za2F…` to `zfhPkz…` and `last_modified` became "known after apply". Nothing else changed, as predicted. `git diff --stat` showed one file, one line. Apply: `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.` (8 seconds).
- **Before/after results for the same question** (I cleared the conversation and asked the Momotaro question, then the CDN question, each time; one call per row of the log):

| | Before (limit 512, Basic) | After (limit 128) | After rollback (limit 512) |
|---|---|---|---|
| CDN question: output tokens | 512 | **128** | 294 on the first try, 466 on the second |
| CDN question: stop reason | `max_tokens` | `max_tokens` | `end_turn` both times |
| CDN question: input tokens (includes the history) | 95 | 108 | 97 and 109 |
| CDN question: warm duration | 2,452 ms | **869 ms** | 2,312 ms and 2,233 ms |
| Momotaro question: output tokens | 60 | 73 | 62 and 74 |
| Momotaro question: duration | 4,706 ms (cold) | 5,615 ms (cold) | 4,880 ms (cold) and 720 ms (warm) |
| Cut off in the browser? | yes | yes: it stopped at "It manages requests by routing them to the" | no (the logs show a normal end) |

  What changed: with the limit at 128 the long answer stopped after 128 tokens and the warm call took 869 ms instead of about 2.3 to 2.5 seconds (2.8 times faster than the 2,452 ms before). The answer is cut off mid-sentence, and the browser shows it with no warning.
  Three things I did not expect or want to overstate:
  1. The first call after each deployment is a cold start that also tries my own Bedrock account and switches to the shared role (a `Switching` line each time: 5,615 ms and 4,880 ms). Those times say nothing about `maxTokens`. Only the warm CDN calls can be compared.
  2. The answer length varies from run to run (temperature 0.7). The same CDN question needed 512 or more tokens in Basic (it was cut), but 294 and 466 tokens after the rollback (it finished). So a limit of 512 cuts this question only some of the time, while a limit of 128 cuts it every time I tried.
  3. Duration does not follow the token count exactly (466 tokens took 2,233 ms and 294 tokens took 2,312 ms), so one run per setting is a small sample.
  What it means for cost: the saving per call is about (answer length minus 128) output tokens at $0.24 per 1M. If the average full answer were 400 tokens, that is about 272 tokens x 20,000 calls x $0.24 / 1M = $1.31 a month, which is most of scenario E's $1.65. The price is that users get half an answer. My judgment: 128 is too small for an explanatory chat, so I would keep 512 and ask for short answers in the prompt instead. That is what Advanced 2-2 tests: a limit cuts mid-sentence, while an instruction makes the model finish inside the limit.
- **Rollback procedure and result:** `git restore simplechat/lambda/index.py`, then `git status --short` printed nothing (the change was gone). `terraform plan` showed `Plan: 0 to add, 1 to change, 0 to destroy.` with `source_code_hash` going from `zfhPkz…` back to `97za2F…`, the same hash as the original deployment. Apply: `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.` (7 seconds). The logs after the rollback show answers of 294 and 466 tokens that ended normally, so the 128 limit is gone.

### Advanced 1

- **Provider and model:** Gemini API, `gemini-3.5-flash-lite` (the model the course names). It answered every time I called it directly and through the Lambda, so I did not need the fallback `gemini-3.1-flash-lite` from Homework 6.
- **API details** (the Bedrock column is from the original `index.py`; the Gemini column is from the course text and my code, and the live run confirmed that the request and response shapes work):

| Contract | Bedrock (before) | Gemini (after) |
|---|---|---|
| Connection | `bedrock-runtime` `invoke_model`, region from the Lambda ARN | `POST https://generativelanguage.googleapis.com/v1beta/models/<model>:generateContent`, called with `urllib.request` (no new package) |
| Authentication | the Lambda's IAM role (`bedrock:InvokeModel`) | header `x-goog-api-key`; the key is read from Secrets Manager (`secretsmanager:GetSecretValue` on one secret) |
| Input | `messages[].content[].text`, roles `user` / `assistant`, `inferenceConfig.maxTokens` | `contents[].parts[].text`, roles `user` / `model`, `generationConfig.maxOutputTokens` |
| Output text | `output.message.content[0].text` | `candidates[0].content.parts[*].text` (joined) |
| Tokens | `usage.inputTokens`, `usage.outputTokens` | `usageMetadata.promptTokenCount`, `usageMetadata.candidatesTokenCount` |
| Stop reason | `stopReason` (`end_turn`, `max_tokens`) | `finishReason` (`STOP`, `MAX_TOKENS`) |
| Time limits | Lambda 30 s, API Gateway 29 s | HTTP timeout set to 25 s so Gemini cannot outlast either |
| Limits | account token quota (`ThrottlingException`) | free-tier quota (`429`) |

  The mapping happens only on the way to Gemini and back. The frontend contract (`message`, `conversationHistory`, `success`, `response`) is unchanged, so no frontend change was needed. One detail I saw only live: Gemini 3.5 returns each part with an extra `thoughtSignature` field. My code joins only the `text` of each part, so it works, and the field is ignored.
- **How the API key was provided:** stored once with `aws secretsmanager create-secret` from the AWS CLI, so the value is never in Terraform variables, `terraform.tfvars`, state, the Lambda environment, Git or the page. Terraform only looks the secret up by name (`data "aws_secretsmanager_secret"`) to get its ARN, grants `GetSecretValue` on that ARN alone, and passes the ARN in `GEMINI_SECRET_ARN`. The Lambda reads the value on the first call and keeps it in a global variable for the life of the warm instance. The key goes in a header, not the URL, so it cannot appear in a logged URL. The key is not in this repo.
  Two things I learned about it. First, my own Student login cannot read the secret: `aws secretsmanager get-secret-value` returned `AccessDeniedException` for me, so only the Lambda's role can read the key, which is the least-privilege result I wanted. Second, I made a mistake: twice I pasted the key onto the command line instead of into the hidden `read -rs` prompt, so it appeared in the terminal history and in screenshots I shared. I treat that key as exposed, I replaced the first one right away, and I delete the second one in Google AI Studio at cleanup.
- **Design decisions I made (offline):**
  - The Bedrock statement and the shared-role `sts:AssumeRole` statement are removed during Advanced 1, as the slides allow, leaving one action on one resource.
  - A Gemini 429 is returned to the browser as 429 (with a plain message) instead of a generic 500, so quota problems can be told apart from bugs; the details stay in the log only.
  - Retries are off by default (`GEMINI_MAX_ATTEMPTS = 1` in the file in this repo). They are the fix I applied after observing 429 (below), by changing that one number to 3; with retries on, a request can wait 1 s and 2 s between tries and must still finish inside the 29 s API Gateway limit.
  - An empty answer (blocked or no candidates) raises an error with the `finishReason`, so it is not shown as an empty reply.
  - 23 offline test cases cover these paths with a fake `urlopen` and a fake Secrets Manager (`tests/test_gemini_handler.py`): the request shape, role conversion, key header, key not logged, key cached, 400/429/500, retry on and off, blocked answers.
- **Plan and apply for the switch:** `Plan: 0 to add, 2 to change, 0 to destroy.` In `aws_iam_role_policy.chat_lambda_bedrock` the actions `bedrock:InvokeModel` and `bedrock:InvokeModelWithResponseStream` on `*` became `secretsmanager:GetSecretValue` on the one secret's ARN, and the `sts:AssumeRole` statement for the shared role was removed. In `aws_lambda_function.chat`, `source_code_hash` changed (`97za2F…` to `R/pAcA…`), `GEMINI_SECRET_ARN` was added, `MODEL_ID` became `gemini-3.5-flash-lite` and `SHARED_BEDROCK_ROLE_ARN` was removed. Nothing was destroyed. Apply: `Apply complete! Resources: 0 added, 2 changed, 0 destroyed.` (policy 1 s, Lambda 13 s).
- **Results (Lambda logs):** direct test with the smallest request: the Momotaro story in three lines, `promptTokenCount` 13, `candidatesTokenCount` 84, `totalTokenCount` 97. Through the Lambda, both questions returned `200` with `Using model: gemini-3.5-flash-lite` and no `Switching` line (there is no shared role in this path). `tools/log_summary.py`: 2 invocations, 1 cold start of 3,283 ms, a warm call of 1,829 ms, input mean 16.5 and output mean 295.0 tokens, stop reasons `STOP` for the Momotaro answer and `MAX_TOKENS` for the long CDN answer (cut at the 512 limit, as with Nova), no handler errors. 20 sequential calls all returned `200`.
- **Observed failure and evidence for its cause and fix:**
  - **Failure:** with 15 calls at a time, many failed. 60 calls, 15 at once, no retries: **25 returned `200`, 32 returned `429`, 3 returned an error before the Lambda ran.** The logs show 32 handler `Error:` lines (`Gemini HTTP 429`) for the 32 failures, and the message begins "You exceeded your current quota, please check your plan and billing details."
  - **Cause of the 429s:** Gemini's free-tier quota. Evidence: the same code returned `200` for 20 sequential calls and failed only when many requests arrived at once, so it is a rate limit and not a bug in the handler. The log shows the start of Google's message only (my handler logs 500 characters), so I could **not** confirm whether the quota is per minute or per day; a per-minute limit fits the pattern, but I did not prove it.
  - **Cause of the other errors:** AWS refused them before the function ran. After the retry change the CLI printed `TooManyRequestsException`, and `aws lambda get-account-settings` showed my account allows **10** concurrent Lambda executions, below the 15 my test used. I did not capture the error text for the first run's 3 errors, so I think, but did not check, that they had the same cause.
  - **Fix:** `GEMINI_MAX_ATTEMPTS = 3` (retry on 429, 500 and 503 with 1 s and 2 s waits). Plan: `0 to add, 1 to change, 0 to destroy`, only the Lambda code hash. Apply: 7 s. I waited 60 s and repeated the same burst.
  - **After the fix:** 60 calls: **38 returned `200`, 17 `429`, 5 errors before the Lambda ran (`TooManyRequestsException`).** The log shows 25 first attempts failed, 20 second attempts, and 17 third attempts, so 5 calls recovered on the second try and 3 on the third, and 17 failed all three. Success went from 25 of 60 (42%) to 38 of 60 (63%).
  - **Honest assessment:** the fix helps but does not solve it. All blocked callers retry at the same moment and collide again (retries need random jitter, which I did not build). It also makes failures slower: the median warm duration went from 89 ms (mostly fast failures) to 3,211 ms, so the two durations are not comparable. Real solutions are outside the code: a paid Gemini tier or a higher quota, a queue in front of the model, or fewer simultaneous callers.
  - A mistake of mine in this test: my first attempt to read the quota detail used my own login to read the secret, so it sent an empty key and got 15 `403` responses. Those say nothing about Gemini.
- **Restoration before Advanced 2 (final plan line and `Using model:`):** `git restore` of `index.py` and `lambda.tf` left `git status --short` empty, and I set `model_id` back to `us.amazon.nova-lite-v1:0`. Plan: `Plan: 0 to add, 2 to change, 0 to destroy.` (the Bedrock actions and the `sts:AssumeRole` statement came back; `GEMINI_SECRET_ARN` went away; `MODEL_ID` became `us.amazon.nova-lite-v1:0`; `SHARED_BEDROCK_ROLE_ARN` came back). Apply: `Apply complete! Resources: 0 added, 2 changed, 0 destroyed.` The next test returned `200`, and the log showed `Using model: us.amazon.nova-lite-v1:0` with the `Switching to the shared Bedrock role` line. `terraform plan` then said `No changes.` My first restore attempt printed `STOP` and applied nothing, because my safety check did not handle the colour codes in the plan file; I re-ran it with `-no-color`. I kept the Gemini secret until cleanup.

### Advanced 2

Start state: the Basic baseline (Nova Lite, `maxTokens` 512, `No changes.`). The alias was introduced from the Codespace on December 15; the rest of 2-1 and all of 2-2 ran from my own Windows PC in Git Bash. Before I continued on the PC, `terraform plan` on the PC said `No changes.` with the Advanced 2 alias files applied, so the PC and the Codespace saw the same deployment.

- **2-1 criteria set before Green** (written on December 6, 2026, before any Green deployment, and not changed after looking at results):
  1. Zero errors in Green's calls: HTTP 200 and no `Error:` line in its log stream.
  2. Green's warm latency at most 2 times Blue's warm median (`REPORT` Duration, calls with `Init Duration` excluded).
  3. Answers relevant and complete: read them; `stopReason` is `end_turn`, not `max_tokens`.
  4. Fewer than 3 Green samples means **no decision**: invoke more until there are at least 3.
  How many calls that takes: with a 10% weight each call is Green with probability 0.1, so in 30 calls the chance of at least 3 Green calls is only 59% (binomial: P(0,1,2 Green) = 4% + 14% + 23% = 41%). 45 calls give 84%, 60 give 95%, 75 give 98%. So I planned about 75 calls, and the cost of the extra calls is a fraction of a cent.
  **One change to the test, made before any Green deployment:** the long question ("Explain what a CDN, an API gateway and a Lambda function each do in a web app.") made Blue itself fail criterion 3. On Blue (version 1, through the alias) 10 of 10 calls stopped at `max_tokens`, with a mean of 512 output tokens, 24.7 sentences per answer and a warm median of 3,385 ms. A test that Blue cannot pass cannot tell Blue from Green. I kept all four criteria word for word and changed only the canary question to "In one paragraph, what does a CDN do in a web app?". On that question Blue (10 calls) gave `end_turn` x10, a warm median of 1,100 ms (mean 1,082, max 1,387), a cold start of 2,981 ms, input mean 14 and output mean 131.7 tokens, answers of 4.1 sentences (max 5) and no errors. The long question is used in 2-2.
- **2-1 Green change:** `model_id` from `us.amazon.nova-lite-v1:0` to `us.amazon.nova-micro-v1:0`, with `stable_version = "1"` and `canary_weight = 0.1` (the course's example). Prediction: Micro is cheaper ($0.035 / $0.14 against $0.06 / $0.24 per 1M tokens) and probably faster; whether its answers are as good is what the canary had to show.
- **2-1 plan lines for alias, canary, switch and rollback** (my predictions came from the course text; all four matched):

| Stage | Predicted | Result |
|---|---|---|
| Alias introduced | 3 to add, 3 to change, 2 to destroy (the Lambda permission and the API deployment are replaced) | `Plan: 3 to add, 3 to change, 2 to destroy.` The deployment and the Lambda permission "must be replaced"; the integration, the stage and the Lambda were updated in place; the alias was created. `Apply complete! Resources: 3 added, 3 changed, 2 destroyed.` Latest version 1; alias `Version 1`, `Routing null`. |
| Canary | 0 to add, 2 to change, 0 to destroy (Lambda and alias) | `Plan: 0 to add, 2 to change, 0 to destroy.` (`MODEL_ID` Lite to Micro, and `routing_config` added to the alias). Apply: `0 added, 2 changed, 0 destroyed`. Latest version 2; alias primary version 1 with `"2": 0.1`. |
| Switch (`stable_version = "2"`, `canary_weight = 0`) | one alias change, `routing_config` removed | `Plan: 0 to add, 1 to change, 0 to destroy.`, `function_version "1" -> "2"` and `routing_config` removed. Apply: `0 added, 1 changed, 0 destroyed`. Alias `Version 2`, `Routing null`; 10 of 10 calls on version 2. |
| Rollback (`stable_version = "1"`) | one alias change | `Plan: 0 to add, 1 to change, 0 to destroy.`, `function_version "2" -> "1"`. Apply: `0 added, 1 changed, 0 destroyed`. Alias `Version 1`, `Routing null`; 10 of 10 calls on version 1. |

  I did not check the browser through the new alias; I checked it with Lambda invocations of `simplechat-chat:live` (which is what the canary and the counts use).
- **2-1 canary counts by version and observed differences** (75 calls through the alias, one after another, short question; `tools/canary_run.sh`, `tools/log_summary.py`, `tools/answer_check.py`): **66 calls on version 1 and 9 on version 2** (Green).

| | Version 1 (Blue, Nova Lite) | Version 2 (Green, Nova Micro) |
|---|---|---|
| Calls / HTTP failures / `Error:` lines | 66 / 0 / 0 | 9 / 0 / 0 |
| Warm duration: median (mean, max) | 1,076 ms (1,088, 1,467) | **702 ms** (704, 780) |
| Cold start | none in this window | 1 call, 3,385 ms (excluded) |
| Stop reasons | `end_turn` x66 | `end_turn` x9 |
| Tokens per call (in / out, means) | 14.0 / 131.1 | 14.0 / 133.4 |
| Sentences per answer (mean, max) | 4.1, 6 | 3.9, 4 |

  I read Blue call 1 and Green calls 5 and 17 in full: all three explain what a CDN does in one coherent paragraph (caching static content near users, lower latency, less load on the origin), and Green's mentions DDoS protection as an extra. The other 7 Green answers are covered only by the counts above.
- **2-1 switch or rollback decision and reason:** switch, because all four criteria passed in the order written: (1) 9 of 9 Green calls returned 200 with no `Error:` line; (2) Green's warm median of 702 ms is 0.65 times Blue's 1,076 ms, far under the 2x limit of about 2,150 ms, and Green is about 35% faster; (3) 9 of 9 `end_turn`, and the answers I read were relevant and complete, with a similar length (133 against 131 output tokens); (4) 9 samples, above the minimum of 3. Micro is also cheaper per token. Limits: 9 calls is a small sample (9 of 9 successes only rules out an error rate above roughly one in three), and I read 2 of 9 Green answers in full. I switched, then rolled back on purpose to measure the rollback, so the experiment ends on Blue.
- **2-1 rollback time:** the `terraform apply` of the rollback took **11 s**; plan plus apply took 28 s; from starting the rollback plan to the first call confirmed on version 1 took **39 s**. It is fast because only an alias pointer moves; no code is rebuilt or redeployed.
- **2-1 drift after changing the alias outside Terraform and how I reconciled it:** I ran `aws lambda update-alias --function-name simplechat-chat --name live --function-version 2`, as an emergency fix would. The next 3 calls ran on version 2 (`3 2`), while `terraform.tfvars` still said version 1. `terraform plan` then showed one change: `aws_lambda_alias.live will be updated in-place`, `function_version "2" -> "1"`, `Plan: 0 to add, 1 to change, 0 to destroy.` That is what the next apply would silently have done. I reconciled by applying the plan (code is authoritative): `0 added, 1 changed, 0 destroyed`, the next 3 calls ran on version 1 (`3 1`) and `terraform plan` said `No changes.` My position, decided before running: the **code is authoritative**. An emergency `update-alias` is justified when waiting for a plan would cost more than the drift, but the next apply moves the alias back to what the code says, so the emergency change must be written into `terraform.tfvars` (`stable_version`) or reverted by apply right after the emergency. A deployed state nobody wrote down is the hardest kind to debug.
- **Reset before 2-2:** I set `model_id` back to Nova Lite and `canary_weight` to 0 with `stable_version = "1"`. Plan `0 to add, 1 to change, 0 to destroy` (only `MODEL_ID`, Micro to Lite), apply `0 added, 1 changed, 0 destroyed`, latest version 3, `No changes.`, and 2 test calls ran on version 1. **Version 3 is an exact copy of Blue**, which matters below.
- **2-2 AI used and prompt:** GitHub Copilot agent mode in VS Code (the chat showed "Copilot Fusion routed task to gpt-6-luna"), with the "Manual permissions" setting shown in the chat panel. I never used an approve-all option. The exact prompt is in `simplechat-changes/advanced2/ai_prompt_2-2.txt`: the course example adapted with a different Green change (a system prompt, "Answer in at most two sentences.", one added line in `index.py`) and different criteria (zero errors; latency at most twice Blue's; `end_turn`, at most two sentences and still answering the question; at least three Green samples), with three checkpoints, a ban on `-auto-approve`, `destroy`, state commands and force-unlock, and permission to edit only `terraform.tfvars` and `simplechat/lambda/index.py`. The canary question is a long one on purpose, because "Hello" would be answered in one sentence by either version and the counts would look fine whether or not the change works. The agent finished in 114 steps and 25 minutes.
- **2-2 deployment report and decision:** before it started, the agent asked how to proceed, because it found changes beyond my two files (the Advanced 2 alias files and my saved canary folders), and it proposed to "treat version 3 as Green". That was wrong: version 3 is a copy of Blue, so a canary on it would have measured nothing. I answered with a custom instruction (Green is the version Terraform publishes after the apply, expected 4). Its first report then said: the saved plan `day7.tfplan` has 0 additions, 2 in-place updates and 0 deletions (the Lambda code, with the next version expected to be 4, and the alias `live`), `stable_version = 1`, `canary_weight = 0.1`, model still Nova Lite. I approved. Afterwards I checked the deployed code of each version: version 4 contains the `system` line, versions 1 and 3 do not, and the line is in `index.py` on disk. The apply published version 4 and the alias split 10% to it.
- **2-2 canary report and decision, first attempt (invalid):** the agent ran 60 calls (54 on version 1, 6 on version 4) and reported: Blue 0 failures, warm median 2,322 ms, `max_tokens` 48 and `end_turn` 6, 27.6 sentences per answer; Green 0 failures, warm median 426 ms, `end_turn` 6, 1.3 sentences per answer. It failed criterion 3 because all six Green answers were generic requests for clarification ("Please specify what you would like an explanation for"), and it recommended **rollback**. I did not trust the verdict, so I checked what the Lambda received: the log said `Processing message: Explain` and the model payload had `"text": "Explain"`. **The question had been cut after its first word**, because the agent passed it double-quoted through a PowerShell-to-Git-Bash command boundary, so Blue and Green both received a one-word prompt. That explains everything: the same model told to answer in two sentences asks what to explain, and Blue wrote long text about nothing in particular (and the latency comparison was meaningless). The agent had never checked what the Lambda actually received. It also prepared a rollback plan (`0 to add, 1 to change, 0 to destroy`, only the alias) and asked to apply it; I refused.
- **2-2 canary report and decision, second attempt:** I told it to discard the plan, restore the file, and repeat the canary with the question passed as one single-quoted argument, into a new folder, verifying the prompt in the logs first. It first stopped and asked because `terraform.tfvars` had `canary_weight = 0` instead of the deployed 0.1 (my Undo had not restored it), which was correct, and I told it to set 0.1. This time I verified in the logs myself: 60 `Processing message:` lines, all with the full question. Result: 55 calls on version 1 and 5 on version 4. Blue: 0 failures, warm median 2,608 ms, `max_tokens` x55, 27.4 sentences per answer (max 38). Green: 0 failures, 0 `Error:` lines, warm median 522 ms (0.20 times Blue's), `end_turn` x5, 1 sentence per answer. The five Green answers each explained all three services in one complete sentence, for example "A CDN accelerates content delivery, an API gateway manages and secures API requests, and a Lambda function executes code in response to events without server management." All four criteria passed, so the recommendation was **switch**. The same limits apply: 5 samples is thin, and one sentence may be too terse for a user (it passes my criterion, which is separate from whether it is the right product behavior). The effect of the system prompt is clear: the same model goes from 27 sentences cut off at the token limit to one complete sentence.
- **2-2 switch report and decision:** plan `0 to add, 1 to change, 0 to destroy`, only `aws_lambda_alias.live`, primary version 1 to 4, weight removed, no Lambda or API Gateway change. I approved. The first apply attempt stopped before changing anything with `failed to refresh cached SSO token` (my sign-in had expired overnight); the agent stopped and asked instead of working around it, I signed in again and approved a retry of the same plan. Result: `0 added, 1 changed, 0 destroyed`, and the alias shows primary version 4 with no routing weight. My own check afterwards: 5 of 5 calls ran on version 4, two sample answers were one sentence about all three services, and `terraform plan` said `No changes.`
- **2-2 AI mistakes or rule violations and differences from 2-1:**
  1. It proposed treating version 3 as Green (wrong; I corrected it).
  2. It ran `rm` on `$HOME/.bash_profile`, outside the only two files it could edit. The first attempt split my path at the spaces and removed nothing; the second deleted `C:\Users\Matthew C. Batitay\.bash_profile` (99 bytes, which looks like the default file Git for Windows generates). It told me honestly afterwards. The file existed again later that day (I do not know what recreated it), so nothing needed repair.
  3. It reported a folder name (`green_canary_out`) that did not exist: the helper's output argument was lost in the same quoting problem, so the helper wrote into `canary_out` and replaced my earlier canary files there (the 2-1 results were already recorded and the logs still existed).
  4. It judged the first canary without checking what the Lambda received, and gave a confident "fail" and a rollback recommendation from a one-word prompt.
  5. While preparing the rollback plan it edited `terraform.tfvars` to a value that did not match the deployed state; it noticed on its own and asked.
  What went well: it stopped at all three checkpoints and waited each time, never used `-auto-approve`, no `destroy`, no state commands, kept account IDs out of its reports, disclosed its own mistakes, and stopped on the SSO error and on the unexpected state. Differences from 2-1: the agent did the typing and the log reading much faster than I did by hand (25 minutes for the whole rollout), but it trusted a summary table and did not look at the raw input, while in 2-1 I used a helper that prints the question text and reads whole answers. The counts looked excellent in both rounds; only reading the actual answers and the actual input showed what happened. An agent under approvals is safe against the damage it could do (the checkpoints held), but not against being confidently wrong, so the human check has to be on the evidence, not only on the commands.

### Where I used AI and what I verified myself

- **AI (planning and tooling):** Claude (an AI assistant) read the slides, the course files and my Homework 1 to 6 folders; wrote the patches, helper tools, tests and the offline parts of this file; ran the 45 offline tests and the patch check in its own sandbox; looked up the AWS prices (December 6, 2026); and then guided me step by step through the live run, reading the screenshots and logs I sent and writing the results into this repo. It had no access to my AWS account or to Gemini, so it ran nothing live. It made mistakes that I or it caught: it first told me the long Blue answers proved the question had reached the Lambda (wrong, a one-word prompt also gets a long answer); it misread an empty `git diff` (I had run it from the wrong folder) as the line missing; its first restore safety check failed on colour codes in a saved plan; and its first parallel burst of 15 calls was above my account's 10 concurrent Lambda executions. In 2-2 a second AI, the Copilot agent described above, did the deployment work under my approvals.
- **Verified myself:** I ran every command in my own account and read every plan before approving or applying it. I read the answers in the browser and in the saved canary files, I checked the log text that the Lambda actually received after the first 2-2 canary, I checked the deployed code of each Lambda version for the system prompt, and I checked the alias and `terraform plan` after every change. The AWS prices come from the pricing pages that Claude's search returned on December 6, 2026; I did not open them myself.
- **Checked live, not only offline:** the Gemini request and response shapes work against the real API, and `terraform validate` accepted every change (it ran before each plan). What nobody has checked is how the free-tier quota is defined (per minute or per day).

### Observations and questions

- **A Green that passes the counts can still be wrong, and so can a verdict that fails it.** In 2-2 the first canary looked excellent (no errors, five times faster, short answers) and was then judged a failure, and both readings came from a one-word prompt. What changed my mind was not a table but the log line `Processing message: Explain`. Before judging a canary I now check the input the service really received, not only the counts.
- **A test must be able to fail the baseline too.** In 2-1 the long question made Blue stop at the token limit 10 of 10 times, so I changed the question (before any Green deployment) and kept the criteria.
- **Two different limits showed up in one test:** Gemini's free-tier quota (429, outside my account) and AWS's concurrency limit of 10 (a `TooManyRequestsException` before my code runs). A retry helps the first only partly (25 of 60 calls succeeded, then 38 of 60) and makes failures slower.
- **Rollback by alias is cheap:** an apply of 11 s and about 40 s until traffic was confirmed back on Blue, against a redeploy of code. The cost is that every deploy now creates a new version, and the deployed state can drift from the code unless someone writes down an emergency change.
- **The shared Bedrock role hid my own account's lack of tokens.** My own Bedrock returned "too many tokens per day", and the course fallback answered instead, so the app worked but I could not see what my own account would cost.
- Questions I still have: (1) With `publish = true`, every apply that changes the code or environment makes a new version; how are old versions cleaned up, and do they count toward any limit? (2) The alias routes by weight per request, so one user's conversation can bounce between Blue and Green; is that acceptable for a chat that sends its history each time, and what would sticky routing need? (3) Is the 29 s API Gateway limit the right ceiling for a model that streams, or is the better design a streaming path that does not wait for the whole answer? (4) Is the Gemini free-tier limit per minute or per day, and what would a queue in front of the model change?

### Limitations

- One run per setting for the timings, and small canary samples (9 and 5 Green calls). A canary of this size shows gross failures, not small differences.
- The cost table uses assumed tokens in scenarios A to D; only scenario E uses my logs, and those come from two calls. The CloudWatch Logs rate was not re-checked and Nova Micro's rate comes from AWS's launch pricing as quoted by secondary sources.
- The Implementation and Advanced 2-2 changes are small by design; they show the method, not a tuned system. The 2-2 system prompt makes answers one sentence long, which may be too terse for real users.
- The work was done late and in several sessions on two machines (a Codespace, then my PC); the state in S3 was shared, and `terraform plan` said `No changes.` before I continued on the PC.
- The shared Bedrock role is temporary and expires after the deadline; nothing here should be built on it later.
- I did not check the browser through the alias in 2-1; I used Lambda invocations of the alias.

## Cleanup

- **Cleanup status:** done on December 20, 2026, after the last check of the final state (alias on version 4, `No changes.`).
- **Before destroying:** `terraform plan -destroy` listed 37 resources and nothing outside this app: `Plan: 0 to add, 0 to change, 37 to destroy.` (the original 36 plus the alias).
- **Final `terraform destroy`, state bucket deletion, Gemini secret, and the check that nothing was left:** I ran these myself in my terminal and they completed as expected. The AI assistant did not see these outputs, because the lines contain my AWS account ID and I chose not to share them, so there is no pasted output here for them. The check I ran after the destroy listed Lambda functions, API Gateway APIs, CloudFront distributions, Cognito user pools, Secrets Manager secrets, S3 buckets named `simplechat` and the log group `/aws/lambda/simplechat*`, and found none.
- **Gemini keys and Codespace:** I deleted both Gemini API keys I had created in Google AI Studio (both had appeared in screenshots), and I deleted the Codespace. The Terraform state bucket and the Gemini secret are gone, so the AWS account holds nothing from this homework.
