#!/usr/bin/env bash
# Homework 7, Advanced 2: call the Lambda alias "live" N times and count ExecutedVersion.
# Run from simplechat/terraform (it needs `terraform output`). The answers are saved so that you
# can read the real text, not only the counts (a truncated or off-topic answer still counts as OK).
#
#   ../../Homework-07/tools/canary_run.sh [N] [QUESTION] [OUTDIR]
#   N defaults to 30, QUESTION to "Hello", OUTDIR to ./canary_out (do not commit it)
set -euo pipefail
N="${1:-30}"
QUESTION="${2:-Hello}"
OUT="${3:-canary_out}"
FN="$(terraform output -raw chat_lambda_function_name)"
mkdir -p "$OUT"
rm -f "$OUT"/resp_*.json "$OUT"/ver_*.txt

# build the payload with python so quotes in QUESTION are escaped correctly
PAYLOAD="$(python3 - "$QUESTION" <<'PY'
import json, sys
inner = json.dumps({"message": sys.argv[1], "conversationHistory": []})
print(json.dumps({"body": inner}))
PY
)"

for i in $(seq 1 "$N"); do
  aws lambda invoke --function-name "${FN}:live" \
    --cli-binary-format raw-in-base64-out \
    --payload "$PAYLOAD" \
    --query ExecutedVersion --output text "$OUT/resp_$i.json" > "$OUT/ver_$i.txt"
done

echo "calls per ExecutedVersion:"
cat "$OUT"/ver_*.txt | sort | uniq -c
