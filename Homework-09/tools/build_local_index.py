"""Build a Gemini index for open-quri from the public English course repository.

Used because the course-provided index could not be downloaded.
Run from <open-quri>/apps/demo-api:  uv run python <this file> <course repo>
"""
import asyncio
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, ".")
from src.config import AgentSettings  # noqa: E402
from src.infrastructure.index_builder import build_index  # noqa: E402
from src.infrastructure.llm_provider import create_llm_provider  # noqa: E402

LIMIT, BATCH = 1800, 40


def pieces(text):
    """(section heading, body) pairs of at most about LIMIT characters."""
    heading, buf, fenced = "Overview", [], False

    def flush():
        part = ""
        for para in "\n".join(buf).split("\n\n"):
            if part and len(part) + len(para) > LIMIT:
                yield heading, part
                part = ""
            part += para + "\n\n"
        if part.strip():
            yield heading, part

    for line in text.splitlines():
        if line.startswith("```"):
            fenced = not fenced
        if not fenced and re.match(r"#{2,3} ", line):
            yield from flush()
            heading, buf = line.lstrip("# "), []
        buf.append(line)
    yield from flush()


def make_materials(course, out):
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    terms = json.loads((course / "data/glossary.json").read_text(encoding="utf-8"))["terms"]
    docs = [("guide", "Course guide", (course / "README.md").read_text(encoding="utf-8"))]
    for n in range(1, 9):
        text = (course / f"lectures/{n:02d}/problem.md").read_text(encoding="utf-8")
        glossary = "".join(
            f"### Glossary: {t['term']}\n\n{t['definition']}\n\n" for t in terms if t.get("lecture") == n)
        docs.append((f"{n:02d}", f"Lecture {n:02d}", text + "\n\n" + glossary))
    lectures = []
    for slug, name, text in docs:
        materials = []
        for i, (heading, body) in enumerate(pieces(text)):
            file = f"{slug}-{i:03d}.md"
            (out / file).write_text(f"{name}: {heading}\n\n{body}", encoding="utf-8")
            materials.append({"title": f"{name}: {heading}", "file": file})
        lectures.append({"slug": slug, "title": name, "materials": materials})
    manifest = {"courses": [{"slug": "aie-2026", "title": "AI Engineering 2026 Autumn",
                             "lectures": lectures}]}
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")


class Paced:
    """Keeps embedding calls under a per-minute budget (free tier) and retries on rate limits."""

    def __init__(self, inner, per_minute=80, window=60.0):
        self.inner, self.model = inner, inner.model
        self.per_minute, self.window = per_minute, window
        self.start, self.used, self.done = None, 0, 0

    async def _wait_for_budget(self, n):
        now = asyncio.get_running_loop().time()
        if self.start is None or now - self.start >= self.window:
            self.start, self.used = now, 0
        elif self.used + n > self.per_minute:
            await asyncio.sleep(self.window - (now - self.start) + 1)
            self.start, self.used = asyncio.get_running_loop().time(), 0
        self.used += n

    async def embed_batch(self, texts):
        vectors = []
        for start in range(0, len(texts), BATCH):
            batch = texts[start:start + BATCH]
            await self._wait_for_budget(len(batch))
            for attempt in range(1, 7):
                try:
                    vectors += await self.inner.embed_batch(batch)
                    break
                except Exception as exc:
                    busy = any(x in str(exc) for x in ("429", "503", "RESOURCE_EXHAUSTED"))
                    if not busy or attempt == 6:
                        raise
                    print(f"rate limited, waiting 65 s (attempt {attempt})", flush=True)
                    await asyncio.sleep(65)
                    self.start, self.used = None, 0
            self.done += len(batch)
            if self.done % 40 < len(batch):
                print(f"embedded {self.done} chunks", flush=True)
        return vectors


if __name__ == "__main__":
    materials = Path("data/materials")
    make_materials(Path(sys.argv[1]), materials)
    embedder = Paced(create_llm_provider(AgentSettings()).create_embedder())
    summary = asyncio.run(build_index(materials, Path("data/index.sqlite"), embedder))
    print("index built:", summary)
