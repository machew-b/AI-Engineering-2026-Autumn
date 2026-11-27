"""Offline check: which MCP config shapes does the course's own reader (app/mcp_agent.py) accept?

Run it from the root of a clone of matsuolab/lecture-ai-engineering-2026-en (no API key, no network):

    uv run python <path to this file>

It reads the three JSON files next to this script:
  mcp_servers_final.json    the course format after STEP 4
  vscode_portable_mcp.json  the same servers in VS Code's portable format (.mcp.json)
  vscode_editor_mcp.json    the same servers in VS Code's editor-managed format (.vscode/mcp.json)
"""

import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))  # the course repo root, so that `import app` works

from app import mcp_agent  # noqa: E402

HERE = Path(__file__).resolve().parent


def show(label: str, path: Path) -> None:
    print(f"\n== {label}: {path.name}")
    try:
        print("\n".join(mcp_agent.describe_servers(path)))
    except mcp_agent.ConfigError as e:
        print("ConfigError:", e)


show("course format after STEP 4", HERE / "mcp_servers_final.json")
show("VS Code portable format (.mcp.json)", HERE / "vscode_portable_mcp.json")
show("VS Code editor-managed format (.vscode/mcp.json)", HERE / "vscode_editor_mcp.json")

# Run the portable shape end to end with the glossary server only (fetch and aws need the network).
portable = json.loads((HERE / "vscode_portable_mcp.json").read_text(encoding="utf-8"))
only_glossary = {"mcpServers": {"glossary": portable["mcpServers"]["glossary"]}}
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "mcp.json"
    path.write_text(json.dumps(only_glossary), encoding="utf-8")
    print("\n== list-tools through the portable shape (glossary only; the entry has type and tools fields)")
    mcp_agent.print_tools(mcp_agent.build_mcp_agent(path))
