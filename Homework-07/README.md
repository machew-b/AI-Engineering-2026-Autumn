# Homework 07: Cloud Infrastructure, Deployment, and Scaling

Level chosen: **Advanced** (Advanced 1: switch the LLM endpoint from Bedrock to the Gemini API; Advanced 2: Blue/Green with a Lambda alias, by hand and then with an AI agent under approvals).
The slides ask for the four levels in order, so Basic and Implementation are done first.
The in-class exercise (deploy the `simplechat` Bedrock chat app to my own AWS account with Terraform, read the plan, check sign-in, answers and logs) is recorded in the Exercise section.

The write-up is in [`answer.md`](./answer.md), including the `Exercise`, `Homework` and `Cleanup` sections.

**Status:** complete. All levels and the AWS cleanup were done between December 7 and December 20, 2026 (late; the due date was December 7), from my own runs. The AWS account holds nothing from this homework any more. `answer.md` says where the work went wrong and where I am not sure.

## What is in this folder

| Path | What it is |
|------|------------|
| `answer.md` | The submission write-up (course template order: Exercise, Homework by level, Cleanup) |
| `results/live_runs.txt` | Redacted output of my AWS runs, in the order of the levels (no account ID, email, URL, password or key) |
| `results/offline_checks.txt`, `results/cost_estimate_scenarios.txt` | Offline test and patch checks, and the assumed-usage cost scenarios used in `answer.md` |
| `simplechat-changes/implementation/maxtokens-128.patch` | Implementation: `maxTokens` 512 to 128 |
| `simplechat-changes/advanced1/index.py` | Advanced 1: the Lambda handler that calls Gemini (replaces `simplechat/lambda/index.py`) |
| `simplechat-changes/advanced1/lambda.tf.patch` | Advanced 1: Secrets Manager lookup, one-secret IAM permission, new environment variable |
| `simplechat-changes/advanced2/lambda_alias.tf`, `blue-green.patch` | Advanced 2: the `live` alias with weighted routing and a safety precondition; `publish = true`, API Gateway to the alias, the two variables and the output |
| `simplechat-changes/advanced2/green-system-prompt.patch` | Advanced 2-2: the Green change (a system prompt limiting answers to two sentences) |
| `simplechat-changes/advanced2/ai_prompt_2-2.txt` | Advanced 2-2: the exact prompt I gave the agent |
| `tools/log_summary.py` | Per-version duration, tokens, stop reasons and errors from `aws logs tail --format detailed` |
| `tools/canary_run.sh`, `tools/answer_check.py` | The canary loop with the answers saved, and a per-version comparison of the answers |
| `tools/cost_estimate.py` | Monthly estimate (Basic) from measured or assumed tokens, with the rates and their sources |
| `tools/redact.sh`, `tools/check_submission.py` | Redact IDs, emails and URLs before sharing output; check the folder for leaks before pushing |
| `tools/verify_patches.sh` | Clones the course repo at `lec07-start`, applies every change and parses the Terraform |
| `tests/` | 45 offline tests (the Gemini handler with a fake Gemini and Secrets Manager, and the tools) |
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

Running the live parts needs an AWS account from the course, and a Gemini API key stored only in AWS Secrets Manager (Advanced 1). Both were deleted after this homework.
