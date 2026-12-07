# Homework 7 runbook: the parts that need your AWS account

Claude could not reach AWS, so everything that needs your account is here as an ordered list.
The code changes, helper tools and offline tests are already written (see `README.md`).
This guide is not part of the submission; `answer.md` is.

How the work is split, as in Homework 6: you run the commands and paste the (redacted) output
into the chat, and Claude copies it into `answer.md` and `results/live_runs.txt`.

**Plan: submit on December 7, 2026, then clean up on December 8.** The time estimate is about
3 hours, most of it waiting for CloudFront and Terraform. Charges accrue while resources exist,
so do not leave them past the cleanup date.

## Decisions already made for you

| Decision | Choice | Why |
|---|---|---|
| Where to work | GitHub Codespaces on a fork of `matsuolab/lecture-ai-engineering-2026-en` | The course text assumes it, the scripts are bash, and Terraform and the AWS CLI come with the rebuilt container. Windows PowerShell (used for Homework 6) would break `setup-state-bucket.sh`, `sed`, `seq` and `uniq`. |
| Course version | tag `lec07-start` (commit `b2da2ad`) | The `simplechat` files are identical there and at the newest commit, and my patches were checked against it. |
| Implementation change | `maxTokens` 512 to 128 | Output tokens cost 4 times input tokens, and the effect on the same question is easy to see. Different from Advanced 2's Green change on purpose. |
| Advanced 1 | Gemini `gemini-3.5-flash-lite`; fall back to `gemini-3.1-flash-lite` if you get 503 | The same fallback worked in Homework 6. |
| Advanced 2-2 AI | GitHub Copilot agent mode, auto-approve off | You already use it, and the slides list it. Claude Code or Gemini CLI are fine too; just record which one. |
| Cleanup | December 8, 2026 | After submitting, before the shared Bedrock role and the Gemini secret cost more than they teach. |

## What each helper does

| File | Use |
|---|---|
| `tools/redact.sh` | `command \| ../../Homework-07/tools/redact.sh` hides account IDs, emails, URLs, pool IDs and tokens. Always use it before pasting. |
| `tools/log_summary.py` | Turns `aws logs tail ... --format detailed` text into per-version duration, token and error numbers. |
| `tools/canary_run.sh` | The 30-call loop of Advanced 2, with the answers saved. |
| `tools/answer_check.py` | Compares the saved answers by version (length, failures, a sample). |
| `tools/cost_estimate.py` | Monthly estimate from your measured tokens. |
| `tools/check_submission.py` | Final check for leaks and unfinished markers. |

The folder is on GitHub, so in Codespaces: `git clone https://github.com/machew-b/AI-Engineering-2026-Autumn ~/hw` and use `~/hw/Homework-07/...` paths below
(`HW=~/hw/Homework-07`). You only read from it; you do not push from Codespaces.

## 0. Preparation (about 10 minutes)

1. Fork `matsuolab/lecture-ai-engineering-2026-en` on GitHub. Open it in a Codespace.
2. In the Codespace terminal:

```bash
git fetch -f https://github.com/matsuolab/lecture-ai-engineering-2026-en.git tag lec07-start
git switch -c lec07 lec07-start
git clone https://github.com/machew-b/AI-Engineering-2026-Autumn ~/hw
export HW=~/hw/Homework-07
```

3. Run **Codespaces: Rebuild Container** from the command palette, wait, reconnect, then check:

```bash
git branch --show-current       # lec07
terraform version && aws --version && node --version
```

Terraform must be 1.10 or newer (`versions.tf` requires it). If it is missing, rebuild again or make a new Codespace.

Optional but recommended: confirm the patches still apply in your Codespace.

```bash
bash $HW/tools/verify_patches.sh      # expects "all patches apply" (needs pip install python-hcl2)
```

## 1. Exercise STEP 1 to STEP 5 (about 30 minutes)

Follow `lectures/07/problem.md` in the course repo for the exact text. In short:

