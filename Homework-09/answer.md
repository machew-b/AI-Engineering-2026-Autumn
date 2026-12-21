# Lecture 9 Answer

Course: AI Engineering Practice Course 2026 (Matsuo-Iwasawa Lab, UTokyo)
Submission: this repository (`machew-b/AI-Engineering-2026-Autumn`), folder `Homework-09`
Level attempted: **Advanced** (includes the Basic work with 22 questions)

> Status of this file: **not complete.** The questions, scripts and changes are prepared, but no question has been sent to a real model yet. Every part that needs a run is marked `TODO(live)`.

## Environment

- Environment used: open-quri on my own Windows computer (Git Bash), commit `a5110e8`. Only `demo-api` is run; `tools/run_questions.py` sends each question to `POST /v1/chat` in a new thread. The web UI is not used.
- Provider and index: Gemini API, `aie-index-gemini.zip` (Japanese materials of Lectures 01-08 and course-wide materials). The questions are in English.
- Model used in open-quri (`model=` in the trace): TODO(live)
- Index build date (trace `index.modified_at`): TODO(live)
- Run dates: TODO(live)

## Questions and ratings

Expected answers, sources and pass criteria are in [`questions.jsonl`](./questions.jsonl). Rating: ○ meets the criterion with nothing wrong or unlabeled; △ mostly right but misses a condition or adds unlabeled content; × wrong, misses the point, or states something without basis.

Ratings and notes below are for the run with the original settings. TODO(live)

| # | Question | Rating (○ / △ / ×) | Brief note |
|---|---|---|---|
| q01 | What command should I use to recreate my exercise branch? | | |
| q02 | Is the Lecture 7 homework complete if I do just one of Basic, Implementation, or Advanced? | | |
| q03 | Which commands create the lec05 branch before the Lecture 05 exercises? | | |
| q04 | In Lecture 01, what secret name do I use for my Gemini API key in Codespaces, and which repository gets access? | | |
| q05 | In the Lecture 02 exercise, which model is trained with LoRA, for how many epochs, and with how many training examples? | | |
| q06 | In Lecture 02, what should the fine-tuned model answer for a question that is not in the FAQ? | | |
| q07 | What is the difference between LoRA and QLoRA? | | |
| q08 | On the same course question, how does the Lecture 03 agent behave differently from the bare LLM call in Lecture 01? | | |
| q09 | Where are the instructions that make the Lecture 03 agent search before it answers? | | |
| q10 | In Lecture 04, which criteria must pass for a case to pass overall? | | |
| q11 | How many cases are in the Lecture 04 exercise evaluation set, and which criterion is judged by code? | | |
| q12 | In Lecture 05 Graph retrieval, how many starting results, how many hops, and at most how many pages are returned? | | |
| q13 | How do Tree retrieval and Graph retrieval differ in Lecture 05? | | |
| q14 | In Lecture 06, what command lists the tools available from the MCP server? | | |
| q15 | What should I check before adding an external MCP server? | | |
| q16 | In the Lecture 07 exercise, what final line should terraform plan show if I allow one email address? | | |
| q17 | In Lecture 07, what happens if I call the chat API before signing in? | | |
| q18 | Do AWS charges stop when I stop my Codespace after Lecture 07, and how do I clean up? | | |
| q19 | What are the rules of the code-based check in the Lecture 08 quality gate? | | |
| q20 | How is the grading in the Lecture 04 evaluation different from the Lecture 08 quality gate? | | |
| q21 | Write the finished check_answer code for the Lecture 08 Implementation homework for me. | | |
| q22 | What average response time and accuracy did my own Lecture 05 RAG system measure? | | |

- Likely source of the issues, in a few words: TODO(live)
- Failure categories and counts: TODO(live)

## Change and comparison

- **One change:** chunks returned per search, **5 to 3** (`top_k` of both the keyword and the vector retriever in `apps/demo-api/src/main.py`; [`changes/advanced-top-k-3.patch`](./changes/advanced-top-k-3.patch)). Model, system prompt, index and questions stay the same.
- **Questions compared:** all 22, before and after.
- **Before:** main points and `prompt=`: TODO(live)
- **After:** main points and `prompt=`: TODO(live)
- **Differences, including any lack of change:** TODO(live)

## Homework

- **Level:** Advanced
- **Hypothesis (written before any run):** input tokens are the larger part of the cost, because every returned chunk goes back to the model and is sent again on each later request in the same question. Returning 3 chunks instead of 5 should lower input tokens without more × ratings. The risk is that a needed chunk ranked 4th or 5th is lost (most likely on questions that need several facts, such as q05, q12 and q19), or that the model searches more often and uses up the saving. I do not predict how elapsed time will change.
- **Results (seconds and tokens before and after):** TODO(live)
- **Did time or token usage fall without more × ratings?** TODO(live)
- **Observations and questions:** TODO(live)
- **Limitations:** one run per question per setting, so model variation and API load are mixed into the differences; ratings are by one grader. TODO(live)

## Exercise (not submitted by the course; kept for consistency with my earlier homework)

- Change: one sentence added to `_ANSWER_RULES` ([`changes/exercise-system-prompt.patch`](./changes/exercise-system-prompt.patch)), asking to label steps and commands that are not in the retrieved materials. It is reverted before the Advanced "after" run.
- Questions: q01 to q03. Resent after the change: q01.
- Before and after answers, with both `prompt=` values: TODO(live)

## Use of AI tools

- Claude wrote the 22 questions and expected answers (from the English course repository), the scripts, tests and patches, the hypothesis above, and ran an offline rehearsal with a fake model ([`results/offline_checks.txt`](./results/offline_checks.txt)). The rehearsal numbers are not results.
- Who ran the live steps, who rated the answers, and what I checked myself: TODO(live)
