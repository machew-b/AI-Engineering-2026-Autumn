# Homework 09: Continuous Improvement 1: Data and Prompt Engineering

Level chosen: **Advanced** (make open-quri cheaper or faster while keeping answer quality).
The one change: each search returns **3 chunks instead of 5**.

The write-up is in [`answer.md`](./answer.md).

**Status:** in progress. Questions, patches, scripts and tests are ready. The live runs, ratings and results are not done yet; [`GUIDE.md`](./GUIDE.md) has the steps.

## What is in this folder

| Path | What it is |
|------|------------|
| `answer.md` | The submission write-up (order of the course template, then the exercise) |
| `GUIDE.md` | Runbook for the live runs |
| `questions.jsonl` | 22 evaluation questions with expected answer, source and pass criterion |
| `changes/advanced-top-k-3.patch` | Advanced: the one change, for open-quri at `a5110e8` |
| `changes/exercise-system-prompt.patch` | Exercise STEP 3: the added system prompt sentence |
| `tools/run_questions.py` | Sends the questions, collects traces, resumes after rate limits, refuses a run with the wrong settings |
| `tools/report.py` | Review sheets (private) and the before/after comparison (no answer or material text) |
| `tools/check_submission.py` | Checks for keys, raw traces, material files and unfinished markers |
| `tests/` | Offline tests, and the fake-model server used for the rehearsal |
| `results/` | Checks run so far; the comparison and ratings go here |

`runs/` (raw answers and excerpts) is git-ignored because this repository is public and the course materials are for students only.

## Run the offline checks

```bash
cd Homework-09
python -m pytest -q tests          # 11 passed
python tools/check_submission.py   # exit 0 = clean, 1 = leak, 2 = unfinished markers
```
