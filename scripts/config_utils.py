"""Shared, dependency-free helpers for the project's local tooling.

Nothing here performs network calls. Secrets are only ever checked for
*presence*, never printed.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]

# The exact first message required by the workshop brief (note the em dash).
EXPECTED_FIRST_MESSAGE = (
    "Hey, I've got some quick tech updates for you \u2014 should I go ahead?"
)

OPENCODE_CONFIG_NAMES = ("opencode.jsonc", "opencode.json")

# Credentials the local tooling may use. Presence is checked; values are not shown.
EXPECTED_ENV_KEYS = (
    "ELEVENLABS_API_KEY",
    "ELEVENLABS_AGENT_ID",
    "TWILIO_ACCOUNT_SID",
    "TWILIO_AUTH_TOKEN",
    "TWILIO_PHONE_NUMBER",
    "RECIPIENT_PHONE_NUMBER",
)


def strip_jsonc(text: str) -> str:
    """Remove // and /* */ comments from JSONC without touching string contents."""
    out: list[str] = []
    i, n = 0, len(text)
    in_string = False
    escaped = False
    while i < n:
        ch = text[i]
        if in_string:
            out.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            i += 1
            continue
        if ch == '"':
            in_string = True
            out.append(ch)
            i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "/":
            while i < n and text[i] not in "\r\n":
                i += 1
            continue
        if ch == "/" and i + 1 < n and text[i + 1] == "*":
            i += 2
            while i + 1 < n and not (text[i] == "*" and text[i + 1] == "/"):
                i += 1
            i += 2
            continue
        out.append(ch)
        i += 1
    stripped = "".join(out)
    # Drop trailing commas (JSONC allows them; json.loads does not).
    return re.sub(r",(\s*[}\]])", r"\1", stripped)


def load_jsonc(path: Path) -> Any:
    return json.loads(strip_jsonc(path.read_text(encoding="utf-8")))


def load_agent_spec(path: Path | None = None) -> dict[str, Any]:
    return load_jsonc(path or PROJECT_ROOT / "config" / "agent_spec.json")


def parse_env_file(path: Path) -> dict[str, str]:
    """Minimal .env parser used only to report which keys are set."""
    values: dict[str, str] = {}
    if not path.exists():
        return values
    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            values[key] = value
    return values


def find_opencode_config(start: Path | None = None) -> Path | None:
    """Walk upward from *start* looking for an OpenCode project config."""
    current = (start or PROJECT_ROOT).resolve()
    for directory in (current, *current.parents):
        for name in OPENCODE_CONFIG_NAMES:
            candidate = directory / name
            if candidate.exists():
                return candidate
    return None


def elevenlabs_server(cfg: Any) -> dict[str, Any] | None:
    """Return the configured elevenlabs MCP server entry, if any."""
    if not isinstance(cfg, dict):
        return None
    mcp = cfg.get("mcp")
    if not isinstance(mcp, dict):
        return None
    servers = mcp.get("servers")
    if not isinstance(servers, dict):
        return None
    entry = servers.get("elevenlabs")
    return entry if isinstance(entry, dict) else None
