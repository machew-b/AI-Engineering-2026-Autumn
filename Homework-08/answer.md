# Lecture 8 Answer

Course: AI Engineering Practice Course 2026 (Matsuo-Iwasawa Lab, UTokyo)
Submission: this repository (`machew-b/AI-Engineering-2026-Autumn`), folder `Homework-08`
Level attempted: **Advanced**
Completed on December 28, 2026 (late; the due date was December 14), from my own runs.

## Environment

- Exercise: my own Windows computer (VS Code, Git Bash), not Codespaces. My fork of the course repo, cloned with `core.autocrlf=false`, branch `lec08` from course commit `0a1db14`, Python 3.12, MLflow 3.18.0.
- Homework: GitHub Actions in the same fork.
- Model: `gemini-3.5-flash-lite` in every run.

## Exercise

- **STEP 1–3 decisions (pass / fail):** STEP 1 **pass** (3/3). STEP 2 **fail** (0/3, exit code 1), although all 30 tests passed. STEP 3 **fail** on the first try (2/3), **pass** on the retry (3/3).
- **Why STEP 2 failed, based on the runs and traces:** I removed the one line in `INSTRUCTIONS` that asks for citations. All three answers lost their citations, so the citation and expected-lecture rules failed. The search rules still passed, and the traces show that search returned pages from the expected lecture for every case. So the problem was in writing the answer (the instructions), not in retrieval. Model, tool, index and `top_k` values were the same as in STEP 1.

| Run | Instructions | Pass rate | Citation rate | Requests per question | Input / output tokens | Latency mean / median / max (s) |
|---|---|---|---|---|---|---|
| step1 | `28311a20723b` | 1.00 | 1.00 | 2.33 | 10,107 / 574 | 4.5 / 3.3 / 7.3 |
| no-citations | `189ff346c6ad` | 0.00 | 0.00 | 2.33 | 9,842 / 590 | 6.3 / 3.5 / 12.5 |
| restored (first) | `28311a20723b` | 0.67 | 0.67 | 2.33 | 9,992 / 705 | 5.7 / 6.0 / 7.9 |
| restored (retry) | `28311a20723b` | 1.00 | 1.00 | 2.33 | 10,107 / 685 | 5.2 / 3.7 / 9.1 |

Unchanged in all four runs: `tools_sha=e67806e80b63`, `index_sha=330f1c05596a`, `rag_top_k=5`. The values are exported from MLflow by [`tools/hw08.py`](./tools/hw08.py) into [`results/runs_summary_first.json`](./results/runs_summary_first.json) (first try) and [`results/runs_summary.json`](./results/runs_summary.json) (with the retry). I did not use the MLflow web screen.

- **Notes or questions:**
  - **The STEP 3 failure was a format miss, not missing sources.** `lec03-loop` failed with the same instructions fingerprint as STEP 1. I printed the answer: it did cite, but as `(Lecture 3, slide 12)`. The gate's pattern needs a page form such as `p.12`, so it counted no citation. The instruction says to cite the supplied `citation` label, and the model did not do that this time.
  - So one unchanged setup gave both a pass and a fail. With one round and three cases, a red result can come from output variation. Rounds with `--repeat` would show how often this happens; I did not measure it.
  - The slides show values from the Japanese edition (instructions `b922c00126d0`, 28 tests). The English repo gives `28311a20723b` and 30 tests.
  - With Git's `core.autocrlf=true` (the usual Git for Windows setting), the gate reports "Evaluation set" as changed although nothing was edited, because line endings change the file's hash. Claude found this on Linux with that setting, and I cloned with `false` to avoid it.

## Homework

- **Level:** Advanced
- **What you did:** I added the course's workflow as `.github/workflows/gate.yml` on `lec08` in my fork and registered `GEMINI_API_KEY` as an Actions secret. I pushed branch `lec08-gate-test` with the citation line removed, opened [pull request #1](https://github.com/machew-b/lecture-ai-engineering-2026-en/pull/1) into `lec08`, watched the check fail, then ran `git revert` and watched it pass. The pull request is for testing only and is not to be merged.
- **Results:** ([`results/actions_runs.txt`](./results/actions_runs.txt))

| Actions run | Stage 0 | Stage 1 | Check |
|---|---|---|---|
| [Citation line removed](https://github.com/machew-b/lecture-ai-engineering-2026-en/actions/runs/52136165725) | 30 passed; changed: Instructions | 0/3 passed; citation rate 0.00 | ✗ failed, exit code 1 |
| [After the revert](https://github.com/machew-b/lecture-ai-engineering-2026-en/actions/runs/52136406114) | 30 passed; changed: none | 3/3 passed; citation rate 1.00 | ✓ passed |

- Stage 0 alone would have let the bad change through: it reported the changed instructions and still passed. Only Stage 1, which calls the model, stopped it.
- **Notes or questions:**
  - **503 errors nearly failed the good change.** The passing run hit "model is busy" three times. `lec03-loop` used both of its two retries, so one more 503 would have ended the run with exit code 2 and a red check for a correct change. It also made the job much longer (2 min 11 s against 27 s). A CI gate should show "could not measure" differently from "quality dropped".

### What the gate catches and misses (offline, Stage 0 only, no LLM calls)

| Change | Stage 0 result | What it means |
|---|---|---|
| None | Pass, 30 tests, no change since baseline | Starting point |
| Citation line removed | Pass, reports "Instructions" changed | Tests cannot see the quality drop; Stage 1 is needed |
| Regression set cut from 3 cases to 1 | Pass, reports "Evaluation set" changed | A pull request can shrink the test and is only told so |
| Citation rule forced to True | Fail, 2 tests | Caught, but only because the tests were left unchanged |

The citation pattern also rejects `Lecture 2 materials, p.52` and accepts the made-up page `Lecture 2 · PDF p.99999`: it checks the form of a citation, not whether the page was retrieved ([`results/offline_checks.txt`](./results/offline_checks.txt)).

### Keeping the gate from being rewritten (proposal, not enabled)

The template runs on `pull_request`, so the workflow, gate code and test data come from the pull request's own merged version. Whoever writes the change can also weaken the check that judges it. I would add:

1. **Branch protection** on the target branch: require a pull request and require the `gate` status check to pass.
2. **CODEOWNERS** ([`changes/CODEOWNERS`](./changes/CODEOWNERS)) for `.github/`, `app/gate.py`, `data/eval/` and `tests/test_gate.py`, with "Require review from Code Owners". A required check alone is not enough, because a pull request can edit the job so that it always succeeds under the same name.
3. **Fail when the key is missing.** With no `GEMINI_API_KEY`, the template only warns and skips Stage 1, so the job can pass a change that was never measured.

A limit for my own setup: the author of a pull request cannot approve it, so in a one-person fork, required owner review needs a second person or an administrator bypass.

## Use of AI tools

- Claude ran the offline checks, wrote `tools/hw08.py` and drafted this file from my results. It rehearsed the script with a fake model; no numbers from that rehearsal appear here.
- What I confirmed myself: I ran STEP 1–3 and the retry on my computer with my own key, printed the failed STEP 3 answer, pushed the test branch, opened the pull request, and saw the failed and passed Stage 1 logs on GitHub.
