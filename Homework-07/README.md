# Homework 07: Cloud Infrastructure, Deployment, and Scaling

Level chosen: **Advanced** (Advanced 1: switch the LLM endpoint from Bedrock to the Gemini API; Advanced 2: Blue/Green with a Lambda alias, by hand and then with an AI agent under approvals).
The slides ask for the four levels in order, so Basic and Implementation are done first.
The in-class exercise (deploy the `simplechat` Bedrock chat app to my own AWS account with Terraform, read the plan, check sign-in, answers and logs) is recorded in the Exercise section.

The write-up is in [`answer.md`](./answer.md), including the `Exercise`, `Homework` and `Cleanup` sections. The step-by-step list of what to run in the AWS account is in [`GUIDE.md`](./GUIDE.md).

**Status:** the code, tests, cost model and predictions are done and checked offline. The live AWS results are filled into `answer.md` from my own run; any line still marked `TODO(live)` is not done yet.

## What is in this folder

| Path | What it is |
|------|------------|
| `answer.md` | The submission write-up (course template order: Exercise, Homework by level, Cleanup) |
| `GUIDE.md` | Runbook: the commands to run in my AWS account, in order, with what to paste back |
| `simplechat-changes/implementation/maxtokens-128.patch` | Implementation: `maxTokens` 512 to 128 |
| `simplechat-changes/advanced1/index.py` | Advanced 1: the Lambda handler that calls Gemini (replaces `simplechat/lambda/index.py`) |
| `simplechat-changes/advanced1/lambda.tf.patch` | Advanced 1: Secrets Manager lookup, one-secret IAM permission, new environment variable |
| `simplechat-changes/advanced2/lambda_alias.tf` | Advanced 2: the `live` alias with weighted routing and a safety precondition |
| `simplechat-changes/advanced2/blue-green.patch` | Advanced 2: `publish = true`, API Gateway to the alias, the two variables and the output |
| `simplechat-changes/advanced2/green-system-prompt.patch` | Advanced 2-2: the Green change (a system prompt limiting answers to two sentences) |
| `simplechat-changes/advanced2/ai_prompt_2-2.txt` | Advanced 2-2: the prompt for the agent |
| `tools/log_summary.py` | Per-version duration, tokens, stop reasons and errors from `aws logs tail --format detailed` |
| `tools/canary_run.sh`, `tools/answer_check.py` | The 30-call canary loop with the answers saved, and a per-version comparison of the answers |
| `tools/cost_estimate.py` | Monthly estimate (Basic) from measured or assumed tokens, with the rates and their sources |
| `tools/redact.sh`, `tools/check_submission.py` | Redact IDs, emails and URLs before pasting; check the folder for leaks and unfinished markers before pushing |
| `tools/verify_patches.sh` | Clones the course repo at `lec07-start`, applies every change and parses the Terraform |
| `tests/` | 45 offline tests (the Gemini handler with a fake Gemini and Secrets Manager, and the tools) |
| `results/offline_checks.txt` | Output of the tests and the patch check |
| `results/cost_estimate_scenarios.txt` | The assumed-usage cost scenarios used in `answer.md` |
| `results/live_runs.txt` | Live output from my AWS run, redacted (filled during the run) |
| `.gitignore` | Keeps plans, state, `terraform.tfvars`, `backend.hcl`, keys and canary answers out of git |

The course repo is `matsuolab/lecture-ai-engineering-2026-en`. This repo is a standalone repo, not a fork, so the changes are kept as patches and files to apply to a clone of the course repo (tag `lec07-start`, commit `b2da2ad`) instead of being inherited.

## Run the offline checks

No AWS account or key is needed:

```bash
cd Homework-07
pip install pytest python-hcl2
python -m pytest -q tests              # 45 passed
bash tools/verify_patches.sh           # clones the course repo; expects "all patches apply"
python tools/cost_estimate.py --scenarios
python tools/check_submission.py       # exit 0 = clean, 1 = leak, 2 = unfinished TODO(live) markers
```

## Steps that need my own accounts

1. AWS: the course account, signed in with `aws sso login` (see `GUIDE.md`, sections 0 to 6).
2. Gemini: an API key from https://aistudio.google.com/apikey, stored only in AWS Secrets Manager (Advanced 1).
3. Cleanup after submitting (section 8 of `GUIDE.md`): `terraform destroy`, delete the state bucket, delete the Gemini secret, stop the Codespace. Charges continue until then.
