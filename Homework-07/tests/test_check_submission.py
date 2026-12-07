import check_submission as cs


def make(tmp_path, name, text):
    path = tmp_path / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def run(tmp_path, *forbid):
    return cs.scan(tmp_path, forbid)


def test_clean_folder(tmp_path):
    make(tmp_path, "a.md", "Plan: 36 to add, 0 to change, 0 to destroy. <ACCOUNT_ID> <EMAIL> you@example.com")
    problems, todos = run(tmp_path)
    assert problems == [] and todos == []


def test_detects_account_id_email_urls_keys(tmp_path):
    make(tmp_path, "a.md", "\n".join([
        "account 123456789012",
        "mail someone@u-tokyo.ac.jp",
        "url https://d1abcdefghij12.cloudfront.net",
        "api https://abcde12345.execute-api.us-east-1.amazonaws.com/prod/",
        "pool us-east-1_AbCdEfGhI",
        "key AIza" + "A" * 35,
        "aws AKIA" + "A" * 16,
        "jwt eyJhbGciOiJSUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.abc",
    ]))
    problems, _ = run(tmp_path)
    labels = " | ".join(problems)
    for expected in ("12-digit", "email", "CloudFront", "API Gateway", "Cognito", "Google API key", "AWS access key", "JWT"):
        assert expected in labels, expected


def test_thirteen_digit_numbers_are_not_account_ids(tmp_path):
    make(tmp_path, "a.md", "id 1234567890123 and version 1.2.3.4")
    assert run(tmp_path)[0] == []


def test_forbid_values_are_case_insensitive(tmp_path):
    make(tmp_path, "a.md", "my name is Matthew")
    assert run(tmp_path, "matthew")[0]


def test_todo_markers_are_reported_separately(tmp_path):
    make(tmp_path, "answer.md", "TODO(live): paste the plan")
    make(tmp_path, "GUIDE.md", "the marker TODO(live) is described here")
    problems, todos = run(tmp_path)
    assert problems == [] and len(todos) == 1


def test_forbidden_files(tmp_path):
    make(tmp_path, "day7.tfplan", "x")
    make(tmp_path, "terraform.tfvars", "x")
    make(tmp_path, "deep/backend.hcl", "x")
    problems, _ = run(tmp_path)
    assert len(problems) == 3


def test_exit_codes(tmp_path):
    make(tmp_path, "answer.md", "TODO(live): x")
    assert cs.main(["--root", str(tmp_path)]) == 2
    make(tmp_path, "b.md", "123456789012")
    assert cs.main(["--root", str(tmp_path)]) == 1
    (tmp_path / "b.md").unlink()
    (tmp_path / "answer.md").write_text("fine")
    assert cs.main(["--root", str(tmp_path)]) == 0
