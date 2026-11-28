# Lecture 6 Answer

Course: AI Engineering Practice Course 2026 (Matsuo-Iwasawa Lab, UTokyo)
Submission: this repository (`machew-b/AI-Engineering-2026-Autumn`), folder `Homework-06`
Level attempted: **Advanced**

## Status of this submission

The work is split like this, so that nothing is claimed that was not run:

- **Run by Claude (an AI assistant) in a sandbox with no Gemini key and a restricted network:** STEP 1 (both `--list-tools` commands), the course's
  21 offline tests, and the config check in the Homework section (`results/config_compat_check.py`). It also read the three official VS Code pages
  for the Advanced level and wrote the comparison below.
- **Run by me on my own machine (Windows, PowerShell, my Gemini key) on November 27, 2026:** STEP 2, STEP 3 and STEP 4. I pasted the terminal output into the chat and Claude copied
  the lines below and into `results/live_runs.txt` and drafted the observations. Each step was run once.
- **Done by me on November 28, 2026:** re-opening the three VS Code pages in my browser and copying their full text. Claude compared that text with the tables below and the corrections are listed in "What I did", step 5. No placeholder is left in this file.

## Exercise

The exercise: list the tools of my own glossary MCP server (STEP 1), ask the agent a question and read its tool call (STEP 2), add a published server by
command (`fetch`, STEP 3), and connect to a remote server by URL (AWS Knowledge, STEP 4). The Preparation and STEP 5 of the slides (Sync fork, the `lec06`
branch, the pull request, stopping Codespaces) do not apply here: this repository is a standalone repo and the work is submitted from `main`, as in
Homeworks 1 to 5. I ran the exercise in a separate clone of the course repo (`matsuolab/lecture-ai-engineering-2026-en`) and copied the output files into [`results/`](./results).
STEP 1 was run in the sandbox at commit `d2253a3` ("Translate updated Lecture 06 MCP exercises"); I did not record which commit my own clone was on, but the agent banner shows
pydantic-ai v2.57.0, the version that `uv sync --frozen` installed from the course's lock file. The materials in the course repo are in English.
**Model:** the first STEP 2 attempt used the default `gemini-3.5-flash-lite` and stopped with "The model is busy (503)" before any tool call, so I set `AIE_MODEL=gemini-3.1-flash-lite`
(the course's fallback) and all three runs below used it. The trimmed live output is in [`results/live_runs.txt`](./results/live_runs.txt).

- **Tool name in STEP 1:** `glossary_search_glossary`. `app.agent --list-tools` (the agent of Lecture 5) shows one tool, `search_materials`; `app.mcp_agent --list-tools`
  shows one tool from one server. Both ran without an API key (`results/step1_agent_list_tools.txt`, `results/step1_mcp_agent_list_tools.txt`).
  The first line of the second command was `[server] glossary: starting with command (uv run python -m app.mcp_server)`. The name is the config key
  `glossary`, an underscore, and the function name `search_glossary` from `app/tools.py`. The description and the argument schema
  (`{"query": {"title": "Query", "type": "string"}}`) are the function's docstring and type hint, unchanged.
- **STEP 2 [tool call]:** `glossary_search_glossary({'query': 'homework levels'})`
  for the question "What are the three homework levels in the AIE2026 course?". `[tool return]`: `glossary_search_glossary -> [{"term": "3 homework levels", "lecture": 1, "definition": "The structure of AIE2026 homework. There are three levels: \...`
  (the trace cuts the line at 120 characters). `[usage]`: input 615 tokens / output 122 tokens / model responses 2, so the model called the tool in the first response and answered in the second. The answer ended with "Lecture 1".
  I did not compare the answer's wording of the three levels with the glossary entry.
- **STEP 3 [tool call]:** `fetch_fetch({'url': 'https://modelcontextprotocol.io/'})` for "Summarize the opening of https://modelcontextprotocol.io/ in three lines of English."
  `--list-tools` showed `[server] fetch: starting with command (uvx mcp-server-fetch==2026.11.11 --no-readability-js)` and 2 tools (`glossary_search_glossary`, `fetch_fetch`).
  `[usage]`: input 2,136 tokens / output 100 tokens / model responses 2. The answer was a three-sentence summary of MCP ending with "Lecture 1"; the model made no second fetch.
- **STEP 4 [tool call]:** `aws_aws___search_documentation({'search_phrase': 'what is Amazon S3 versioning', 'topics': ['general']})`
  for "Search the AWS documentation and explain Amazon S3 versioning in two lines." `--list-tools` began with the three `[server]` lines, including `[server] aws: connecting to URL (https://knowledge-mcp.global.api.aws)`,
  and listed 7 tools: `glossary_search_glossary`, `fetch_fetch` and five AWS tools (`aws_aws___read_documentation`, `aws_aws___search_documentation`, `aws_aws___list_regions`, `aws_aws___get_regional_availability`, `aws_aws___retrieve_skill`).
  `[usage]`: input 6,290 tokens / output 92 tokens / model responses 2. The answer was two sentences from the search result and ended with "(Lecture 5)".
- **Observations and questions:**
  - Offline (done): the prefix `glossary_` in the tool name is added by the agent, not by the server. In `app/mcp_agent.py` each server is wrapped with
    `.prefixed(name)` using the key from the config file. So the same tool on two servers would stay distinguishable, and renaming the key renames the tool the model sees.
    The live AWS names show it: `aws_aws___search_documentation` is my key `aws_`, plus the AWS server's own name `aws___search_documentation`.
  - Offline (done): `app/mcp_servers.json` is read only by `app/mcp_agent.py`, which starts a `command` entry as a subprocess over stdio and connects to a `url` entry over the network
    (`describe_servers` prints which one it is). Nothing asks me before a command starts. That makes the slides' "what to check before adding external tools" the only guard: a line added to the file is code that runs.
  - Live: in all three runs the model chose the right server's tool and called it once, then answered (2 model responses each). It did not need the extra instruction line that the troubleshooting table
    mentions for `fetch`. With one run each, and the busy default model replaced, this says the setup works, not how reliable the model is.
  - Live: the tool descriptions come from the provider and reach the model unchanged. The `fetch_fetch` description tells the model that it now has internet access. The AWS descriptions tell the model how to use the results
    (answer from the search chunks, read a full page only if the chunks lack the content). The model made one search call and never called `aws_aws___read_documentation`, which is consistent with that text, though one run cannot show it was the cause.
    A description is therefore text written by someone else that steers my agent, the same reason the slides ask me to check the provider first.
  - Live: the page that `fetch_fetch` returned starts with a line about fetching a documentation index (the trace shows its beginning). That is also third-party text entering the model's context. The model made no second call, so it did not act on it here.
  - Live: the course `INSTRUCTIONS` tell the agent to end every answer with a lecture number, so the answers about the MCP website and about S3 versioning still end with "Lecture 1" and "(Lecture 5)", though their content did not come from a lecture.
    I did not check why it chose those numbers; I treat them as an effect of the instruction, not as information.
  - Live: input tokens were 615, then 2,136, then 6,290 as servers were added. These numbers mix the tool definitions that are sent with every request (7 tools in STEP 4, 1 in STEP 2) with the results (the fetched page, the AWS chunks), so I cannot say
    how much of the increase is definitions. I could not trim the 4 AWS tools I did not use, because the course file has no `tools` allowlist (see the Homework section).
  - Provider check (from the course text, not independently verified by me): the slides give the MCP repository as the provider of `fetch` and AWS as the provider of AWS Knowledge, and say the `fetch`
    README documents the risk of reaching internal addresses (the defaults skip private addresses and respect `robots.txt`). A remote server such as AWS receives the tool inputs. I did not read either README myself.

## Homework

- **Level attempted:** Advanced (choose software I use, read its official documentation on how MCP servers are configured, and compare it with `app/mcp_servers.json`).
  The Homework 1 to 5 rule applies: Advanced is the level for every homework. Basic (publish `get_lecture_summary`) and Implementation (add a tool of my own) were not done; the slides ask for at least one level.
- **Software chosen:** **VS Code** (with its Copilot agent), the editor I use for this course. The slides name it as the fallback if no other tool is used.
- **Date checked:** **November 28, 2026.** I first read the pages on November 27, 2026 (through Claude's tools); on November 28, 2026 I opened them in my browser, copied the full text of all three, and the tables below were checked against that text.
- **Official documentation read** (the Markdown versions of the pages; the same paths without `.md` are the HTML pages):
  1. https://code.visualstudio.com/docs/agents/reference/mcp-configuration.md (MCP configuration reference: files, fields, formats)
  2. https://code.visualstudio.com/docs/agent-customization/mcp-servers.md (Add and use MCP servers in VS Code)
  3. https://code.visualstudio.com/docs/agents/run/manage-mcp-servers.md (Manage and troubleshoot MCP servers: scope, remote, trust)

### What I did

1. Read the three pages above in full, and the course side: `app/mcp_servers.json` and the code that reads it (`read_config`, `load_mcp_servers`, `describe_servers` in `app/mcp_agent.py`), because the
   comparison depends on which fields the course agent actually uses, not only on which fields appear in the file.
2. Answered the four research questions of the slides (where, command, URL, scope) and wrote down the other differences I found.
3. Wrote the same three servers (`glossary`, `fetch`, `aws`) of the course's STEP 4 file in VS Code's two formats, to check that the mapping is complete:
   [`results/vscode_portable_mcp.json`](./results/vscode_portable_mcp.json) and [`results/vscode_editor_mcp.json`](./results/vscode_editor_mcp.json).
4. Fed those files to the course's own reader to see which shapes it accepts (`results/config_compat_check.py`, output in `results/config_compat_check.txt`).
5. On November 28, 2026 I re-opened the three pages in my browser, copied their full text, and Claude compared every claim in the tables with it. Everything else matched; these points were wrong or too loose and are now corrected:
   (a) legacy SSE: the workspace-root form offers only stdio and HTTP, and SSE appears only in the Copilot user form (the field table itself lists `sse` for portable entries);
   (b) guided setup for the workspace-root `.mcp.json` is behind the experimental setting `chat.mcp.workspaceRootConfig.enabled` (an existing file works regardless);
   (c) `.vscode/mcp.json` and the profile `mcp.json` are the deprecated Local harness's files and are not read by the Copilot harness directly: eligible entries are forwarded, and entries that use `${input:...}` or `${command:...}` are rejected;
   (d) per-server sandboxing (not available on Windows), `dev`, `inputs`, `envFile` and `${env:NAME}` exist only in the editor-managed format, and OAuth is a flat `oauthClientId` in the portable format but a nested `oauth` object in the editor format;
   (e) automatic discovery of other applications' configs is an editor feature of the Local harness, and Copilot sessions read the Copilot CLI config independently of it;
   (f) the Workspace Trust rule is stated directly by the docs; I had written it as my own inference.
   The re-check covered the text of the three pages. It did not cover the pages they link to (for example "Tool Names and Context References" and the Copilot CLI MCP guidance).

### Results

#### The four questions of the slides

| Question | Course `app/mcp_servers.json` | VS Code (docs of November 28, 2026) |
|---|---|---|
| **Where is it written?** | One file in the repo, `app/mcp_servers.json`. The path is fixed in the code (`MCP_CONFIG` in `app/mcp_agent.py`), so only this agent reads it. | Two native files that both use a top-level `mcpServers` object: `.mcp.json` at the workspace root (shared through source control), and `$COPILOT_HOME/mcp-config.json`, or `~/.copilot/mcp-config.json` when that variable is unset (personal). Servers are added in the UI (Chat: Open Customizations, MCP Servers, Add Server, then Global > Copilot Global), with the command **MCP: Add Server**, or by editing the file. Guided setup for the workspace-root file is offered only when the experimental setting `chat.mcp.workspaceRootConfig.enabled` is on; an existing `.mcp.json` works regardless. Older, editor-managed files belong to the deprecated Local harness: `.vscode/mcp.json` and the user-profile `mcp.json` (command **MCP: Open User Configuration**), which use a top-level `servers` object. The Copilot harness does not read them directly. `code --add-mcp '{...}'` writes to the profile file. |
| **Server started by a command?** | `"command": "uv"` with `"args": [...]` and an optional `"env"`. There is no `type` field: the code treats an entry as stdio when it has no `url`. | The same `command`, `args` and `env`, plus `"type": "stdio"` and an optional `cwd` (only the Copilot user form supports it; the portable reference lists `type` as applying to all servers, and every example has it; the editor-managed format lists it as required). |
| **Server connected by a URL?** | `"url": "https://..."` and nothing else. The code passes only the URL on. | `"type": "http"` (Streamable HTTP, preferred) or `"sse"` (legacy), plus `"url"`, optional `headers`, and `oauthClientId` for a pre-registered OAuth client. The workspace-root form offers only stdio and HTTP; legacy SSE appears only in the Copilot user form. |
| **Where does it apply?** | That one checkout of the repo. There is no user-level file and no merging. | Project: workspace-root `.mcp.json`. All my workspaces: the Copilot user `mcp-config.json` ("Copilot Global"), shared with compatible Copilot experiences on the same host, including Copilot CLI; it is not synchronized across machines. The old `.vscode/mcp.json` and profile `mcp.json` are read by the Local harness; eligible entries can be forwarded to Copilot, but entries that use `${input:...}` or `${command:...}` are rejected. For a remote window or Dev Container the Copilot user file is read on the host where the harness runs, and the local one is not forwarded there. |

#### Other differences found

| Topic | Course | VS Code |
|---|---|---|
| Choosing the transport | by which key exists (`url` or `command`) | by `type` (`stdio`, `http`, `sse`) |
| Which tools reach the model | all tools of every listed server | the `tools` list per server (`["*"]` = all; names limit it). This does not bypass approvals. |
| Secrets | whatever is written in `env`, passed on as written (I did not test whether `${NAME}` is expanded) | `${NAME}` and `${NAME:-default}` in the portable format; `${env:NAME}`, `${input:...}` prompts, `envFile` and `inputs` only in the editor-managed format. The docs say not to commit tokens. |
| Working directory | not read (`cwd` is not passed to the subprocess); `uv run python -m app.mcp_server` presumably works because the agent runs from the repo root and the subprocess inherits it | `cwd` field (in the Copilot user configuration form; the workspace-root form does not offer it). In the editor-managed format it defaults to the workspace folder. |
| Request headers for a URL server | not read, so a server that needs a token header cannot be used | `headers` |
| Server name | the key is also the prefix of every tool name (`glossary_search_glossary`) | the key is the server's name; the docs ask for a unique, descriptive name, camelCase if several words. The pages I read do not say how tool names are built from it. |
| Trust | none: every `command` in the file is started when the agent runs | Workspace Trust covers `.mcp.json` and `.vscode/mcp.json`: restricted mode blocks them; in a trusted workspace they start without a separate prompt, also after the file changes. Other sources can prompt. |
| Turning a server off | delete or edit the entry | enable or disable per scope without editing the shared file; stop, restart, show output |
| Extras | none | per-server sandboxing (macOS and Linux only) and development mode, input prompts and `envFile` (all editor-managed format only; the Copilot harness has a separate sandbox setting), OAuth (flat `oauthClientId` in the portable format, nested `oauth` in the editor format), and the Local harness's automatic discovery of Claude Desktop, Cursor, Windsurf and Copilot CLI configs (off by default except Copilot CLI; Copilot sessions read the CLI config independently) |

#### The same servers in VS Code's two formats

Portable format, saved as `.mcp.json` at the workspace root (`results/vscode_portable_mcp.json`). Only `type` and `tools` are new compared with the course file:

```json
{
  "mcpServers": {
    "glossary": { "type": "stdio", "command": "uv", "args": ["run", "python", "-m", "app.mcp_server"], "tools": ["*"] },
    "fetch": { "type": "stdio", "command": "uvx", "args": ["mcp-server-fetch==2026.11.11", "--no-readability-js"], "tools": ["*"] },
    "aws": { "type": "http", "url": "https://knowledge-mcp.global.api.aws", "tools": ["*"] }
  }
}
```

Editor-managed format, `.vscode/mcp.json` (`results/vscode_editor_mcp.json`): the same entries under `"servers"` instead of `"mcpServers"`, with `type` on every entry and no `tools`.
The docs mark this format as the deprecated Local harness's, which new Copilot configurations should not use. I did not open these files in VS Code (see Limitations).

#### What the course's own reader accepts (run in the sandbox, `results/config_compat_check.txt`)

| File given to `app/mcp_agent.py` | Result |
|---|---|
| Course format after STEP 4 | 3 servers described: `glossary` and `fetch` as commands, `aws` as a URL |
| VS Code portable format (with `type` and `tools`) | the same 3 servers described, identical lines; the extra fields are ignored |
| VS Code portable format, glossary entry only, through `--list-tools` logic | the server started and listed `glossary_search_glossary` with the same description and schema as in STEP 1 |
| VS Code editor-managed format (`servers`) | `ConfigError: Missing "mcpServers"` |

The course's 21 offline tests also passed (`results/pytest_course_tests.txt`; the clone was not changed).
On my own machine the same file (`results/mcp_servers_final.json`, copied into `app/mcp_servers.json`) started `glossary` and `fetch` and connected to `aws`, and the agent listed 7 tools (Exercise STEP 4).

### Observations and questions

- **The course file is already almost VS Code's portable format.** The top-level key, `command`, `args`, `env` and `url` are the same, and only `type` (and the optional `tools`) is missing. The file in the course code is described there as the format used by Claude Desktop and Cursor,
  and the VS Code docs list both as applications whose configuration it can discover, so `mcpServers` looks like the shared shape and VS Code's own `servers` format is the outlier (the deprecated Local harness's format). The page also says the Copilot user file is shared with compatible Copilot experiences on the same host, including Copilot CLI, so the same `mcpServers` shape is used by more than one client. The check above agrees: the portable file loads in the course agent and the editor-managed one does not.
- **One server, one config per client.** `uv run python -m app.mcp_server` can be started by the course agent and by VS Code from the same code. Only the small config file differs per client. This is the lecture's point that the tool is written once on the server side and each client decides how to start it.
- **What the course agent leaves out is what makes a config safe to share.** It has no `tools` allowlist, no secret references, no `headers` and no `cwd`, and it asks nothing before starting a command. That is fine for a learning repo and for servers whose origin I verified,
  but it is why the slides' provider-and-risk check matters. The live runs showed the cost: the provider-written descriptions of `fetch` and AWS went to the model unchanged, and there was no `tools` list to drop the 4 AWS tools I did not need. In VS Code the control is Workspace Trust, which covers the whole workspace's MCP config at once. The docs say that servers in `.mcp.json` can start without a separate prompt in a trusted workspace, including after configuration changes, and that stdio servers can run code, so a changed `.mcp.json` deserves the same review as code (that last step is my advice, not the docs').
- **The documentation moved while I was reading it.** The search results for the same topic returned pages under `docs/copilot/...` whose excerpts present `.vscode/mcp.json` with `servers` as the main file, and the current pages under `docs/agents/...` and `docs/agent-customization/...` call it the deprecated Local harness's format
  and recommend `.mcp.json` and `~/.copilot/mcp-config.json`. I opened only the current pages in full; the older text I saw only as search excerpts. If I had compared against the first format I found, my table would have been wrong, which is why the slides ask for the date and the URL.
- **Questions:**
  1. The docs say `.mcp.json` is read by the Copilot harness directly, but I did not find what its default working directory is. Does `uv run python -m app.mcp_server` work from a workspace-root `.mcp.json` without `cwd`? (The re-read pages give a default working directory only for the editor-managed format: the workspace folder.)
  2. How does VS Code name a tool when two servers expose the same tool name? The course solves it with the `glossary_` prefix, and the three pages are silent on it (the sidebar has a page named "Tool Names and Context References" that I did not read).
  3. Would a small extension of the course reader (pass `cwd` and `headers`, honor `tools`) be worth it? It would make the course file as expressive as VS Code's portable format. I did not try it.

### Limitations

- I read the documentation and ran only the course side. I did **not** run the translated files in VS Code, so "the portable file works in VS Code" is what the docs say, not something I observed. The only thing run is the course's reader on those files.
- `tools: ["*"]` and `type` are ignored by the course reader by reading its code (`read_config` and `load_mcp_servers` use only `command`, `args`, `env` and `url`). The offline check has one tool, so it could not show a filter working or not working.
- In the sandbox the `fetch` and `aws` entries were only parsed (described), never started, because it could not download from PyPI or reach AWS. They were started and used on my machine (Exercise STEP 3 and 4), but through the course agent only, not through VS Code.
- I did not check the VS Code docs for a second client (Claude Code, Codex or Gemini CLI). One piece of software was enough for the level.
- The re-check on November 28, 2026 compared the tables with the text of the three pages only, not with the pages they link to, and not with the running editor.
- The docs are for the Copilot harness and the deprecated Local harness of the VS Code version on the date above. Other versions, and the extensions I saw in the search results, may differ.

### Use of AI tools

Claude (an AI assistant) read the three VS Code pages and the course code, wrote the comparison, the two translated config files and the check script, ran STEP 1, the 21 tests and the config check in a sandbox without a Gemini key, and drafted this file.
I ran STEP 2 to STEP 4 myself on my machine and pasted the output into the chat; Claude copied the lines into this file and `results/live_runs.txt` and drafted the observations about them. It did not open anything in VS Code.
What I confirmed myself: on November 28, 2026 I opened the three VS Code pages in my browser and copied their full text (with screenshots of parts of the configuration reference), and I ran STEP 2 to STEP 4 in my own terminal.
Claude compared the copied text with the tables above, and the corrections it led to are listed in "What I did", step 5. I read the corrected tables before submitting. I did not run the translated config files in VS Code.
The pages were summarized in my own words; none of their text is copied here beyond field names and short JSON examples.