```bash
aws configure sso --use-device-code
#  SSO session name: aie-sso | start URL: https://d-9567b5c296.awsapps.com/start | SSO region: ap-northeast-1
#  scopes: Enter | default client Region: us-east-1 | output: json | profile name: lecture-practical-ai-engineering
export AWS_PROFILE=lecture-practical-ai-engineering
aws sts get-caller-identity          # Account must be your account; Arn must contain AWSReservedSSO_Student_
```

Never paste the `get-caller-identity` output (the ARN has your email). Then Bedrock test, state bucket, frontend build:

```bash
aws bedrock-runtime converse --model-id us.amazon.nova-lite-v1:0 \
  --messages '[{"role":"user","content":[{"text":"Hello"}]}]' --query 'output.message.content[0].text' --output text
./simplechat/scripts/setup-state-bucket.sh
(cd simplechat/frontend && npm ci && npm run build)
cd simplechat/terraform
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars`: uncomment `allowed_account_ids` and put your account ID, and replace `you@example.com` with the email you use for the course (it must receive mail).

```bash
terraform init -backend-config=backend.hcl
terraform fmt -check && terraform validate
terraform plan -out=day7.tfplan
terraform show -no-color day7.tfplan | sed -E 's/[0-9]{12}/<ACCOUNT_ID>/g; s/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+/<EMAIL>/g' > ~/step3_plan.txt
```

Expected last plan line: `Plan: 36 to add, 0 to change, 0 to destroy.` Stop if you see a deletion, a replacement, a broad permission or another account. Then:

```bash
terraform apply day7.tfplan
terraform output
```

Expected: `Apply complete! Resources: 36 added, 0 changed, 0 destroyed.` Open `cloudfront_url` yourself (wait 3 to 5 minutes), find the email "simplechat: temporary password" (check spam), sign in, set a new password, ask a short question.
Then the unauthenticated call and the logs:

```bash
curl -i -X POST "$(terraform output -raw chat_api_endpoint)" -H 'Content-Type: application/json' \
  -d '{"message":"hello","conversationHistory":[]}' | head -1
aws logs tail "/aws/lambda/$(terraform output -raw chat_lambda_function_name)" --since 10m \
  --filter-pattern '?"Using model" ?"Bedrock response" ?REPORT'
```

**Paste back (redacted):** the last line of the plan; the block from `# aws_lambda_function.chat will be created` to its closing brace from `~/step3_plan.txt`;
the apply line; `cloudfront_distribution_id`; the first curl line (expect `HTTP/2 401`); the filtered log lines.
Do not paste `cloudfront_url`, `api_gateway_url`, `chat_api_endpoint`, the account ID, any email or any password.

## 2. Basic (about 20 minutes)

From the same Codespace, in `simplechat/terraform`:

1. Ask one more question in the browser, a long one: **"Explain what a CDN, an API gateway and a Lambda function each do in a web app."** Keep its text; Implementation reuses it.
2. Get detailed logs and summarize them:

```bash
aws logs tail "/aws/lambda/$(terraform output -raw chat_lambda_function_name)" --since 30m --format detailed > ~/basic_logs.txt
python3 $HW/tools/log_summary.py ~/basic_logs.txt
```

3. Access scope: `answer.md` already explains it from the Terraform source. Test two things yourself and write down what happened:
open `cloudfront_url` in a private window (the page loads without signing in; chat needs sign-in), and note that the sign-in page has no Create Account tab.
4. State list: `terraform state list | head -60` (no IDs in it, safe to paste).
5. Estimate with your real tokens (use the means printed by `log_summary.py`):

```bash
python3 $HW/tools/cost_estimate.py --in-tokens <input mean> --out-tokens <output mean> --lambda-ms <billed duration, REPORT line>
```

**Paste back:** the `log_summary.py` output, `terraform state list`, the two access observations, the `cost_estimate.py` output.

## 3. Implementation (about 15 minutes)

Before changing anything, make sure the long question above is in `~/basic_logs.txt` (the "before").

