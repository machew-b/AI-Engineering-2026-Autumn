# Homework 9 runbook: the parts that need your computer

Claude could not do the live runs: it has no Gemini key and no access to the student-only course index.
Everything else is prepared. This guide is not part of the submission; `answer.md` is.

## Decisions already made for you

| Decision | Choice | Why |
|---|---|---|
| Level | Advanced | Your rule for every homework. |
| Provider | Gemini `gemini-3.5-flash-lite` | Free, and you already have the key. |
| Where to work | Git Bash in your local VS Code | It is your usual setup. The course recommends WSL on Windows and this runbook has not been tested on Windows, so use WSL if a step fails here. |
| What to start | Only `demo-api`, not the web UI | Needs only `uv`, no Node or pnpm. The scripts send the questions. |
| The one change | 5 to 3 chunks per search | Targets input tokens and keeps model and prompt fixed. |
| AWS | Not used | This homework runs locally. |

## 0. Setup (Git Bash in VS Code)

Push the `Homework-09` folder to your repo first, then:

```bash
deactivate 2>/dev/null
export PYTHONUTF8=1                  # Windows: lets the trace print Japanese text
export GP="$HOME/Documents/GitHub Projects"
export OQ="$GP/open-quri"
export HW="$GP/AI Engineering 2026 Autumn/Homework-09"
uv --version                         # needs 0.12.10 or later: uv self update
git clone -c core.autocrlf=false https://github.com/matsuolab/open-quri.git "$OQ"
git -C "$OQ" checkout a5110e8
cd "$OQ"
uv sync --frozen --package quri-demo-api
cp apps/demo-api/.env.example apps/demo-api/.env
code apps/demo-api/.env
```

In `.env`, replace the first three lines with these, and keep the two `QURI_TRACE` lines:

```text
LLM_PROVIDER=gemini
GEMINI_API_KEY=your-key
ANSWER_AGENT_MODEL_NAME=gemini-3.5-flash-lite
```

Never paste the key into the chat or commit it.

Download `aie-index-gemini.zip` from the
[course index folder](https://drive.google.com/drive/folders/1kOOZ3clEJuBNbzxcH8nkg7p2XpcSaYO) (student account), then:

```bash
unzip "$HOME/Downloads/aie-index-gemini.zip" -d apps/demo-api
ls apps/demo-api/data/index.sqlite
```

Open a second Git Bash terminal for the runs. **In each terminal, run the five `export` lines above first.**

## 1. Start the server (terminal 1)

```bash
cd "$OQ/apps/demo-api"
uv run uvicorn "src.main:create_app" --factory --host 127.0.0.1 --port 8001
```

**After every patch or `git checkout` below, stop it with Ctrl+C and run this command again.**

## 2. Before run (terminal 2)

```bash
cd "$HW"
python3 tools/run_questions.py --run before --open-quri "$OQ"
```

22 questions with a 45 second pause take at least 16 minutes. Keep the laptop plugged in and awake.

## 3. Exercise change (one question)

```bash
tr -d '\r' < "$HW/changes/exercise-system-prompt.patch" | git -C "$OQ" apply    # restart the server
python3 tools/run_questions.py --run exercise_after --only q01 --open-quri "$OQ"
git -C "$OQ" checkout -- packages                                               # restart the server
```

## 4. Advanced change and after run

```bash
tr -d '\r' < "$HW/changes/advanced-top-k-3.patch" | git -C "$OQ" apply          # restart the server
python3 tools/run_questions.py --run after --open-quri "$OQ"
git -C "$OQ" checkout -- apps                                                   # then stop the server
```

## 5. Send the runs to Claude

Upload `before.jsonl`, `after.jsonl` and `exercise_after.jsonl` from `Homework-09/runs/` **to the chat only**.
They contain course-material excerpts, so they stay out of this public repo.
Claude then rates the answers against `questions.jsonl`, builds `results/comparison.md`, and fills `answer.md`.
Open the materials and spot-check the ratings yourself before submitting.

## If something goes wrong

| Symptom | What to do |
|---|---|
| The script stops after three failures | Wait, then run the same command again. Finished questions are skipped. |
| `vector_search returned nothing` | The embedding rate limit. The script retries; use `--delay 75` if it repeats. |
| Repeated 503, or the daily limit | Continue the next day. If you change the model, delete `runs/` and redo both runs with the same model. |
| `system prompt differs from the baseline` | Run `git -C "$OQ" checkout -- packages` and restart the server. |
| `more than 3 chunks` in the after run | Apply the top-k patch and restart the server. |
| Embedding model mismatch at startup | You unzipped the OpenAI index. Use `aie-index-gemini.zip`. |
| An expected answer disagrees with the Japanese slide | Tell Claude. The slides in the index are what counts, and the expected answer should be fixed before rating. |
