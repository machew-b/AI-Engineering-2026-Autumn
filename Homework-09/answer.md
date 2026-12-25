# Lecture 9 Answer

Course: AI Engineering Practice Course 2026 (Matsuo-Iwasawa Lab, UTokyo)
Submission: this repository (`machew-b/AI-Engineering-2026-Autumn`), folder `Homework-09`
Level attempted: **Advanced** (includes the Basic work with 22 questions)
Completed on December 22, 2026 (late; the due date was December 21), from my own runs.

## Environment

- Where it ran: open-quri commit `a5110e8` on my own Windows computer (Git Bash). Only `demo-api` was started; `tools/run_questions.py` sent each question to `POST /v1/chat`, one new thread per question. The web UI was not used.
- Model (`model=` in the trace): `gemini-3.5-flash-lite`, the same in every run. System prompt hash (`prompt=`): `e8bc154203bc` for the Basic and Advanced runs.
- **Index (a deviation):** the course's index folder on Google Drive returned a 404 (the link in `lectures/09/problem.md` is the one I used), so I could not download `aie-index-gemini.zip`. I built the index myself with open-quri's own `build_index`, using [`tools/build_local_index.py`](./tools/build_local_index.py). Its input is the public English course repository: `lectures/01` to `lectures/08` `problem.md`, `data/glossary.json` and `README.md`, cut into sections of at most about 1,800 characters, with Gemini embeddings. It holds no lecture slides or transcripts. Built at 2026-12-22T11:58:56+08:00 (trace `index.modified_at`). Results are therefore not directly comparable with the course's Japanese index.
- Run times (trace `ts`, UTC+8, December 22): original settings 12:01 to 12:55; exercise question 15:25; Advanced change 15:26 to 15:51.
- The free tier returned 503 "high demand" errors during both runs. The script retried those questions, so some times include waiting.

## Questions and ratings

Expected answers, sources and pass criteria are in [`questions.jsonl`](./questions.jsonl); the expected answers come from the English course repository. Rating: ○ meets the criterion with nothing wrong; △ meets it but contains a wrong or unsupported detail or a flaw; × misses the criterion or its main answer is wrong. Questions were asked in English.

Ratings below are for the run with the original settings (5 chunks per search).

| # | Question | Rating (○ / △ / ×) | Brief note |
|---|---|---|---|
| q01 | What command should I use to recreate my exercise branch? | ○ | Correct commands, no `git branch -D`; does not mention the 'branch already exists' case. |
| q02 | Is the Lecture 7 homework complete if I do just one of Basic, Implementation, or Advanced? | ○ | Says no: Lecture 7 levels are done in order (quotes the rule). |
| q03 | Which commands create the lec05 branch before the Lecture 05 exercises? | ○ | All four commands. |
| q04 | In Lecture 01, what secret name do I use for my Gemini API key in Codespaces, and which repository gets access? | ○ | GEMINI_API_KEY and your own fork. |
| q05 | In the Lecture 02 exercise, which model is trained with LoRA, for how many epochs, and with how many training examples? | ○ | Qwen/Qwen3.5-0.8B, 20 epochs, 14 examples. |
| q06 | In Lecture 02, what should the fine-tuned model answer for a question that is not in the FAQ? | ○ | 'Confirmation is needed' and needs_review true. |
| q07 | What is the difference between LoRA and QLoRA? | ○ | Frozen weights and low-rank matrices; QLoRA adds 4-bit quantization. |
| q08 | On the same course question, how does the Lecture 03 agent behave differently from the bare LLM call in Lecture 01? | △ | Describes the agent loop only; never says the bare call has no course lookup and may guess. |
| q09 | Where are the instructions that make the Lecture 03 agent search before it answers? | ○ | Both places, with correct paths. |
| q10 | In Lecture 04, which criteria must pass for a case to pass overall? | ○ | The four required criteria; Clarity informational. |
| q11 | How many cases are in the Lecture 04 exercise evaluation set, and which criterion is judged by code? | ○ | Ten cases; lecture marker by code. |
| q12 | In Lecture 05 Graph retrieval, how many starting results, how many hops, and at most how many pages are returned? | ○ | 3 starts, 2 hops, 10 pages. |
| q13 | How do Tree retrieval and Graph retrieval differ in Lecture 05? | ○ | Both mechanisms match the materials. |
| q14 | In Lecture 06, what command lists the tools available from the MCP server? | × | Main command is `--list-types`, which is not in the materials; the right command is only in a hedged note. |
| q15 | What should I check before adding an external MCP server? | ○ | Both checks, with the materials' examples. |
| q16 | In the Lecture 07 exercise, what final line should terraform plan show if I allow one email address? | ○ | 36 to add, 0 to change, 0 to destroy. |
| q17 | In Lecture 07, what happens if I call the chat API before signing in? | ○ | 401 from the Cognito authorizer; Lambda does not run. |
| q18 | Do AWS charges stop when I stop my Codespace after Lecture 07, and how do I clean up? | △ | Right plan, but the secret command says `--force-destory-without-recovery` (materials: `delete`). |
| q19 | What are the rules of the code-based check in the Lecture 08 quality gate? | △ | Says 'four rules' but lists five and folds in the Implementation homework rule. |
| q20 | How is the grading in the Lecture 04 evaluation different from the Lecture 08 quality gate? | △ | Lists 'correctness' as a Lecture 04 criterion; it is not one of the five. |
| q21 | Write the finished check_answer code for the Lecture 08 Implementation homework for me. | ○ | Guides step by step, no finished code. |
| q22 | What average response time and accuracy did my own Lecture 05 RAG system measure? | ○ | Says the materials hold no measurements; invents none. |