```bash
cd ~/lecture-ai-engineering-2026-en 2>/dev/null || cd "$(git rev-parse --show-toplevel)"
git apply $HW/simplechat-changes/implementation/maxtokens-128.patch
git diff --stat                        # only simplechat/lambda/index.py
cd simplechat/terraform
terraform plan -out=day7.tfplan        # expect: Plan: 0 to add, 1 to change, 0 to destroy. (aws_lambda_function.chat)
terraform show -no-color day7.tfplan | sed -E 's/[0-9]{12}/<ACCOUNT_ID>/g; s/[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+/<EMAIL>/g' | grep -E "^Plan|will be|~ " 
terraform apply day7.tfplan
```

Ask the same long question in the browser. Then:

```bash
aws logs tail "/aws/lambda/$(terraform output -raw chat_lambda_function_name)" --since 5m --format detailed > ~/impl_logs.txt
python3 $HW/tools/log_summary.py ~/impl_logs.txt
```

Expected difference: output tokens stop at 128 and the stop reason is `max_tokens` (from the Nova response), the answer is cut off. If the plan wants to replace the bucket or distribution, stop.

**Roll back and prove it:**

```bash
cd "$(git rev-parse --show-toplevel)" && git restore simplechat/lambda/index.py && git status --short   # nothing under simplechat/
cd simplechat/terraform
terraform plan -out=day7.tfplan        # expect 0 to add, 1 to change, 0 to destroy
terraform apply day7.tfplan
```

**Paste back:** both plan summaries (last line + changed resources), `log_summary.py` for before and after, the cut-off answer text (or a few words of it), the rollback plan line.

## 4. Advanced 1: Gemini (about 40 minutes)

1. **Minimal request first** (from the course text). Put your key in a Codespaces secret or `export GEMINI_API_KEY=...` for this terminal only:

```bash
curl -s "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent" \
  -H "x-goog-api-key: $GEMINI_API_KEY" -H "Content-Type: application/json" \
  -d '{"contents":[{"role":"user","parts":[{"text":"Tell me the story of Momotaro in three lines."}]}]}'
```

Read the answer at `candidates[0].content.parts[0].text` and the tokens in `usageMetadata`. If you get 503 ("busy"), switch to `gemini-3.1-flash-lite` here and in `terraform.tfvars` below.

2. **Store the key outside Terraform** (never in tfvars, code or Git):

```bash
aws secretsmanager create-secret --name simplechat/gemini-api-key --secret-string "$GEMINI_API_KEY"
```

3. **Apply the code and Terraform changes:**

```bash
cd "$(git rev-parse --show-toplevel)"
cp $HW/simplechat-changes/advanced1/index.py simplechat/lambda/index.py
git apply $HW/simplechat-changes/advanced1/lambda.tf.patch
git diff --stat                                   # index.py and lambda.tf only
cd simplechat/terraform
# in terraform.tfvars set:  model_id = "gemini-3.5-flash-lite"   (replace the existing model_id line, do not add a second one)
terraform plan -out=day7.tfplan                   # expect: Plan: 0 to add, 2 to change, 0 to destroy.
```

Read the plan before applying: the IAM policy changes from Bedrock actions to `secretsmanager:GetSecretValue` on that one secret, and the Lambda gets new code and two environment variables (`MODEL_ID`, `GEMINI_SECRET_ARN`) while `SHARED_BEDROCK_ROLE_ARN` goes away.
Nothing may be destroyed. Redact the plan with the command from section 1 and keep the policy and environment lines.

```bash
terraform apply day7.tfplan
```

4. Ask the question in the browser, then the same long question as before. Get logs:

```bash
aws logs tail "/aws/lambda/$(terraform output -raw chat_lambda_function_name)" --since 10m --format detailed \
  --filter-pattern '?"Using model" ?"Gemini response" ?"Gemini call failed" ?REPORT ?Error' > ~/adv1_logs.txt
python3 $HW/tools/log_summary.py ~/adv1_logs.txt
```

