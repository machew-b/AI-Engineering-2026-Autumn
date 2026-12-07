# Lecture 7 Answer

Course: AI Engineering Practice Course 2026 (Matsuo-Iwasawa Lab, UTokyo)
Submission: this repository (`machew-b/AI-Engineering-2026-Autumn`), folder `Homework-07`
Level attempted: **Advanced** (Advanced 1 and Advanced 2, after Basic and Implementation, because the slides ask for the four levels in order)

> Status of this file: the parts that can be done without my AWS account (design, code, tests, cost model, predictions) are written.
> Every line marked `TODO(live)` needs output from my own AWS run and is filled from it. Predictions are labeled as predictions and are not results.

## Exercise

The exercise deploys the course's `simplechat` app (CloudFront, S3, Cognito, API Gateway, Lambda, Bedrock Nova Lite, CloudWatch Logs) to my own AWS account with Terraform, after reading the plan.
The Preparation and STEP 6 of the slides (Sync fork, the `lec07` branch, the pull request) are done in a fork of the course repo in Codespaces for the AWS work only; the write-up is submitted from this standalone repo's `main`, as in Homeworks 1 to 6.
The course files were used at the tag `lec07-start` (commit `b2da2ad`); its `simplechat` and `lectures/07` files are identical to the newest course commit I looked at (`5457dff`).
No account ID, email address, public URL, password or key is in this folder; `tools/check_submission.py` checks that before I push.

