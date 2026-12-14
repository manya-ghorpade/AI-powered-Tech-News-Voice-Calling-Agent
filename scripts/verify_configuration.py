"""Validate the project's configuration without touching the network.

Usage (PowerShell, from the project folder):
    .\\.venv\\Scripts\\python.exe scripts/verify_configuration.py

Exit code 0 = all required checks passed. Warnings do not fail the run.
"""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

from config_utils import (
    EXPECTED_ENV_KEYS,
    EXPECTED_FIRST_MESSAGE,
    PROJECT_ROOT,
    elevenlabs_server,
    find_opencode_config,
    load_agent_spec,
    load_jsonc,
    parse_env_file,
)

OFFICIAL_MCP_URLS = {
    "https://api.elevenlabs.io/v1/mcp",
    "https://api.eu.residency.elevenlabs.io/v1/mcp",
    "https://api.in.residency.elevenlabs.io/v1/mcp",
    "https://api.sg.residency.elevenlabs.io/v1/mcp",
}

REQUIRED_FILES = [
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
    "docs/PROJECT_OVERVIEW.md",
    "docs/ARCHITECTURE.md",
    "docs/SETUP_GUIDE.md",
    "docs/MCP_EXPLANATION.md",
    "docs/ELEVENLABS_SETUP.md",
    "docs/TWILIO_SETUP.md",
    "docs/TROUBLESHOOTING.md",
    "docs/DEMO_GUIDE.md",
    "docs/SUBMISSION_CHECKLIST.md",
    "screenshots/README.md",
]

SYSTEM_PROMPT_PHRASES = [
    "Do not invent news",
    "cannot verify live news",
    "Do not request passwords",
    "Respect requests to stop",
    "Do not initiate calls without explicit authorization",
    "2\u20134 concise updates",
]

SECRET_PATTERNS = [
    ("OpenAI-style key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("ElevenLabs-style key", re.compile(r"\bsk_[A-Za-z0-9_-]{20,}")),
    ("Twilio Account SID", re.compile(r"\bAC[0-9a-fA-F]{32}\b")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Private key block", re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----")),
]

SKIP_DIRS = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", ".ruff_cache", "screenshots"}
TEXT_SUFFIXES = {".py", ".md", ".json", ".jsonc", ".txt", ".env", ".example", ".yaml", ".yml", ".toml", ".ini", ".cfg"}


@dataclass
class Check:
    name: str
    passed: bool
    detail: str
    warning: bool = False


def check_structure() -> list[Check]:
    missing = [rel for rel in REQUIRED_FILES if not (PROJECT_ROOT / rel).exists()]
    return [
        Check(
            "Project structure",
            passed=not missing,
            detail="all required files present" if not missing else f"missing: {', '.join(missing)}",
        )
    ]


def check_opencode_config() -> list[Check]:
    checks: list[Check] = []
    config_path = PROJECT_ROOT / "opencode.jsonc"
    if not config_path.exists():
        return [Check("OpenCode config", False, "opencode.jsonc missing")]
    try:
        cfg = load_jsonc(config_path)
    except Exception as exc:  # noqa: BLE001
        return [Check("OpenCode config syntax", False, f"cannot parse: {exc}")]
    checks.append(Check("OpenCode config syntax", True, "valid JSONC"))

    server = elevenlabs_server(cfg)
    if not server:
        return checks + [Check("ElevenLabs MCP entry", False, "mcp.servers.elevenlabs missing")]
    checks.append(Check("ElevenLabs MCP entry", True, "present under mcp.servers.elevenlabs"))

    checks.append(
        Check(
            "MCP transport",
            server.get("type") == "remote",
            f"type={server.get('type')!r} (expected 'remote')",
        )
    )
    url = server.get("url")
    checks.append(
        Check(
            "MCP endpoint",
            url in OFFICIAL_MCP_URLS,
            f"{url} ({'official' if url in OFFICIAL_MCP_URLS else 'NOT an official endpoint'})",
        )
    )
    if url != "https://api.elevenlabs.io/v1/mcp":
        checks.append(Check("MCP region", True, "non-global residency endpoint selected", warning=True))
    checks.append(
        Check(
            "OAuth enabled",
            server.get("oauth", True) is not False and "headers" not in server,
            "OAuth in use; no API key stored in config"
            if server.get("oauth", True) is not False
            else "OAuth disabled - only acceptable for API-key servers",
        )
    )
    return checks


def check_agent_spec() -> list[Check]:
    checks: list[Check] = []
    try:
        spec = load_agent_spec()
    except Exception as exc:  # noqa: BLE001
        return [Check("Agent spec syntax", False, f"cannot parse: {exc}")]
    checks.append(Check("Agent spec syntax", True, "valid JSON"))

    checks.append(
        Check(
            "Agent name",
            spec.get("name") == "Tech Update Assistant",
            repr(spec.get("name")),
        )
    )
    description = str(spec.get("description", ""))
    checks.append(
        Check(
            "Agent description",
            "technology news assistant" in description.lower(),
            "describes a technology news assistant",
        )
    )
    checks.append(Check("Language", spec.get("language") == "en", repr(spec.get("language"))))
    checks.append(
        Check(
            "First message (exact)",
            spec.get("first_message") == EXPECTED_FIRST_MESSAGE,
            repr(spec.get("first_message")),
        )
    )

    prompt = str(spec.get("system_prompt", ""))
    missing = [phrase for phrase in SYSTEM_PROMPT_PHRASES if phrase not in prompt]
    checks.append(
        Check(
            "System prompt content",
            not missing,
            "required safety/accuracy rules present" if not missing else f"missing: {missing}",
        )
    )

    voice_id = spec.get("voice_selection", {}).get("voice_id")
    if voice_id is None:
        checks.append(
            Check("Voice selection", True, "not selected yet (fill after discovery)", warning=True)
        )
    else:
        checks.append(
            Check(
                "Voice selection",
                bool(re.fullmatch(r"[A-Za-z0-9]{15,40}", str(voice_id))),
                f"voice_id set ({len(str(voice_id))} chars, shape looks valid)",
            )
        )

    kb_ok = all((PROJECT_ROOT / rel).exists() for rel in spec.get("knowledge_base", []))
    checks.append(Check("Knowledge base file", kb_ok, "referenced files exist" if kb_ok else "missing referenced file"))
    return checks