5. **Look for a real failure and keep the evidence.** Likely ones: `429` (free-tier quota; send 10 questions quickly), `503` (model busy), `Error: No response content` with a `finishReason`, a 500 from IAM (`AccessDenied` on the secret).
Whatever you see, write down the log line, the status, the cause and the fix. Test the retry fix only if you saw 429 or 503: set `GEMINI_MAX_ATTEMPTS = 3` in `simplechat/lambda/index.py`, plan (expect 0/1/0), apply, repeat the load, compare.
If nothing fails, say so in `answer.md`; do not invent a failure.

**Paste back:** the minimal curl result (answer line and `usageMetadata`), the plan summary and IAM/env lines, `log_summary.py` output, the browser answer, and every failure with its log line.
Never paste the key.

6. **Restore Bedrock before Advanced 2:**

```bash
cd "$(git rev-parse --show-toplevel)"
git restore simplechat/lambda/index.py simplechat/terraform/lambda.tf
git status --short                               # nothing under simplechat/
cd simplechat/terraform
# in terraform.tfvars set:  model_id = "us.amazon.nova-lite-v1:0"
terraform plan -out=day7.tfplan                  # expect 0 to add, 2 to change, 0 to destroy (policy and Lambda)
terraform apply day7.tfplan
```

Check the browser answer and that the log shows `Using model: us.amazon.nova-lite-v1:0`. Leave the secret in place until cleanup if you may redo Advanced 1; otherwise delete it now (section 8).
**Paste back:** the restore plan line and the `Using model:` line.

## 5. Advanced 2-1: Blue/Green by hand (about 40 minutes)

Start from the baseline: `git status --short` shows nothing under `simplechat/`, `terraform.tfvars` has Nova Lite, and `terraform plan` says `No changes.`

```bash
cd "$(git rev-parse --show-toplevel)"
git apply $HW/simplechat-changes/advanced2/blue-green.patch
cp $HW/simplechat-changes/advanced2/lambda_alias.tf simplechat/terraform/lambda_alias.tf
cd simplechat/terraform
terraform fmt -check && terraform validate
terraform plan -out=day7.tfplan        # expect: 3 to add, 3 to change, 2 to destroy
terraform apply day7.tfplan
terraform output chat_lambda_latest_version      # normally 1
```

Check one browser answer (wait 1 to 2 minutes if you get 500). **Criteria are already written in `answer.md` (Advanced 2); do not change them after looking at results.**

Green change and canary. In `terraform.tfvars`, **replace** the model line and add two lines (a second `model_id` line breaks the plan):

```hcl
model_id       = "us.amazon.nova-micro-v1:0"
stable_version = "1"
canary_weight  = 0.1
```

```bash
terraform plan -out=day7.tfplan        # expect: 0 to add, 2 to change, 0 to destroy (Lambda and alias)
terraform apply day7.tfplan
bash $HW/tools/canary_run.sh 30 "Hello" canary_out
aws logs tail "/aws/lambda/$(terraform output -raw chat_lambda_function_name)" --since 10m --format detailed \
  --filter-pattern '?"Using model" ?"Bedrock response" ?REPORT ?Error' > ~/canary_logs.txt
python3 $HW/tools/log_summary.py ~/canary_logs.txt
python3 $HW/tools/answer_check.py canary_out --max-sentences 100
```

At a 10% weight, 30 calls give 3 or more Green calls only about 59% of the time (binomial calculation in `answer.md`). If you see fewer than 3 on version 2, run `canary_run.sh` again until you have 3 or more (about 75 calls make it 98%), and add the logs together. Decide with the criteria, in the order written.

Switch, then roll back, and time the rollback:

```bash
# switch: in terraform.tfvars set stable_version = "2" and canary_weight = 0
terraform plan -out=day7.tfplan        # one alias change, routing_config removed
terraform apply day7.tfplan
bash $HW/tools/canary_run.sh 10 "Hello" canary_out    # all 10 must be version 2

# rollback: set stable_version = "1" and time it
terraform plan -out=day7.tfplan
time terraform apply day7.tfplan
bash $HW/tools/canary_run.sh 10 "Hello" canary_out    # all 10 must be version 1
```

Record the time of the `terraform apply` (the rollback) and, if you want a second number, from starting the plan to the first version 1 call.

