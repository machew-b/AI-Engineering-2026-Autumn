#!/usr/bin/env python3
"""Monthly cost estimate for the simplechat app (Homework 7, Basic).

monthly cost = calls x (input tokens x input rate + output tokens x output rate)   [model]
             + Lambda requests + Lambda duration + API Gateway calls + CloudWatch Logs   [app]

All numbers are BEFORE any free-tier discount. Rates are USD and are inputs, not facts
about the future: check the pricing pages before relying on them.

Rates and where they came from (checked December 6, 2026):
  Nova Lite   $0.06 in / $0.24 out per 1M tokens: Lecture 7 slide 95 (US, Standard on-demand).
              The official page (aws.amazon.com/bedrock/pricing) lists them per model.
  Nova Micro  $0.035 in / $0.14 out per 1M tokens: AWS Bedrock pricing as quoted by secondary
              sources (AWS re:Invent 2024 launch coverage). Verify on the official page.
  Lambda      $0.20 per 1M requests, $0.0000166667 per GB-second (x86): aws.amazon.com/lambda/pricing
  API Gateway REST API: $3.50 per 1M calls for the first 333M: aws.amazon.com/api-gateway/pricing
  CloudWatch Logs ingestion $0.50 per GB: recalled, NOT re-checked on December 6, 2026.
              At this app's volume it is a few cents, so an error of 2x does not change the total.
Not priced here: CloudFront, S3 and Cognito (very small for one listed user and a small UI;
check each pricing page for a larger user count), and data transfer.
"""
import argparse

MODEL_RATES = {  # USD per 1M tokens: (input, output)
    "nova-lite": (0.06, 0.24),
    "nova-micro": (0.035, 0.14),
}
LAMBDA_PER_MILLION_REQUESTS = 0.20
LAMBDA_PER_GB_SECOND = 0.0000166667
APIGW_PER_MILLION_CALLS = 3.50
LOGS_PER_GB = 0.50


def estimate(calls, in_tokens, out_tokens, model="nova-lite", lambda_ms=3000, memory_mb=128, log_kb_per_call=4.0):
    in_rate, out_rate = MODEL_RATES[model]
    model_in = calls * in_tokens / 1e6 * in_rate
    model_out = calls * out_tokens / 1e6 * out_rate
    lam_req = calls / 1e6 * LAMBDA_PER_MILLION_REQUESTS
    lam_dur = calls * (lambda_ms / 1000) * (memory_mb / 1024) * LAMBDA_PER_GB_SECOND
    apigw = calls / 1e6 * APIGW_PER_MILLION_CALLS
    logs = calls * log_kb_per_call / 1024 / 1024 * LOGS_PER_GB
    parts = {
        "model input": model_in, "model output": model_out,
        "Lambda requests": lam_req, "Lambda duration": lam_dur,
        "API Gateway calls": apigw, "CloudWatch Logs": logs,
    }
    parts["TOTAL"] = sum(parts.values())
    return parts


def format_table(title, calls, in_tokens, out_tokens, **kwargs):
    parts = estimate(calls, in_tokens, out_tokens, **kwargs)
    model = kwargs.get("model", "nova-lite")
    lines = [f"{title}",
             f"  {calls:,} calls/month, {in_tokens:,} input + {out_tokens:,} output tokens per call, {model}"]
    for name, value in parts.items():
        lines.append(f"  {name:<18} ${value:>10,.4f}")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--users", type=int, default=100)
    parser.add_argument("--questions", type=int, default=10, help="questions per user per day")
    parser.add_argument("--days", type=int, default=20)
    parser.add_argument("--in-tokens", type=float, help="input tokens per call (from the usage field of the logs)")
    parser.add_argument("--out-tokens", type=float, help="output tokens per call (from the usage field of the logs)")
    parser.add_argument("--model", choices=sorted(MODEL_RATES), default="nova-lite")
    parser.add_argument("--lambda-ms", type=float, default=3000, help="billed duration per call (REPORT line)")
    parser.add_argument("--memory-mb", type=int, default=128)
    parser.add_argument("--scenarios", action="store_true", help="print the fixed assumption scenarios used in answer.md")
    args = parser.parse_args(argv)

    calls = args.users * args.questions * args.days
    if args.scenarios:
        print(f"Assumed usage: {args.users} users x {args.questions} questions x {args.days} days = {calls:,} calls/month")
        print("Token counts below are ASSUMPTIONS, not measurements.\n")
        print(format_table("A. Short chat, history grows slowly (assumed)", calls, 150, 200))
        print()
        print(format_table("B. Lecture 7 slide 95 example (2,000 in / 500 out)", calls, 2000, 500))
        print()
        print(format_table("C. Scenario B at 10x usage", calls * 10, 2000, 500))
        print()
        print(format_table("D. Scenario B with Nova Micro", calls, 2000, 500, model="nova-micro"))
        return
    if args.in_tokens is None or args.out_tokens is None:
        parser.error("give --in-tokens and --out-tokens (or use --scenarios)")
    print(format_table("Estimate from measured tokens", calls, args.in_tokens, args.out_tokens,
                       model=args.model, lambda_ms=args.lambda_ms, memory_mb=args.memory_mb))


if __name__ == "__main__":
    main()
