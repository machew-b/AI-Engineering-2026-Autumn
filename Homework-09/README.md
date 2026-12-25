# Homework 09: Continuous Improvement 1: Data and Prompt Engineering

Level chosen: **Advanced** (make open-quri cheaper or faster while keeping answer quality).
The one change: each search returns **3 chunks instead of 5**.

The write-up is in [`answer.md`](./answer.md).

**Status:** complete (late: finished December 22, 2026; the due date was December 21). All results are from my own runs.

## What is in this folder

| Path | What it is |
|------|------------|
| `answer.md` | The submission write-up |
| `questions.jsonl` | 22 evaluation questions with expected answer, source and pass criterion |
| `changes/` | The Advanced change and the exercise prompt change, as patches for open-quri at `a5110e8` |
| `tools/run_questions.py` | Sends the questions and collects the traces |
| `tools/report.py` | Builds the before/after comparison in `results/` |
| `tools/build_local_index.py` | Builds the index from the public English course repository (the course's Drive index returned a 404) |
| `results/` | Ratings of both runs and the before/after comparison |

`runs/` (raw answers and excerpts) is git-ignored because this repository is public and the course materials are for students only.
