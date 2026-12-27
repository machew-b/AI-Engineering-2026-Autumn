"""Run the live steps of Homework 08 from the root of your fork of the course repo.

    uv run python <path to>/hw08.py exercise   # STEP 1-3 with your Gemini key, saves results
    uv run python <path to>/hw08.py publish    # commit and push the results to lec08
    uv run python <path to>/hw08.py workflow   # Advanced: add the Actions workflow to lec08
    uv run python <path to>/hw08.py trial      # Advanced: push a branch that must fail the gate
    uv run python <path to>/hw08.py restore    # Advanced: revert it and push again
    uv run python <path to>/hw08.py collect    # Advanced: save the Actions results

Works on Windows (Git Bash) and Linux. Results go to lectures/08/results/.
No API key or full answer is written there.
"""

import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path.cwd()
OUT = ROOT / "lectures" / "08" / "results"
AGENT = ROOT / "app" / "agent.py"
TRIAL = "lec08-gate-test"
MLFLOW = ["uv", "run", "--with", "mlflow==3.18.0", "python"]
# Start of the one instruction line that the slides say to delete.
LINE = ("- Cite the `citation` provided with each evidence item when available. "
        "Otherwise, cite the lecture and page. Distinguish")


def sh(*cmd, check=True) -> str:
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, encoding="utf-8", errors="replace")
    if check and p.returncode != 0:
        sys.exit(f"Command failed: {' '.join(cmd)}\n{p.stdout}{p.stderr}")
    return p.stdout.strip()


def log(name: str, *cmd) -> int:
    """Run a command, show its output, save it with the exit code."""
    print(f"\n=== {name}: {' '.join(cmd)}", flush=True)
    p = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       encoding="utf-8", errors="replace")
    print(p.stdout)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.txt").write_text(f"$ {' '.join(cmd)}\n{p.stdout}\nexit code: {p.returncode}\n", encoding="utf-8")
    return p.returncode


def branch() -> str:
    return sh("git", "branch", "--show-current")


def require(expected: str) -> None:
    if not AGENT.exists():
        sys.exit("Run this from the root folder of your course fork.")
    if b"\r\n" in (ROOT / "data" / "eval" / "lec08_regression.jsonl").read_bytes():
        sys.exit("This clone has Windows line endings, which changes the evaluation-set fingerprint.\n"
                 "Clone again with: git clone -c core.autocrlf=false <your fork URL>")
    if branch() != expected:
        sys.exit(f"You are on '{branch()}'. Run: git switch {expected}")
    if sh("git", "status", "--porcelain", "--untracked-files=no", "--", "app", "data", "tests"):
        sys.exit("app/, data/ or tests/ has uncommitted changes. Commit or restore them first.")


def remove_line() -> None:
    # Bytes, so that Windows does not rewrite the line endings of the whole file.
    lines = AGENT.read_bytes().splitlines(keepends=True)
    prefix = LINE.encode("utf-8")
    if sum(x.startswith(prefix) for x in lines) != 1:
        sys.exit("Could not find exactly one citation line in app/agent.py.")
    AGENT.write_bytes(b"".join(x for x in lines if not x.startswith(prefix)))


def exercise() -> None:
    require("lec08")
    if not os.environ.get("GEMINI_API_KEY"):
        sys.exit('GEMINI_API_KEY is not set. In Git Bash run:\n'
                 '  read -rsp "Gemini API key: " GEMINI_API_KEY; echo; export GEMINI_API_KEY')
    sh("uv", "sync", "--frozen")
    gate = MLFLOW + ["-m", "app.gate", "--name"]
    if log("step1", *gate, "step1") != 0:
        sys.exit("STEP 1 did not pass. Read the output above, wait a minute and run 'exercise' again.")
    try:
        remove_line()
        log("step2_diff", "git", "diff", "app/agent.py")
        log("step2_tests", "uv", "run", "pytest", "-q")
        code = log("step2_gate", *gate, "no-citations")
    finally:
        sh("git", "restore", "app/agent.py")
    if code == 2:
        sys.exit("STEP 2 hit an API error, so it measured nothing. Run 'exercise' again later.")
    log("step3", *gate, "restored")
    subprocess.run(MLFLOW + [str(Path(__file__).resolve()), "export"], cwd=ROOT, check=True)
    print(f"\nDone. Results are in {OUT.relative_to(ROOT)}/")


def export() -> None:
    """Save parameters, metrics and searched page numbers from MLflow (no page text)."""
    import mlflow

    mlflow.set_tracking_uri(f"sqlite:///{ROOT / '.cache' / 'mlflow' / 'mlflow.db'}")
    client = mlflow.MlflowClient()
    exp = client.get_experiment_by_name("lec08-gate")
    latest = {}
    for run in client.search_runs([exp.experiment_id], order_by=["attributes.start_time ASC"]):
        latest[run.info.run_name] = run
    runs = []
    for name in ("step1", "no-citations", "restored"):
        run = latest.get(name)
        if run is None:
            continue
        searches = []
        for trace in mlflow.search_traces(locations=[exp.experiment_id], run_id=run.info.run_id,
                                          return_type="list"):
            for span in trace.data.spans:
                if span.name != "search_materials":
                    continue
                out = span.outputs
                if isinstance(out, str):
                    try:
                        out = json.loads(out)
                    except ValueError:
                        out = {}
                out = out or {}
                searches.append({"error": out.get("error"),
                                 "pages": [[h.get("lecture"), h.get("page")] for h in out.get("results", [])]})
        runs.append({"name": name, "gate": run.data.tags.get("gate"), "params": run.data.params,
                     "metrics": run.data.metrics, "searches": searches})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "runs_summary.json").write_text(json.dumps(runs, indent=2) + "\n", encoding="utf-8")
    for r in runs:
        m = r["metrics"]
        print(f"{r['name']:<13} gate={r['gate']} instructions_sha={r['params'].get('instructions_sha')} "
              f"pass_rate={m.get('pass_rate')} citation_rate={m.get('citation_rate')} "
              f"searches_in_traces={len(r['searches'])}")


