# Homework 08: MLOps and Model Lifecycle Management

Level chosen: **Advanced** (run the quality gate in GitHub Actions on every pull request, and confirm that it stops a change meant to fail).

The write-up is in [`answer.md`](./answer.md).

**Status:** complete (late: finished December 28, 2026; the due date was December 14). All results are from my own runs.

The gate stopped the change that removes the citation instruction ([failed run](https://github.com/machew-b/lecture-ai-engineering-2026-en/actions/runs/52136165725)) and passed it after the revert ([passing run](https://github.com/machew-b/lecture-ai-engineering-2026-en/actions/runs/52136406114)).

## What is in this folder

| Path | What it is |
|------|------------|
| `answer.md` | The submission write-up (course template: Exercise, Homework) |
| `tools/hw08.py` | Runs the steps in my fork: STEP 1 to 3, the workflow, the test branch and the revert |
| `changes/gate.yml` | The course's workflow template, used as `.github/workflows/gate.yml` in the fork |
| `changes/advanced-remove-citation.patch` | The change meant to fail: removes the citation instruction |
| `changes/CODEOWNERS` | Proposed owner review for the gate and its test data (not enabled) |
| `results/step*.txt`, `results/runs_summary*.json` | Exercise output and the MLflow values |
| `results/actions_runs.txt` | The two GitHub Actions runs |
| `results/offline_checks.txt` | Stage 0 experiments on what the gate catches and misses (no LLM calls) |

The course repo is `matsuolab/lecture-ai-engineering-2026-en`. This repo is a standalone repo, not a fork, so the pull request and Actions runs are in [my fork of the course repo](https://github.com/machew-b/lecture-ai-engineering-2026-en).

## Repeat the run (Windows, VS Code, Git Bash)

Clone the fork next to this repo, with `core.autocrlf=false` so the gate does not report a false "Evaluation set" change:

```bash
git clone -c core.autocrlf=false https://github.com/machew-b/lecture-ai-engineering-2026-en.git lec08-fork
cd lec08-fork
git switch lec08
export UV_PYTHON=3.12
uv sync --frozen
read -rsp "Gemini API key: " GEMINI_API_KEY; echo; export GEMINI_API_KEY
HW="<path to this repo>/Homework-08/tools/hw08.py"
uv run python "$HW" exercise
```

The Advanced commands are `workflow`, `trial`, `restore` and `publish` (see the top of `tools/hw08.py`). `trial` creates the branch `lec08-gate-test`, so delete an old one first.
