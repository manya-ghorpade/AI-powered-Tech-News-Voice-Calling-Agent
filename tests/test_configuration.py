"""Automated local tests for configuration and project logic.

Run from the project folder:
    .\\.venv\\Scripts\\python.exe -m pytest -q

These tests are fully offline. They do NOT prove that ElevenLabs or Twilio are
connected; external verification is documented separately and is only recorded
when actually executed.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

from config_utils import (  # noqa: E402
    EXPECTED_ENV_KEYS,
    EXPECTED_FIRST_MESSAGE,
    elevenlabs_server,
    find_opencode_config,
    load_agent_spec,
    load_jsonc,
    parse_env_file,
    strip_jsonc,
)


# --------------------------------------------------------------------------
# Structure
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "relative",
    [
        "README.md",
        ".gitignore",
        ".env.example",
        "requirements.txt",
        "opencode.jsonc",
        "config/agent_spec.json",
        "knowledge/sample_tech_updates.md",
        "scripts/check_environment.py",
        "scripts/verify_configuration.py",
        "scripts/check_twilio.py",
        "tests/test_configuration.py",
        "docs/DEMO_GUIDE.md",
        "docs/SUBMISSION_CHECKLIST.md",
        "screenshots/README.md",
    ],
)
def test_required_path_exists(relative: str) -> None:
    assert (PROJECT_ROOT / relative).exists(), f"missing {relative}"


# --------------------------------------------------------------------------
# JSONC parsing and OpenCode config
# --------------------------------------------------------------------------
def test_strip_jsonc_keeps_strings_and_removes_comments() -> None:
    source = '{\n  // comment\n  "url": "https://example.com/a//b", /* block */\n  "n": 1\n}'
    assert '"https://example.com/a//b"' in strip_jsonc(source)
    assert "comment" not in strip_jsonc(source)
    assert "block" not in strip_jsonc(source)


def test_opencode_config_is_valid_and_declares_remote_elevenlabs() -> None:
    config_path = PROJECT_ROOT / "opencode.jsonc"
    cfg = load_jsonc(config_path)
    server = elevenlabs_server(cfg)
    assert server is not None, "mcp.servers.elevenlabs must exist"
    assert server["type"] == "remote"
    assert server["url"] in {
        "https://api.elevenlabs.io/v1/mcp",
        "https://api.eu.residency.elevenlabs.io/v1/mcp",
        "https://api.in.residency.elevenlabs.io/v1/mcp",
        "https://api.sg.residency.elevenlabs.io/v1/mcp",
    }
    # OAuth must not be disabled, and no API key may be stored in config.
    assert server.get("oauth", True) is not False
    assert "headers" not in server


def test_opencode_config_is_discoverable() -> None:
    found = find_opencode_config(PROJECT_ROOT)
    assert found is not None
    assert found.name in {"opencode.jsonc", "opencode.json"}


# --------------------------------------------------------------------------
# Agent specification
# --------------------------------------------------------------------------
def test_agent_name_and_language() -> None:
    spec = load_agent_spec()
    assert spec["name"] == "Tech Update Assistant"
    assert spec["language"] == "en"


def test_first_message_is_exact() -> None:
    spec = load_agent_spec()
    assert spec["first_message"] == EXPECTED_FIRST_MESSAGE
    # Guard against smart-quote/whitespace drift.
    assert spec["first_message"].endswith("go ahead?")


def test_system_prompt_contains_required_rules() -> None:
    prompt = load_agent_spec()["system_prompt"]
    for phrase in (
        "Do not invent news",
        "cannot verify live news",
        "Do not request passwords",
        "Respect requests to stop",
        "Do not initiate calls without explicit authorization",
        "2\u20134 concise updates",
        "Finish politely",
    ):
        assert phrase in prompt, f"system prompt is missing: {phrase}"


def test_voice_id_is_not_invented() -> None:
    voice = load_agent_spec()["voice_selection"]
    if voice.get("voice_id") is not None:
        assert isinstance(voice["voice_id"], str)
        assert 15 <= len(voice["voice_id"]) <= 40
        assert voice["voice_id"].isalnum()


def test_declared_knowledge_files_exist() -> None:
    spec = load_agent_spec()
    assert spec["knowledge_base"], "at least one knowledge file should be declared"
    for relative in spec["knowledge_base"]:
        assert (PROJECT_ROOT / relative).exists(), relative


# --------------------------------------------------------------------------
# Secrets and environment handling
# --------------------------------------------------------------------------
def test_env_example_contains_expected_keys_without_values() -> None:
    values = parse_env_file(PROJECT_ROOT / ".env.example")
    for key in EXPECTED_ENV_KEYS:
        assert key in values, key
        assert values[key] == "", f"{key} must stay empty in .env.example"


def test_gitignore_protects_env_and_venv() -> None:
    entries = {
        line.strip()
        for line in (PROJECT_ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    }
    assert any(e in {".env", ".env*"} for e in entries)
    assert any(e in {".venv/", ".venv", "venv/"} for e in entries)


def test_no_hardcoded_secret_patterns_in_tracked_sources() -> None:
    import re

    patterns = [
        re.compile(r"\bsk-[A-Za-z0-9_-]{20,}"),
        re.compile(r"\bsk_[A-Za-z0-9_-]{20,}"),
        re.compile(r"\bAC[0-9a-fA-F]{32}\b"),
        re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    ]
    skip_dirs = {".git", ".venv", "__pycache__", ".pytest_cache", "screenshots"}
    offenders: list[str] = []
    for path in PROJECT_ROOT.rglob("*"):
        if not path.is_file() or any(part in skip_dirs for part in path.parts):
            continue
        if path.name == ".env":
            continue
        if path.suffix.lower() not in {".py", ".md", ".json", ".jsonc", ".txt", ".toml", ".yml", ".yaml", ".example"}:
            continue
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if any(pattern.search(text) for pattern in patterns):
            offenders.append(str(path.relative_to(PROJECT_ROOT)))
    assert not offenders, f"credential-like strings found in: {offenders}"


def test_dotenv_parser_handles_quotes_and_comments(tmp_path: Path) -> None:
    env = tmp_path / ".env"
    env.write_text(
        "# comment\nA=1\nB=\"two words\"\nC='three'\n\nMALFORMED\n",
        encoding="utf-8",
    )
    values = parse_env_file(env)
    assert values == {"A": "1", "B": "two words", "C": "three"}


# --------------------------------------------------------------------------
# Knowledge-base safety
# --------------------------------------------------------------------------
def test_knowledge_base_is_labelled_as_demonstration() -> None:
    text = (PROJECT_ROOT / "knowledge" / "sample_tech_updates.md").read_text(encoding="utf-8")
    upper = text.upper()
    assert "DEMONSTRATION" in upper
    assert "NOT CURRENT NEWS" in upper
    assert "Connecting a real news source later" in text


def test_requirements_declare_local_tooling() -> None:
    text = (PROJECT_ROOT / "requirements.txt").read_text(encoding="utf-8").lower()
    assert "python-dotenv" in text
    assert "pytest" in text
