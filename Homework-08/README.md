# Homework 08: MLOps and Model Lifecycle Management

Level chosen: **Advanced** (run the quality gate in GitHub Actions on every pull request, and confirm that it stops a change meant to fail).

The write-up is in [`answer.md`](./answer.md).

**Status:** in progress (late: the due date was December 14, 2026). The offline checks are done. The live runs, which need my Gemini API key, are not done yet.

## What is in this folder

| Path | What it is |
|------|------------|
| `answer.md` | The submission write-up (course template: Exercise, Homework) |
| `tools/hw08.py` | Runs the live steps in my fork: STEP 1 to 3, the trial branch, the revert, and saving the results |
| `changes/gate.yml` | The course's workflow template, to be copied to `.github/workflows/gate.yml` in the fork |
| `changes/advanced-remove-citation.patch` | The change meant to fail: removes the citation instruction |
| `changes/CODEOWNERS` | Proposed owner review for the gate and its test data |
| `results/offline_checks.txt` | Stage 0 experiments on what the gate catches and misses (no LLM calls) |

The course repo is `matsuolab/lecture-ai-engineering-2026-en`. This repo is a standalone repo, not a fork, so the pull request and Actions runs happen in my fork of the course repo.

## Run the live steps (Windows, VS Code, Git Bash)

Fork the course repo on GitHub first. Then clone the fork next to this repo, not inside it:

```bash
cd ~/Documents/"GitHub Projects"
git clone -c core.autocrlf=false https://github.com/machew-b/lecture-ai-engineering-2026-en.git
cd lecture-ai-engineering-2026-en
git switch -c lec08
uv sync --frozen
read -rsp "Gemini API key: " GEMINI_API_KEY; echo; export GEMINI_API_KEY
HW="$HOME/Documents/GitHub Projects/AI Engineering 2026 Autumn/Homework-08/tools/hw08.py"
```

`core.autocrlf=false` keeps the files byte-identical, so the gate does not report a false "Evaluation set" change. The key stays in this terminal only.

Exercise:

```bash
uv run python "$HW" exercise
uv run python "$HW" publish
```

Advanced: add `GEMINI_API_KEY` under the fork's **Settings → Secrets and variables → Actions**, then:

```bash
uv run python "$HW" workflow
uv run python "$HW" trial      # open the printed link, create the pull request, wait for the red check
uv run python "$HW" restore    # wait for the green check
uv run python "$HW" collect
uv run python "$HW" publish
```

Copy the Stage 0 and Stage 1 log text of the red run and the green run from the pull request's **Details** pages into `lectures/08/results/actions_log.txt` before the last `publish`. Close the trial pull request without merging, and open a pull request from `lec08` to `main` in the fork.
