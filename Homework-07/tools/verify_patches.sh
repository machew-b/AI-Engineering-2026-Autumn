#!/usr/bin/env bash
# Offline check of the files in simplechat-changes/: do they apply to the course repo at the
# tag lec07-start, and do the resulting Terraform files parse? Needs git, python3 and
# `pip install python-hcl2`. It does not need AWS. It does NOT run `terraform validate`
# (that needs the AWS provider download); do that yourself in STEP 3 of the exercise.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
git clone -q https://github.com/matsuolab/lecture-ai-engineering-2026-en.git "$WORK/course"
cd "$WORK/course"
git fetch -q --depth 1 origin tag lec07-start
git checkout -q lec07-start
echo "course commit: $(git rev-parse --short HEAD)"

parse_tf() {  # parse every .tf file with python-hcl2
  python3 - <<'PY'
import glob, hcl2
files = sorted(glob.glob("simplechat/terraform/*.tf"))
for f in files:
    with open(f, encoding="utf-8") as fh:
        hcl2.load(fh)
print(f"  {len(files)} .tf files parse")
PY
}

echo "== Implementation (maxTokens 128)"
git apply --check "$HERE/simplechat-changes/implementation/maxtokens-128.patch"
git apply "$HERE/simplechat-changes/implementation/maxtokens-128.patch"
grep -n '"maxTokens"' simplechat/lambda/index.py
git checkout -q -- simplechat

echo "== Advanced 1 (Gemini)"
cp "$HERE/simplechat-changes/advanced1/index.py" simplechat/lambda/index.py
git apply --check "$HERE/simplechat-changes/advanced1/lambda.tf.patch"
git apply "$HERE/simplechat-changes/advanced1/lambda.tf.patch"
python3 -m py_compile simplechat/lambda/index.py && echo "  index.py compiles"
parse_tf
git checkout -q -- simplechat

echo "== Advanced 2 (Blue/Green) on the baseline"
git apply --check "$HERE/simplechat-changes/advanced2/blue-green.patch"
git apply "$HERE/simplechat-changes/advanced2/blue-green.patch"
cp "$HERE/simplechat-changes/advanced2/lambda_alias.tf" simplechat/terraform/lambda_alias.tf
parse_tf
echo "== Advanced 2-2 Green change (system prompt) on top"
git apply --check "$HERE/simplechat-changes/advanced2/green-system-prompt.patch"
git apply "$HERE/simplechat-changes/advanced2/green-system-prompt.patch"
python3 -m py_compile simplechat/lambda/index.py && echo "  index.py compiles"
echo "all patches apply"