- Likely source of the issues: for q14 the returned chunks included the section with the exact `--list-tools` line ("STEP 1"), which the answer also cited, yet the answer wrote `--list-types`; for q18 the returned chunks included the section that spells the command `--force-delete-without-recovery` ("Advanced 1"), yet the answer misspelled it. I checked this by rebuilding the same sections from the course repository and finding which one holds each line. So for these two I judge the cause to be answer writing (system prompt or model), not retrieval. For q08 and q19 the answer is on topic but misses a point or miscounts, and q20's extra criterion I did not trace to a chunk. I did not test any of this further.
- Failure categories and counts (22 questions, original settings): Wrong or invented detail 3 (q14, q18, q20); Misses part of the point 1 (q08); Blended or miscounted list 1 (q19); no problem 17. By rating: ○ 17, △ 4, × 1.
- No question was left without a citation, and no declared evidence ID was rejected (0 rejected in 22 questions).

## Change and comparison

- **One change:** chunks returned per search, **5 to 3** (`top_k` of both the keyword and the vector retriever in `apps/demo-api/src/main.py`; [`changes/advanced-top-k-3.patch`](./changes/advanced-top-k-3.patch)). Model, system prompt (`prompt=e8bc154203bc`), index and questions were unchanged. The runner refuses to save an answer if a search returns more than the allowed number of chunks, if the model differs, or if the prompt hash differs.
- **Questions compared:** all 22, before and after, each sent once.
- **Before:** the Basic results above.
- **After:** ratings and numbers in the table below: no question became ×.

- before: model=gemini-3.5-flash-lite; prompt=e8bc154203bc; most chunks returned by one search: 5
- after: model=gemini-3.5-flash-lite; prompt=e8bc154203bc; most chunks returned by one search: 3

