# Lecture 8 Answer

Course: AI Engineering Practice Course 2026 (Matsuo-Iwasawa Lab, UTokyo)
Submission: this repository (`machew-b/AI-Engineering-2026-Autumn`), folder `Homework-08`
Level attempted: **Advanced**

> Status of this file: draft. Lines marked TODO(live) need my own live runs and are not results yet.

## Exercise

- **STEP 1–3 decisions (pass / fail):** TODO(live)
- **Why STEP 2 failed, based on the runs and traces:** TODO(live)
- **Notes or questions:**
  - The slides show values from the Japanese edition (instructions `b922c00126d0`, 28 tests). The English course repo at `0a1db14` gives `28311a20723b` and 30 tests, and `189ff346c6ad` with the citation line removed ([`results/offline_checks.txt`](./results/offline_checks.txt)).
  - With Git's `core.autocrlf=true` (the usual Git for Windows setting), the gate reported "Evaluation set" as changed although nothing was edited, because the file's line endings and so its hash differ. I clone with `core.autocrlf=false` to avoid this. (Checked by Claude on Linux with that setting.)

## Homework

- **Level:** Advanced
- **What you did:** TODO(live)
- **Results:**
  - Actions run with the citation line removed: TODO(live)
  - Actions run after the revert: TODO(live)
  - What Stage 0 and Stage 1 showed: TODO(live)
- **Notes or questions:**

### What the gate catches and misses (offline, Stage 0 only, no LLM calls)

| Change | Stage 0 result | What it means |
|---|---|---|
| None | Pass, 30 tests, no change since baseline | Starting point |
| Citation line removed | Pass, reports "Instructions" changed | Tests cannot see the quality drop; Stage 1 is needed |
| Regression set cut from 3 cases to 1 | Pass, reports "Evaluation set" changed | A pull request can shrink the test and is only told so |
| Citation rule forced to True | Fail, 2 tests | Caught, but only because the tests were left unchanged |

The citation pattern also rejects `Lecture 2 materials, p.52` and accepts the made-up page `Lecture 2 · PDF p.99999`: it checks the form of a citation, not whether the page was retrieved.

### Keeping the gate from being rewritten (proposal, not enabled)

The template runs on `pull_request`, so the workflow, gate code and test data come from the pull request's own merged version. Whoever writes the change can also weaken the check that judges it. I would add:

1. **Branch protection** on the target branch: require a pull request and require the `gate` status check to pass.
2. **CODEOWNERS** ([`changes/CODEOWNERS`](./changes/CODEOWNERS)) for `.github/`, `app/gate.py`, `data/eval/` and `tests/test_gate.py`, with "Require review from Code Owners". A required check alone is not enough, because a pull request can edit the job so that it always succeeds under the same name.
3. **Fail when the key is missing.** With no `GEMINI_API_KEY`, the template only warns and skips Stage 1, so the job can pass a change that was never measured.

A limit for my own setup: the author of a pull request cannot approve it, so in a one-person fork, required owner review needs a second person or an administrator bypass.

## Use of AI tools

- Claude ran the offline checks above, wrote `tools/hw08.py` and drafted this file. It rehearsed the script with a fake model; no numbers from that rehearsal appear here.
- What I confirmed myself: TODO(live)