def check_knowledge() -> list[Check]:
    path = PROJECT_ROOT / "knowledge" / "sample_tech_updates.md"
    if not path.exists():
        return [Check("Knowledge labelling", False, "sample_tech_updates.md missing")]
    text = path.read_text(encoding="utf-8")
    labelled = "DEMONSTRATION" in text.upper() and "NOT CURRENT NEWS" in text.upper()
    return [Check("Knowledge labelling", labelled, "clearly marked as demonstration, not current news")]


def check_gitignore() -> list[Check]:
    path = PROJECT_ROOT / ".gitignore"
    if not path.exists():
        return [Check(".gitignore", False, "missing")]
    entries = {line.strip() for line in path.read_text(encoding="utf-8").splitlines()}
    ignores_env = any(e in {".env", ".env*", "*/.env"} for e in entries)
    ignores_venv = any(e in {".venv/", ".venv", "venv/"} for e in entries)
    checks = [
        Check(".gitignore protects .env", ignores_env, ".env ignored" if ignores_env else ".env NOT ignored"),
        Check(".gitignore ignores .venv", ignores_venv, ".venv ignored" if ignores_venv else ".venv NOT ignored"),
    ]
    env_path = PROJECT_ROOT / ".env"
    if env_path.exists() and (PROJECT_ROOT / ".git").exists():
        try:
            result = subprocess.run(
                ["git", "check-ignore", "-q", ".env"],
                cwd=PROJECT_ROOT,
                capture_output=True,
            )
            checks.append(
                Check(
                    "git check-ignore .env",
                    result.returncode == 0,
                    "ignored by git" if result.returncode == 0 else "NOT ignored by git",
                )
            )
        except OSError as exc:
            checks.append(Check("git check-ignore .env", False, f"could not run git: {exc}"))
    return checks


def check_env_example() -> list[Check]:
    path = PROJECT_ROOT / ".env.example"
    if not path.exists():
        return [Check(".env.example", False, "missing")]
    values = parse_env_file(path)
    checks = []
    missing = [key for key in EXPECTED_ENV_KEYS if key not in values]
    checks.append(
        Check(".env.example keys", not missing, "all expected keys present" if not missing else f"missing: {missing}")
    )
    filled = [key for key in EXPECTED_ENV_KEYS if values.get(key)]
    checks.append(
        Check(
            ".env.example has no real values",
            not filled,
            "placeholders are empty" if not filled else f"non-empty placeholders: {filled}",
        )
    )
    return checks


def scan_for_secrets() -> list[Check]:
    findings: list[str] = []
    for path in PROJECT_ROOT.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.name == ".env":
            continue  # local secret file, expected to exist and be ignored
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name not in {".env.example", ".gitignore"}:
            continue
        try:
            if path.stat().st_size > 1_000_000:
                continue
            content = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for label, pattern in SECRET_PATTERNS:
            for match in pattern.finditer(content):
                masked = match.group(0)[:6] + "..." if len(match.group(0)) > 6 else "..."
                findings.append(f"{path.relative_to(PROJECT_ROOT)}: {label} ({masked})")
    return [
        Check(
            "No hard-coded secrets",
            not findings,
            "no credential-like strings found" if not findings else "; ".join(findings),
        )
    ]


def check_requirements() -> list[Check]:
    path = PROJECT_ROOT / "requirements.txt"
    if not path.exists():
        return [Check("requirements.txt", False, "missing")]
    text = path.read_text(encoding="utf-8").lower()
    checks = [
        Check("requirements.txt: python-dotenv", "python-dotenv" in text, "declared"),
        Check("requirements.txt: pytest", "pytest" in text, "declared"),
    ]
    return checks


def check_parent_config() -> list[Check]:
    """The running OpenCode workspace may keep its own config one level up."""
    config = find_opencode_config(PROJECT_ROOT.parent)
    if not config or config.parent == PROJECT_ROOT:
        return []
    try:
        cfg = load_jsonc(config)
        server = elevenlabs_server(cfg)
        return [
            Check(
                "Workspace-level OpenCode config",
                bool(server),
                f"{config} contains the elevenlabs server" if server else f"{config} has no elevenlabs server",
                warning=not server,
            )
        ]
    except Exception as exc:  # noqa: BLE001
        return [Check("Workspace-level OpenCode config", False, f"{config}: {exc}", warning=True)]


def main() -> int:
    print("=" * 72)
    print("Tech Update Voice Agent - configuration verification")
    print("=" * 72)
    checks: list[Check] = []
    for group in (
        check_structure,
        check_opencode_config,
        check_agent_spec,
        check_knowledge,
        check_gitignore,
        check_env_example,
        scan_for_secrets,
        check_requirements,
        check_parent_config,
    ):
        checks.extend(group())

    for check in checks:
        status = "WARN" if check.warning and check.passed else ("PASS" if check.passed else "FAIL")
        print(f"[{status}] {check.name}: {check.detail}")

    failed = [c for c in checks if not c.passed]
    warned = [c for c in checks if c.warning and c.passed]
    print("-" * 72)
    print(f"Summary: {len(checks)} checks, {len(failed)} failed, {len(warned)} warnings")
    print("=" * 72)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