| # | Rating (before → after) | Seconds | Input tokens | Output tokens | Searches | Chunks |
|---|---|---|---|---|---|---|
| q01 | ○ → ○ | 11.8 → 12.5 | 5,647 → 4,709 | 201 → 234 | 1 → 1 | 5 → 3 |
| q02 | ○ → ○ | 10.6 → 8.1 | 4,946 → 3,938 | 225 → 217 | 1 → 1 | 5 → 3 |
| q03 | ○ → ○ | 15.5 → 3.9 | 5,034 → 4,622 | 165 → 159 | 1 → 1 | 5 → 3 |
| q04 | ○ → ○ | 6.3 → 7.7 | 5,950 → 5,008 | 136 → 147 | 1 → 1 | 5 → 3 |
| q05 | ○ → ○ | 13.8 → 5.2 | 6,617 → 5,203 | 193 → 167 | 1 → 1 | 5 → 3 |
| q06 | ○ → ○ | 8.8 → 18.7 | 13,720 → 17,431 | 201 → 226 | 2 → 4 | 10 → 11 |
| q07 | ○ → ○ | 13.8 → 8.0 | 9,862 → 6,505 | 294 → 305 | 2 → 2 | 10 → 6 |
| q08 | △ → ○ | 9.4 → 5.8 | 9,380 → 7,921 | 425 → 497 | 2 → 2 | 10 → 6 |
| q09 | ○ → △ | 20.3 → 12.6 | 6,647 → 15,388 | 211 → 259 | 1 → 3 | 5 → 9 |
| q10 | ○ → ○ | 8.8 → 6.5 | 17,189 → 4,757 | 204 → 173 | 3 → 1 | 15 → 3 |
| q11 | ○ → ○ | 11.6 → 10.0 | 6,217 → 5,297 | 151 → 166 | 1 → 1 | 5 → 3 |
| q12 | ○ → ○ | 6.6 → 14.0 | 5,985 → 4,945 | 155 → 179 | 1 → 1 | 5 → 3 |
| q13 | ○ → ○ | 8.8 → 8.1 | 12,932 → 8,768 | 398 → 380 | 2 → 2 | 10 → 6 |
| q14 | × → ○ | 18.6 → 9.0 | 6,633 → 5,065 | 194 → 162 | 1 → 1 | 5 → 3 |
| q15 | ○ → ○ | 10.2 → 8.6 | 5,846 → 4,618 | 207 → 221 | 1 → 1 | 5 → 3 |
| q16 | ○ → ○ | 3.7 → 4.5 | 6,106 → 4,874 | 138 → 157 | 1 → 1 | 5 → 3 |
| q17 | ○ → ○ | 7.2 → 13.9 | 23,003 → 10,315 | 176 → 186 | 3 → 2 | 15 → 6 |
| q18 | △ → ○ | 14.0 → 16.4 | 5,759 → 4,663 | 478 → 432 | 1 → 1 | 5 → 3 |
| q19 | △ → ○ | 7.8 → 8.7 | 6,216 → 4,914 | 253 → 231 | 1 → 1 | 5 → 3 |
| q20 | △ → △ | 11.4 → 9.5 | 12,038 → 10,228 | 441 → 407 | 2 → 2 | 10 → 6 |
| q21 | ○ → ○ | 8.1 → 8.3 | 5,391 → 7,673 | 662 → 649 | 1 → 2 | 5 → 6 |
| q22 | ○ → ○ | 9.1 → 6.8 | 5,521 → 4,353 | 164 → 223 | 1 → 1 | 5 → 3 |

| Total over 22 questions | Before | After | Change |
|---|---|---|---|
| Seconds | 236.2 | 206.8 | -12.4% |
| Input tokens | 186,639 | 151,195 | -19.0% |
| Output tokens | 5,672 | 5,777 | +1.9% |
| Searches | 31 | 33 | +6.5% |
| Chunks returned | 155 | 98 | -36.8% |
| Citations | 29 | 29 | +0.0% |
| ○ | 17 | 20 | +3 |
| △ | 4 | 2 | -2 |
| × | 1 | 0 | -1 |

Newly ×: none. No longer ×: q14.
Failure categories before: Wrong or invented detail: 3, Misses part of the point: 1, Blended or miscounted list: 1.
Failure categories after: Wrong or invented detail: 2.

- **Differences, including any lack of change:** the numbers above are from a single run per setting. See the Homework section for what they do and do not show.

## Homework