- **STEP 3 final plan line:** `TODO(live)` (the course text says to expect `Plan: 36 to add, 0 to change, 0 to destroy.` for one email; that is the expectation, not my result)
- **STEP 3 `aws_lambda_function.chat` block** (account IDs and emails redacted with the course's `sed` command):

```text
TODO(live)
```

- **STEP 4 final apply line:** `TODO(live)`
- **STEP 4 `cloudfront_distribution_id`:** `TODO(live)`
- **STEP 5 unauthenticated API result (first curl line):** `TODO(live)`
- **STEP 5 Lambda logs (filtered with the course's command):**

```text
TODO(live)
```

- **Observations and questions** (the first four come from reading the Terraform and the Lambda source, not from running anything):
  - The browser can reach only CloudFront. The S3 bucket blocks all public access and its policy allows `s3:GetObject` only to the CloudFront service principal when `AWS:SourceArn` is this distribution (origin access control with SigV4), so the bucket cannot be read directly.
  - CloudFront has no sign-in of its own, so anyone who has the URL can load the page and its `config.js` (API URL, user pool ID and client ID). Those values are not secret; the protection is on the API. A missing path returns `index.html` with status 200 (custom error responses for 403 and 404), so a typo in the URL still shows the app shell.
  - `chat_lambda_bedrock` allows `bedrock:InvokeModel` and `bedrock:InvokeModelWithResponseStream` on resource `*`, so the Lambda could call any Bedrock model, not only Nova Lite. The slide says to stop on a broad permission; this one is the course's baseline and the account's own permissions limit the models, so I did not change it, but a tighter policy would list the inference profile and model ARNs. The Gemini phase of Advanced 1 removes it altogether, which shows the narrow version (one action on one secret).
  - The shared Bedrock role (`shared_bedrock_role_arn`) adds an `sts:AssumeRole` statement and an environment variable. It is temporary and expires after the homework deadline, so anything that depends on it is not a design to copy.
  - `TODO(live)` which Bedrock path answered (my own account or the shared role: check for `Switching` in the log), and whether the invitation email arrived or went to spam.

## Homework

- **Levels completed:** `TODO(live)` (Basic / Implementation / Advanced 1 / Advanced 2-1 / Advanced 2-2)
- **Work performed:**
  1. Read the Lecture 7 slides and `lectures/07/problem.md`; read every `simplechat` file the homework touches (`lambda.tf`, `api_gateway.tf`, `cognito.tf`, `frontend_hosting.tf`, `variables.tf`, `outputs.tf`, `index.py`).
  2. Wrote every change as a patch or file in `simplechat-changes/` and checked, offline, that each applies to `lec07-start` and that the resulting Terraform files parse (`results/offline_checks.txt`). `terraform validate` was not run offline (it needs the AWS provider); it runs in STEP 3.
  3. Wrote and tested the helper tools (`tools/`, 45 offline tests): log summary per Lambda version, the canary loop and answer check, the cost estimate, a redaction script and a leak check.
  4. Ran the live steps in my account in the order of `GUIDE.md`: `TODO(live)`.
- **Where I used AI and what I verified myself:** see "Use of AI tools" at the end.

### Basic

- **Time, model, token counts and execution time from the logs:** `TODO(live)` (from `tools/log_summary.py` on the STEP 5 logs; `Using model:` gives the model, `usage` the tokens, `REPORT` the duration)
- **Who can do what** (from the Terraform; the live checks I made are in the `TODO(live)` line below):

| Question | Answer | Where it comes from |
|---|---|---|
| Who can see the page? | Anyone with the CloudFront URL (HTTPS only). The files are public through CloudFront only, never directly from S3. | `frontend_hosting.tf`: public access block, OAC, `redirect-to-https`, no viewer authentication |
| Who can call the API? | `POST /chat` needs a valid Cognito ID token in the `Authorization` header; without it API Gateway answers 401 and Lambda does not run. `OPTIONS` (CORS preflight) needs no token. | `api_gateway.tf`: `COGNITO_USER_POOLS` authorizer on `POST`, `NONE` on `OPTIONS` |
| Who can sign up? | Nobody. Only the addresses in `allowed_emails` exist as users, created by Terraform with a temporary password. | `cognito.tf`: `allow_admin_create_user_only = true`; the app client allows only SRP sign-in and refresh |
| What requires login? | Asking a question (the API). Loading the page does not. | the two rows above |

  `TODO(live)`: what I saw in a private window (page loads, chat needs sign-in, no Create Account tab) and the 401 from the curl call.
- **Architecture roles mapped to `terraform state list`:** expected mapping from the source below; the real list is `TODO(live)`.

| Role in the slides | Service | Resources (type) in the Terraform |
|---|---|---|
| CDN | CloudFront | `aws_cloudfront_distribution`, `aws_cloudfront_origin_access_control` |
| Static files | S3 | `aws_s3_bucket`, its public access block, CORS and bucket policy, `aws_s3_object` (one per built file, plus `index.html` and `config.js`) |
| Sign-in | Cognito | `aws_cognito_user_pool`, `aws_cognito_user_pool_client`, `aws_cognito_user` (one per email) |
| API entry | API Gateway | `aws_api_gateway_rest_api`, `_resource`, `_authorizer`, `_method`, `_integration`, `_deployment`, `_stage`, gateway responses, `aws_lambda_permission` |
| Request handling | Lambda | `aws_lambda_function`, `aws_iam_role` and its policy and attachment |
| Answers | Bedrock | no resource; the permission is in `aws_iam_role_policy`, the model in the `MODEL_ID` environment variable |
| Logs | CloudWatch Logs | `aws_cloudwatch_log_group` |

- **Monthly estimate.** Usage assumed as in the slides: 100 users x 10 questions x 20 days = 20,000 calls a month. Formula: calls x (input tokens x input rate + output tokens x output rate), plus the other services. All figures are USD **before any free-tier discount**; rates are in `tools/cost_estimate.py` with their sources (Nova Lite $0.06 in / $0.24 out per 1M tokens from slide 95; Lambda, API Gateway from the AWS pricing pages read on December 6, 2026; CloudWatch Logs $0.50 per GB is recalled and not re-checked, and is a few cents here).

| Scenario (tokens are assumptions, not measurements) | Model | Lambda | API Gateway | Logs | Total |
|---|---|---|---|---|---|
| A. 150 in / 200 out per call | $1.14 | $0.13 | $0.07 | $0.04 | **$1.38** |
| B. Slide 95 example, 2,000 in / 500 out | $4.80 | $0.13 | $0.07 | $0.04 | **$5.04** |
| C. Scenario B at 10x usage (200,000 calls) | $48.00 | $1.29 | $0.70 | $0.38 | **$50.37** |
| D. Scenario B with Nova Micro ($0.035 / $0.14) | $2.80 | $0.13 | $0.07 | $0.04 | **$3.04** |
| E. **My measured tokens** | `TODO(live)` | | | | `TODO(live)` |

  What the table says: the model dominates (95% of scenario B); the app around it costs about $0.24 a month at this volume. Output tokens cost four times input tokens, so a long answer matters more than a long question, but a growing conversation history makes every later input longer, which is why B is more realistic than A for a chat that continues.
  Not priced: CloudFront, S3 and Cognito (small for one user and a small UI), data transfer, and the Gemini secret ($0.40 a month while it exists, Advanced 1). The Lambda duration line assumes 3 seconds a call; scenario E uses my logged duration.
  Re-run with my numbers: `python tools/cost_estimate.py --in-tokens <mean> --out-tokens <mean> --lambda-ms <billed ms>`.

### Implementation

- **Change and reason:** `maxTokens` in `simplechat/lambda/index.py` from 512 to 128 (`simplechat-changes/implementation/maxtokens-128.patch`). Reason: the slides list generation length as a change whose effect on the same input should be checked; output tokens are the expensive part of a call (4x input); and a cut-off answer is easy to see, so a before/after comparison is unambiguous. It is a different kind of change from Advanced 2's Green changes (a model, a system prompt).
- **Prediction made before running:** the plan changes only `aws_lambda_function.chat` (new `source_code_hash`), `Plan: 0 to add, 1 to change, 0 to destroy.`; on the long question, output tokens stop at 128 and `stopReason` is `max_tokens`, so the answer ends mid-sentence.
- **Plan differences (final line and changed resources):** `TODO(live)`
- **Before/after results for the same question** ("Explain what a CDN, an API gateway and a Lambda function each do in a web app."): `TODO(live)` (input and output tokens, stop reason, duration, whether the answer is cut off)
- **Rollback procedure and result:** `git restore simplechat/lambda/index.py`, plan (expect 1 to change), apply, ask the question again. `TODO(live)` result and plan line.

### Advanced 1

- **Provider and model:** Gemini API, `gemini-3.5-flash-lite` (the model the course names). In Homework 6 this default answered "busy (503)" once and `gemini-3.1-flash-lite` worked, so that is my fallback. `TODO(live)` which one I used.
- **API details** (the Bedrock column is from the original `index.py`; the Gemini column is from the course text and from my code, which I tested only against fakes, so the live run is what confirms it):

| Contract | Bedrock (before) | Gemini (after) |
|---|---|---|
| Connection | `bedrock-runtime` `invoke_model`, region from the Lambda ARN | `POST https://generativelanguage.googleapis.com/v1beta/models/<model>:generateContent`, called with `urllib.request` (no new package) |
| Authentication | the Lambda's IAM role (`bedrock:InvokeModel`) | header `x-goog-api-key`; the key is read from Secrets Manager (`secretsmanager:GetSecretValue` on one secret) |
| Input | `messages[].content[].text`, roles `user` / `assistant`, `inferenceConfig.maxTokens` | `contents[].parts[].text`, roles `user` / `model`, `generationConfig.maxOutputTokens` |
| Output text | `output.message.content[0].text` | `candidates[0].content.parts[*].text` (joined) |
| Tokens | `usage.inputTokens`, `usage.outputTokens` | `usageMetadata.promptTokenCount`, `usageMetadata.candidatesTokenCount` |
| Stop reason | `stopReason` | `finishReason` |
| Time limits | Lambda 30 s, API Gateway 29 s | HTTP timeout set to 25 s so Gemini cannot outlast either |
| Limits | account token quota (`ThrottlingException`) | free-tier quota (`429`) |

  The mapping happens only on the way to Gemini and back. The frontend contract (`message`, `conversationHistory`, `success`, `response`) is unchanged, so no frontend change was needed.
- **How the API key was provided:** stored once with `aws secretsmanager create-secret` from the AWS CLI, so the value is never in Terraform variables, `terraform.tfvars`, state, the Lambda environment, Git or the page. Terraform only looks the secret up by name (`data "aws_secretsmanager_secret"`) to get its ARN, grants `GetSecretValue` on that ARN alone, and passes the ARN in `GEMINI_SECRET_ARN`. The Lambda reads the value on the first call and keeps it in a global variable for the life of the warm instance. The key goes in a header, not the URL, so it cannot appear in a logged URL. The key is not in this repo.
- **Design decisions I made (offline):**
  - The Bedrock statement and the shared-role `sts:AssumeRole` statement are removed during Advanced 1, as the slides allow, leaving one action on one resource.
  - A Gemini 429 is returned to the browser as 429 (with a plain message) instead of a generic 500, so quota problems can be told apart from bugs; the details stay in the log only.
  - Retries are off by default (`GEMINI_MAX_ATTEMPTS = 1`). They are a fix to apply only if I observe 429 or 503, with the log lines as evidence (below); with retries on, a request can wait 1 s and 2 s between tries and must still finish inside the 29 s API Gateway limit.
  - An empty answer (blocked or no candidates) raises an error with the `finishReason`, so it is not shown as an empty reply.
  - 23 offline test cases cover these paths with a fake `urlopen` and a fake Secrets Manager (`tests/test_gemini_handler.py`): the request shape, role conversion, key header, key not logged, key cached, 400/429/500, retry on and off, blocked answers.
- **Observed failure and evidence for its cause and fix:** `TODO(live)` (status or error line from the log, cause, fix, and the log after the fix). If nothing failed, I will say so here.
- **Results (for example Lambda logs):** `TODO(live)`
- **Restoration before Advanced 2 (final plan line and `Using model:`):** `TODO(live)` (expected: `0 to add, 2 to change, 0 to destroy`, the IAM policy and the Lambda; and `Using model: us.amazon.nova-lite-v1:0`)

### Advanced 2

Start state: the Basic baseline (Nova Lite, `maxTokens` 512, `No changes.`).

- **2-1 criteria set before Green** (written on December 6, 2026, before any Green deployment, and not changed after looking at results):
  1. Zero errors in Green's calls: HTTP 200 and no `Error:` line in its log stream.
  2. Green's warm latency at most 2 times Blue's warm median (`REPORT` Duration, calls with `Init Duration` excluded).
  3. Answers relevant and complete: read them; `stopReason` is `end_turn`, not `max_tokens`.
  4. Fewer than 3 Green samples means **no decision**: invoke more until there are at least 3.
  How many calls that takes: with a 10% weight each call is Green with probability 0.1, so in 30 calls the chance of at least 3 Green calls is only 59% (binomial: P(0,1,2 Green) = 4% + 14% + 23% = 41%). 45 calls give 84%, 60 give 95%, 75 give 98%. So one round of 30 will often be too few, and I plan for up to about 75 calls in total. The extra calls cost a fraction of a cent.
- **2-1 Green change:** `model_id` from `us.amazon.nova-lite-v1:0` to `us.amazon.nova-micro-v1:0`, with `stable_version = "1"` and `canary_weight = 0.1` (the course's example). Prediction: Micro is cheaper ($0.035 / $0.14 against $0.06 / $0.24 per 1M tokens) and probably faster; whether its answers are as good is what the canary has to show.
- **2-1 final plan lines for alias, canary, switch and rollback:** predictions from the course text, results `TODO(live)`.

| Stage | Predicted | Result |
|---|---|---|
| Alias introduced | 3 to add, 3 to change, 2 to destroy (the Lambda permission and the API deployment are replaced) | `TODO(live)` |
| Canary | 0 to add, 2 to change, 0 to destroy (Lambda and alias) | `TODO(live)` |
| Switch (`stable_version = "2"`, `canary_weight = 0`) | one alias change, `routing_config` removed | `TODO(live)` |
| Rollback (`stable_version = "1"`) | one alias change | `TODO(live)` |

- **2-1 canary counts by version and observed differences:** `TODO(live)` (counts from `canary_run.sh`; per-version duration, tokens and model from `log_summary.py`; answers from `answer_check.py`)
- **2-1 switch or rollback decision and reason:** `TODO(live)` (against criteria 1 to 4 above, in order)
- **2-1 rollback time:** `TODO(live)` (time of the `terraform apply` that moved the alias back, and what I measured it from)
- **2-1 drift after changing the alias outside Terraform and how I reconciled it:** `TODO(live)` observed plan. My position, decided before running: the **code is authoritative**. An emergency `aws lambda update-alias` is justified when waiting for a plan would cost more than the drift, but the next `terraform apply` will quietly move the alias back to what the code says, so the emergency change must be written into `terraform.tfvars` (`stable_version`) or reverted by apply right after the emergency. A deployed state nobody wrote down is the hardest kind to debug.
- **2-2 AI used and prompt:** GitHub Copilot agent mode in Codespaces, auto-approve off (`TODO(live)` confirm and record the model it used). Prompt: `simplechat-changes/advanced2/ai_prompt_2-2.txt`, the course example adapted with a different Green change (a system prompt, "Answer in at most two sentences.", one added line in `index.py`) and different criteria: zero errors, latency at most twice Blue, `stopReason` not `max_tokens`, every answer at most two sentences and still on topic. The canary question is a long one on purpose, because "Hello" would be answered in one sentence by either version and the counts would look fine whether or not the change works.
- **2-2 deployment report and decision:** `TODO(live)`
- **2-2 canary report and decision:** `TODO(live)`
- **2-2 switch report and decision:** `TODO(live)`
- **2-2 AI mistakes or rule violations and differences from 2-1:** `TODO(live)`

### Where I used AI and what I verified myself

- **AI:** Claude (an AI assistant) read the slides, the course files and my Homework 1 to 6 folders; wrote the patches, tools, tests, `GUIDE.md` and the offline parts of this file; ran the 45 offline tests and the patch check in its own sandbox; and looked up the AWS prices (Bedrock, Lambda, API Gateway pricing pages, December 6, 2026). It had no access to my AWS account or to Gemini, so it ran nothing live. In 2-2 a second AI (the agent named above) did the deployment work under my approvals.
- **Verified myself:** `TODO(live)` (everything I ran in my account, every plan I read before applying, the answers I read in the browser and in the saved canary files, the pricing pages I opened).
- **Not verified by anyone yet:** that the Gemini request and response shapes match the live API (only the course text and fakes were used), and that `terraform validate` accepts the new Terraform (only an HCL syntax parse was run offline).

### Observations and questions

- `TODO(live)` observations from the runs.
- Questions I already have: (1) With `publish = true`, every apply that changes the code or environment makes a new version; how are old versions cleaned up, and do they count toward any limit? (2) The alias routes by weight per request, so one user's conversation can bounce between Blue and Green; is that acceptable for a chat that sends its history each time, and what would sticky routing need? (3) Is the 29 s API Gateway limit the right ceiling for a model that streams, or is the better design a streaming path that does not wait for the whole answer?

### Limitations

- All live results are `TODO(live)` until I run them. The offline work cannot show that the plan counts, the log lines or the Gemini behavior are as predicted.
- The cost table uses assumed tokens in scenarios A to D; only scenario E uses my logs. The CloudWatch Logs rate was not re-checked and Nova Micro's rate comes from AWS's launch pricing as quoted by secondary sources.
- The Implementation and Advanced 2-2 changes are small by design; they show the method, not a tuned system. One canary round is a small sample.
- The shared Bedrock role is temporary and expires after the deadline; nothing here should be built on it later.

## Cleanup

<!-- Complete and push when done with AWS. -->

- **Cleanup status (done / scheduled, with date):** scheduled for December 8, 2026 (the day after submission). `TODO(live)` update to done.
- **Final `terraform destroy` line:** `TODO(live)`
- **Final state bucket deletion line (account ID redacted):** `TODO(live)`
- **Gemini secret:** `TODO(live)` deleted with `aws secretsmanager delete-secret ... --force-delete-without-recovery`; confirmed in the console that S3, CloudFront, Lambda, API Gateway, Cognito, CloudWatch Logs and Secrets Manager are empty; Codespace stopped.
