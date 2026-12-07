#!/usr/bin/env bash
# Redact what the slides say not to submit, from text on stdin to text on stdout.
#   terraform output | ./redact.sh
# It covers account IDs, emails, CloudFront and API Gateway hosts, Cognito IDs, the web bucket
# name and tokens. It is a safety net, not a guarantee: read the result, then run
# tools/check_submission.py before you push.
sed -E \
  -e 's/[0-9]{12}/<ACCOUNT_ID>/g' \
  -e 's/[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+/<EMAIL>/g' \
  -e 's/[a-z0-9]{10,16}\.cloudfront\.net/<CLOUDFRONT_DOMAIN>/g' \
  -e 's/[a-z0-9]{10}\.execute-api\.[a-z0-9-]+\.amazonaws\.com/<API_ID>.execute-api.<REGION>.amazonaws.com/g' \
  -e 's/[a-z]{2}-[a-z]+-[0-9]_[A-Za-z0-9]{9}/<USER_POOL_ID>/g' \
  -e 's/(user_pool_client_id[[:space:]]*=[[:space:]]*")[^"]+"/\1<CLIENT_ID>"/g' \
  -e 's/simplechat-web-[a-z0-9]+/simplechat-web-<SUFFIX>/g' \
  -e 's/eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]*/<TOKEN>/g'