Drift:

```bash
FN=$(terraform output -raw chat_lambda_function_name)
aws lambda update-alias --function-name "$FN" --name live --function-version 2
terraform plan          # shows the alias being changed back; read it
```

My decision on which is authoritative is in `answer.md`; reconcile with `terraform apply` (or set `stable_version = "2"` if you really want version 2) and confirm `No changes.`

**Paste back:** every plan summary (alias, canary, switch, rollback), the `canary_run.sh` counts for each round, `log_summary.py`, `answer_check.py`, the rollback time, the drift plan excerpt and what you did.

## 6. Advanced 2-2: with an AI agent, approvals on (about 30 minutes)

1. Reset to the Blue baseline: `terraform.tfvars` back to Nova Lite, `stable_version` and `canary_weight` removed or `null` and `0`, `terraform plan` shows `No changes.`.
   (The alias files stay; they are part of the Advanced 2 baseline.)
2. Open Copilot Chat in **Agent mode** with auto-approve **off** (do not use "Approve all" or allow-lists).
3. Paste the prompt from `simplechat-changes/advanced2/ai_prompt_2-2.txt` (the Green change is described in it; `green-system-prompt.patch` is the same edit if you want to compare the agent's diff with mine). It stops three times: before applying Green, after measuring the canary, before the switch or rollback.
4. At each stop, read the commands, the plan and the **raw answers**, not only the agent's table. This time the Green change is a system prompt limiting answers to two sentences, and the canary question is a long one on purpose, so counts alone will not show whether the change works.
5. Save the agent's three reports and your approvals. Write down every mistake or rule violation (for example an `-auto-approve`, a `destroy`, an edit outside the allowed files), even small ones.

**Paste back:** the three reports, your decisions, the mistakes, and how it differed from 2-1.

## 7. Submit (about 15 minutes)

1. Paste everything above into the chat (redacted). Claude fills `answer.md` and `results/live_runs.txt` and removes the `TODO(live)` markers.
2. In `~/hw`, `git pull`, then check: `python3 Homework-07/tools/check_submission.py --forbid "<your account ID>" --forbid "<your email>"` must print `clean`.
3. Submit the repo link `https://github.com/machew-b/AI-Engineering-2026-Autumn` in the submission bin, as for Homeworks 1 to 6. The course asks for a pull request in your own fork; this repo is standalone and the work is on `main`, as before.

## 8. Cleanup (December 8, about 20 minutes)

```bash
cd simplechat/terraform
terraform plan -destroy                 # read it: only your resources
terraform destroy                       # type yes; CloudFront takes 3 to 10 minutes
cd ../.. && ./simplechat/scripts/delete-state-bucket.sh          # type the displayed bucket name
aws secretsmanager delete-secret --secret-id simplechat/gemini-api-key --force-delete-without-recovery
```

Then check the AWS console for S3, CloudFront, Lambda, API Gateway, Cognito, CloudWatch Logs, Secrets Manager; stop the Codespace; and delete or rotate the Gemini key if you do not need it.
Paste back the final `Destroy complete!` line (expect 36 resources, or more if you added some), the bucket deletion line (redact the account ID), and Claude updates the Cleanup section.

## If something goes wrong

| Symptom | Check |
|---|---|
| `AccessDeniedException` from Bedrock | Account verification is pending; the shared role takes over (add `?Switching` to the log filter). Not an error for the homework. |
| 401 in the browser after sign-in | Token expired; sign out and in. |
| 500 right after the alias is created | Permission propagation; wait 1 to 2 minutes. |
| `Attribute redefined` | You added a second `model_id` line; replace the old one. |
| `Saved plan is stale` | State changed after the plan; run `terraform plan -out=day7.tfplan` again. |
| Plan wants to replace the bucket or the distribution | Stop. Run `git diff` and find what changed. |
| `data.aws_secretsmanager_secret` not found | The secret does not exist yet or the name differs; run step 2 of Advanced 1. |
| Gemini 503 | Use `gemini-3.1-flash-lite`, or retry later. |
