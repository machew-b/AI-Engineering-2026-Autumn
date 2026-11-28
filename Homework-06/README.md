# Homework 06: External System Integration: Tools, MCP, and A2A

Level chosen: **Advanced** (choose software I use, read its official documentation on how MCP servers are configured, and compare it with
the exercise's `app/mcp_servers.json`; no code is written for the level). The software is **VS Code**, and the documentation was checked on **November 27, 2026**.
The in-class exercise (list the tools of the glossary MCP server, ask the agent a question, add the `fetch` server by command, connect to the AWS server by URL) is recorded in the Exercise section.

The write-up is in [`answer.md`](./answer.md): the `Exercise` section and the `Homework` section.

## Status

| Part | State |
|---|---|
| Advanced homework (VS Code vs `app/mcp_servers.json`) | Done: research, two translated config files, offline check of the course's reader |
| Exercise STEP 1 | Done and recorded (offline, no key) |
| Exercise STEP 2, STEP 3, STEP 4 | Done and recorded (run on my machine on November 27, 2026, one run each, model `gemini-3.1-flash-lite`) |
| My own re-check of the VS Code pages | **Waiting**: the one `TODO(live)` left in `answer.md`, see "To finish" below |

The row for this homework in the top-level README stays `In Progress` until the last row is done.

## What is in this folder

| Path | What it is |
|------|------------|
| `answer.md` | The submission write-up (course template order: Exercise, then Homework) |
| `results/step1_agent_list_tools.txt` | STEP 1, `app.agent --list-tools` (the Lecture 5 agent: one tool) |
| `results/step1_mcp_agent_list_tools.txt` | STEP 1, `app.mcp_agent --list-tools` (the glossary server: `glossary_search_glossary`) |
| `results/pytest_course_tests.txt` | The course's 21 offline tests, all passed, in an unchanged clone |
| `results/live_runs.txt` | STEP 2 to STEP 4 live output (trimmed: banner and full tool descriptions left out) |
| `results/mcp_servers_final.json` | The `app/mcp_servers.json` used for STEP 4 (copied into the course clone, so it is the file that ran) |
| `results/vscode_portable_mcp.json` | The same three servers as a VS Code portable `.mcp.json` (top-level `mcpServers`) |
| `results/vscode_editor_mcp.json` | The same three servers in VS Code's older editor-managed `.vscode/mcp.json` (top-level `servers`) |
| `results/config_compat_check.py` | Offline check: which of the three files the course's own reader accepts |
| `results/config_compat_check.txt` | Output of that check |
| `.gitignore` | Keeps keys and virtual environments out of git |

The course repo is `matsuolab/lecture-ai-engineering-2026-en`. This repo is a standalone repo, not a fork, so there is no Sync fork, no `lec06`
branch and no pull request: everything is on `main`, as in Homeworks 1 to 5. The Advanced level needs no code, so this folder has no `app/`, `tests/`,
`pyproject.toml` or `uv.lock`, the same structure as Homework 04. The exercise code (`app/mcp_agent.py`, `app/mcp_server.py`, `app/mcp_servers.json`) stays in the course repo.
I did not do the Basic level (`get_lecture_summary` on the server) or the Implementation level (a tool of my own); the slides ask for at least one level.

## How the results were produced

In a clone of the course repo, with `uv sync --frozen`. STEP 1, the tests and the config check need no API key and no network:

```bash
uv run python -m app.agent --list-tools
uv run python -m app.mcp_agent --list-tools
uv run pytest -q                                                   # 21 passed
uv run python <path to Homework-06>/results/config_compat_check.py # run from the root of the course clone
```

## To finish

Only my own check of the documentation is left.

1. Re-open the three VS Code pages listed in `answer.md` and check the file names, the `mcpServers` and `servers` keys, the `type` values and the trust rule against the tables. Write what you checked, and the date, in "Use of AI tools", replacing the `TODO(live)` line. If a page has changed, change the table and the date.
2. Check that no placeholder is left: `Select-String "TODO\(live\)" answer.md` (bash: `grep -n "TODO(live)" answer.md`) must print nothing.
3. Change Homework 06 in the top-level README from `In Progress` to `Finished`, and commit to `main`.

## Research for the Advanced level

Three official VS Code pages (MCP configuration reference, Add and use MCP servers, Manage and troubleshoot MCP servers) read on November 27, 2026, and the course's
reader of the configuration file (`app/mcp_agent.py`). The URLs are in `answer.md`. The main finding: the course file already has VS Code's portable `.mcp.json` shape
(top-level `mcpServers`, `command`, `args`, `env`, `url`) and lacks only `type` and the optional `tools`; VS Code's own `servers` format is now documented as deprecated.
Not done: running the translated files in VS Code. The live exercise runs went through the course agent only.
