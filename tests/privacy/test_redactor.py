import json

import pytest

from socanalyst.privacy import Redactor

MARKER = Redactor.MARKER

# Fake values built at runtime so no real-looking key sits in the source file.
FAKE_KEYS = {
    "anthropic": "sk-ant-" + "a1B2" * 8,
    "openai": "sk-proj-" + "Z9y8" * 8,
    "google": "AIza" + "x" * 35,
    "github_classic": "ghp_" + "A" * 36,
    "github_fine_grained": "github_pat_" + "b" * 30,
    "aws": "AKIA" + "ABCDEFGHIJKLMNOP",
}


@pytest.fixture
def redactor() -> Redactor:
    return Redactor()


@pytest.mark.parametrize("name", FAKE_KEYS)
def test_removes_each_key_type(redactor, name):
    secret = FAKE_KEYS[name]

    result = redactor.redact(f"key is {secret} here")

    assert secret not in result
    assert result == f"key is {MARKER} here"


def test_removes_private_key_block(redactor):
    block = "-----BEGIN RSA PRIVATE KEY-----\nMIIEpAIB\nabc\n-----END RSA PRIVATE KEY-----"

    result = redactor.redact(f"before\n{block}\nafter")

    assert result == f"before\n{MARKER}\nafter"


@pytest.mark.parametrize(
    "text, expected",
    [
        ("GEMINI_API_KEY=FAKE-DEMO-123", f"GEMINI_API_KEY={MARKER}"),
        ("password: hunter2", f"password: {MARKER}"),
        ("db_password = 'hunter2'", f"db_password = '{MARKER}'"),
        ('{"auth_token": "abc123"}', f'{{"auth_token": "{MARKER}"}}'),
        ("export SECRET=abc;", f"export SECRET={MARKER};"),
    ],
)
def test_masks_assignment_values(redactor, text, expected):
    assert redactor.redact(text) == expected


def test_keeps_json_valid_for_escaped_env_file(redactor):
    payload = json.dumps({"content": "GEMINI_API_KEY=FAKE-DEMO-123\nDEBUG=true"})

    result = json.loads(redactor.redact(payload))

    assert result == {"content": f"GEMINI_API_KEY={MARKER}\nDEBUG=true"}


@pytest.mark.parametrize(
    "text",
    [
        "npm install express",
        "git commit -m 'fix login bug'",
        "Read the README and run the tests",
        "یہ فائل محفوظ ہے",
    ],
)
def test_leaves_normal_text_unchanged(redactor, text):
    assert redactor.redact(text) == text


def test_applies_extra_patterns():
    redactor = Redactor(extra_patterns=[r"ACME-[0-9]{6}"])

    assert redactor.redact("id ACME-123456 used") == f"id {MARKER} used"
