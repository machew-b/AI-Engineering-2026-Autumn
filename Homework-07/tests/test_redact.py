import subprocess
from pathlib import Path

import check_submission as cs

TOOLS = Path(__file__).resolve().parent.parent / "tools"
SAMPLE = """aws_account_id = "123456789012"
api_gateway_url = "https://abcde12345.execute-api.us-east-1.amazonaws.com/prod/"
cloudfront_url = "https://d1abcdefghij12.cloudfront.net"
user_pool_id = "us-east-1_AbCdEfGhI"
user_pool_client_id = "abcdefghijklmnopqrstuvwxyz"
website_bucket_name = "simplechat-web-20261207abcdef"
mail me@u-tokyo.ac.jp token eyJhbGciOiJSUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.abc
"""


def test_redacted_text_passes_the_checker(tmp_path):
    out = subprocess.run(["bash", str(TOOLS / "redact.sh")], input=SAMPLE, text=True, capture_output=True, check=True).stdout
    (tmp_path / "x.txt").write_text(out)
    problems, _ = cs.scan(tmp_path)
    assert problems == [], (out, problems)
    for placeholder in ("<ACCOUNT_ID>", "<EMAIL>", "<CLOUDFRONT_DOMAIN>", "<USER_POOL_ID>", "<CLIENT_ID>", "<TOKEN>"):
        assert placeholder in out
    assert "me@u-tokyo" not in out and "123456789012" not in out