def repo_slug() -> str:
    url = sh("git", "remote", "get-url", "origin")
    slug = re.sub(r"\.git$", "", url).split("github.com")[-1].lstrip(":/")
    if slug.startswith("matsuolab/"):
        sys.exit("origin is the course repository. Run this in your own fork.")
    return slug


def workflow() -> None:
    require("lec08")
    repo_slug()  # refuses to push to the course repository
    target = ROOT / ".github" / "workflows" / "gate.yml"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes((ROOT / "lectures" / "08" / "gate.yml").read_bytes())
    sh("git", "add", ".github/workflows/gate.yml")
    if sh("git", "status", "--porcelain", "--", ".github"):
        sh("git", "commit", "-m", "Lecture 8: run the quality gate in GitHub Actions")
    sh("git", "push", "-u", "origin", "lec08")
    print("The workflow is on lec08.")


def trial() -> None:
    require("lec08")
    slug = repo_slug()
    sh("git", "pull", "--no-rebase")
    if not (ROOT / ".github" / "workflows" / "gate.yml").exists():
        sys.exit("lec08 has no .github/workflows/gate.yml yet. Run the workflow command first.")
    sh("git", "switch", "-c", TRIAL)
    remove_line()
    sh("git", "add", "app/agent.py")
    sh("git", "commit", "-m", "Remove citation instruction to test the gate")
    sh("git", "push", "-u", "origin", TRIAL)
    print(f"Pushed. Now open the pull request (base must be lec08 in your fork):\n"
          f"https://github.com/{slug}/compare/lec08...{TRIAL}?expand=1")


def restore() -> None:
    require(TRIAL)
    if sh("git", "log", "-1", "--format=%s") != "Remove citation instruction to test the gate":
        sys.exit("The last commit is not the trial commit, so nothing was reverted.")
    sh("git", "revert", "--no-edit", "HEAD")
    sh("git", "push")
    print("Reverted and pushed. Wait for the check on the pull request to run again.")


def api(path: str, raw: bool = False):
    """GitHub REST API with the Codespaces token. The token is not sent to the log download host."""
    req = urllib.request.Request("https://api.github.com" + path)
    if os.environ.get("GITHUB_TOKEN"):
        req.add_unredirected_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=60) as res:
        body = res.read().decode("utf-8", "replace")
    return body if raw else json.loads(body)


def collect() -> None:
    slug = repo_slug()
    runs = api(f"/repos/{slug}/actions/runs?branch={TRIAL}")["workflow_runs"]
    if not runs:
        sys.exit("No Actions runs found for the trial branch yet.")
    OUT.mkdir(parents=True, exist_ok=True)
    keep = re.compile(r"\[config\]|\[stage|passed|failed|Changed since|lec0\d-|citation_rate|"
                      r"pass_rate|\[decision\]|Stage 1 skipped|exit code")
    for r in sorted(runs, key=lambda x: x["created_at"]):
        lines = [r["html_url"], f"conclusion: {r['conclusion']}", f"commit: {r['head_sha']}", ""]
        for job in api(f"/repos/{slug}/actions/runs/{r['id']}/jobs")["jobs"]:
            lines += [f"step: {s['name']} -> {s['conclusion']}" for s in job["steps"]]
            try:
                text = api(f"/repos/{slug}/actions/jobs/{job['id']}/logs", raw=True)
                lines += [""] + [x.split(" ", 1)[-1] for x in text.splitlines() if keep.search(x)]
            except urllib.error.URLError as e:
                lines += [f"(log not downloaded: {e}; copy it from the Details page)"]
        (OUT / f"actions_{r['id']}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"{r['created_at']}  {r['conclusion'] or r['status']}  {r['html_url']}")


def publish() -> None:
    if branch() != "lec08":
        sh("git", "switch", "lec08")
    sh("git", "add", "lectures/08")
    if sh("git", "status", "--porcelain", "--", "lectures/08"):
        sh("git", "commit", "-m", "Lecture 8: exercise and homework results")
    sh("git", "push", "-u", "origin", "lec08")
    print("Pushed lectures/08 to lec08.")


if __name__ == "__main__":
    commands = {f.__name__: f for f in (exercise, export, workflow, trial, restore, collect, publish)}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        sys.exit(__doc__)
    os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")
    # The gate prints check marks, which the default Windows code page cannot encode.
    os.environ["PYTHONUTF8"] = "1"
    os.environ["PYTHONIOENCODING"] = "utf-8"
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    commands[sys.argv[1]]()