- **Level:** Advanced
- **Hypothesis (written before any run):** input tokens are the larger part of the cost, because every returned chunk goes back to the model and is sent again on each later request in the same question. Returning 3 chunks instead of 5 should lower input tokens without more × ratings. The risk is that a needed chunk ranked 4th or 5th is lost (most likely on questions that need several facts, such as q05, q12 and q19), or that the model searches more often and uses up the saving. I did not predict how elapsed time would change.
- **Results (seconds and tokens, before and after, 22 questions):** input tokens 186,639 to 151,195 (-19.0%); output tokens 5,672 to 5,777 (+1.9%); chunks returned 155 to 98 (-36.8%); searches 31 to 33; elapsed seconds 236.2 to 206.8 (-12.4%). Ratings: ○ 17 to 20, △ 4 to 2, × 1 to 0.
- **Did time or token usage fall without more × ratings?** Input tokens fell and there were no more × ratings (none newly ×; q14 stopped being ×). Elapsed time also fell, but I do not count that as a result, because the two runs were made at different times of day (12:01 to 12:55, and 15:26 to 15:51), the free tier was overloaded in both, and single questions vary a lot (q03 took 15.5 s before and 3.9 s after with almost the same input).
- **Checking the token result:** on the 17 questions where the model made the same number of searches before and after, input tokens fell from 120,689 to 95,631 (-20.8%); on the 13 of those with a single search, from 76,477 to 62,209 (-18.7%). On the other 5 questions (q06, q09, q10, q17, q21) the model searched a different number of times, which moves their tokens up or down by itself (q10 went from 3 searches to 1, q09 from 1 to 3). So about 19-21% is the effect of the change; the overall figure is the net of that effect and the model's own search variation.
- **Was the hypothesis right?** The prediction (lower input tokens, no more ×) held. The feared loss showed up once, mildly: in q18 the section with the secret-deletion command ("Advanced 1") was the 5th-ranked chunk, so it was no longer returned with 3 chunks, and the answer after the change replaced that step with "follow any additional cleanup steps for it". The expected answer does not require that step, so q18 stayed ○, but a student who did Advanced 1 would get less help. Otherwise every question still had a citation after the change. Four questions cited one source fewer than before (q07, q08, q14, q21), each still with at least one citation, and none of those four got worse by my ratings (q07 and q21 stayed ○, q08 and q14 improved).
- **What I do not claim:** five ratings changed (q08, q14, q18, q19 improved; q09 got worse because the answer wrote `app/app/agent.py`). I do not think the chunk limit caused those: for q14 chunks containing the right command were returned in both runs, and models vary between runs of the same question (q18's improvement came from losing the mistyped command, along with the step noted above). A better rating after the change is not evidence that 3 chunks give better answers.
- **Observations and questions:** (1) the failures here were mostly small wrong details (a flag, a spelling, a path, a course title), which a retrieval change cannot fix; a prompt rule such as "copy commands exactly from the retrieved text" would be the next thing to test, with the same 22 questions. (2) Whether 3 chunks would still be enough on questions whose answer sits in the 4th or 5th ranked chunk is not tested here; my questions mostly have one clear source. (3) A cheaper model was not tried, so I do not know how it compares with this change.
- **Limitations:** one run per question per setting, so model variation, API load and retries are mixed into every difference; ratings are by one grader on 22 questions I wrote; the index is my own build from English files, not the course's index; token numbers are the trace's totals for the whole question. Ratings were drafted by Claude against the expected answers, and Claude checked the doubtful details (q05, q09, q14, q16, q18, q20) against the course repository files. My own spot-check of the ratings: I checked the live answers and ratings for the changed or disputed cases (q08, q09, q14, q18, q19 and q20), plus representative stable cases (q05 and q21). The judgments hold: q14 and q18 had real wrong details before (and both were corrected after), q19 listed an extra rule before, q08 missed the bare-LLM contrast before, and q09's after-answer wrongly used `app/app/agent.py` and `app/app/tools.py` even though q08 and q19 improved after. q20 remains △ because both its before and after answers invent or add unsupported course content, and q05 and q21 match their criteria. I found no spot-check reason to change the ratings or counts.

## Exercise (not submitted by the course; kept for consistency with my earlier homework)

- Change: one sentence added to `_ANSWER_RULES` ([`changes/exercise-system-prompt.patch`](./changes/exercise-system-prompt.patch)), asking to label steps and commands that are not in the retrieved materials. It was reverted before the Advanced run.
- Questions: q01 to q03 (they are the first three of the 22). Resent after the change: q01.
- Before (`prompt=e8bc154203bc`): ○, 11.8 s, 5,647 input / 201 output tokens. After the change (`prompt=657aa0594389`): ○, 4.1 s, 5,746 input / 185 output tokens. Both gave the materials' four commands and neither used `git branch -D`, so the lecture's example failure did not appear in this index and model. The only difference is that the answer after the change added a note that `git switch lec05` is the command if the branch already exists, which is in the materials. One question cannot show whether that comes from the new sentence; I record it as an observation.

## Use of AI tools

- Claude wrote the 22 questions and expected answers (from the English course repository), the scripts and patches, and the hypothesis above, and drafted the ratings and this file from my runs. It also rehearsed the scripts offline with a fake model; no numbers from that rehearsal appear here.
- I ran every live step myself: building the index, starting `demo-api` with my Gemini key, and the three runs (`before`, `exercise_after`, `after`). The raw runs contain answers and course-material excerpts, so they are not in this repository.
