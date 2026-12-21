"""Real open-quri demo-api (engine, sqlite search, trace writer) with a FAKE model and embedder.

Used only to check the scripts. Its numbers say nothing about any real model.
Run from <open-quri>/apps/demo-api:  uv run python <this file> <work dir>
"""
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, ".")
import tiktoken  # noqa: E402
import uvicorn  # noqa: E402
from pydantic_ai.messages import ModelRequest, ToolReturnPart, UserPromptPart  # noqa: E402
from pydantic_ai.models.function import DeltaToolCall, FunctionModel  # noqa: E402


class _CharTokens:
    """Offline stand-in for the tokenizer, used only to chunk the throwaway index."""

    def encode(self, text, **_):
        return [ord(c) for c in text]

    def decode(self, ids):
        return "".join(chr(i) for i in ids)


tiktoken.get_encoding = lambda name: _CharTokens()

from src.config import AgentSettings  # noqa: E402
from src.infrastructure.index_builder import build_index  # noqa: E402
from src.main import create_app  # noqa: E402
from tests.conftest import FakeEmbedder  # noqa: E402


async def stream(messages, info):
    last = messages[-1]
    returned = [p.tool_name for p in last.parts if isinstance(p, ToolReturnPart)] \
        if isinstance(last, ModelRequest) else []
    question = [p.content for m in messages for p in m.parts if isinstance(p, UserPromptPart)][-1]
    if not returned:
        args = json.dumps({"query": "branch lecture homework"})
        yield {0: DeltaToolCall("keyword_search", args, tool_call_id="k"),
               1: DeltaToolCall("vector_search", json.dumps({"query": str(question)}), tool_call_id="v")}
    elif "record_answer_basis" not in returned:
        yield {0: DeltaToolCall("record_answer_basis",
                                json.dumps({"answer_type": "grounded", "used_block_ids": []}),
                                tool_call_id="b")}
    else:
        yield "Fake answer for the rehearsal."


class Provider:
    def create_chat_model(self, name):
        return FunctionModel(stream_function=stream, model_name="fake-rehearsal")

    def create_embedder(self):
        return FakeEmbedder()


async def build(work):
    materials = work / "materials"
    materials.mkdir(parents=True, exist_ok=True)
    items = []
    for n in range(12):
        (materials / f"m{n}.txt").write_text(f"Lecture {n} homework: create the lec{n:02d} branch. " * 5)
        items.append({"title": f"material {n}", "file": f"m{n}.txt"})
    (materials / "manifest.json").write_text(json.dumps({"courses": [{
        "slug": "c", "title": "c",
        "lectures": [{"slug": "l", "title": "l", "materials": items}]}]}))
    await build_index(materials, work / "index.sqlite", FakeEmbedder())


if __name__ == "__main__":
    work = Path(sys.argv[1])
    asyncio.run(build(work))
    settings = AgentSettings(
        openai_api_key="not-a-real-key", answer_agent_model_name="fake-rehearsal", index_db_path=str(work / "index.sqlite"),
        chat_db_path=str(work / "chat.sqlite"), materials_dir=str(work / "materials"),
        quri_trace=True, quri_trace_file="data/traces.jsonl")

    async def serve():
        app = create_app(settings, llm_provider=Provider())
        await uvicorn.Server(uvicorn.Config(app, port=8001, log_level="warning")).serve()

    asyncio.run(serve())
