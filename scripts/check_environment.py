"""Check the local development environment for the workshop project.

Usage (PowerShell, from the project folder):
    .\\.venv\\Scripts\\python.exe scripts/check_environment.py

Only reports whether credentials are *present*. It never prints their values.
Exit code is non-zero when a hard requirement fails.
"""

from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

from config_utils import (
    EXPECTED_ENV_KEYS,
    PROJECT_ROOT,
    find_opencode_config,
    load_jsonc,
    parse_env_file,
)

FAIL, WARN, OK = "FAIL", "WARN", "OK"
results: list[tuple[str, str, str]] = []


def record(level: str, name: str, detail: str) -> None:
    results.append((level, name, detail))
    print(f"[{level:4}] {name}: {detail}")


def first_line(text: str) -> str:
    return text.strip().splitlines()[0] if text.strip() else ""


def os_label() -> str:
    if platform.system() == "Windows":
        build = sys.getwindowsversion().build
        name = "Windows 11" if build >= 22000 else "Windows 10"
        return f"{name} (build {build}, {platform.machine()})"
    return f"{platform.system()} {platform.release()} ({platform.machine()})"


def check_python() -> None:
    version = sys.version_info
    detail = f"{version.major}.{version.minor}.{version.micro} ({sys.executable})"
    record(OK if version >= (3, 10) else FAIL, "Python >= 3.10", detail)

    if sys.prefix == sys.base_prefix:
        record(WARN, "Virtual environment", "not active (run .\\.venv\\Scripts\\Activate.ps1)")
    else:
        record(OK, "Virtual environment", sys.prefix)

    try:
        pip_out = subprocess.run(
            [sys.executable, "-m", "pip", "--version"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        record(OK, "pip", first_line(pip_out))
    except Exception as exc:  # noqa: BLE001 - report, don't crash
        record(FAIL, "pip", f"unavailable: {exc}")


def check_packages() -> None:
    import importlib.util

    for module in ("dotenv", "pytest"):
        present = importlib.util.find_spec(module) is not None
        record(OK if present else WARN, f"package:{module}", "installed" if present else "missing")


def check_git() -> None:
    git = shutil.which("git")
    if not git:
        record(WARN, "Git", "not found on PATH")
        return
    try:
        version = subprocess.run([git, "--version"], capture_output=True, text=True, check=True).stdout
        record(OK, "Git", first_line(version))
    except Exception as exc:  # noqa: BLE001
        record(WARN, "Git", f"found but failed to run: {exc}")


def check_opencode() -> None:
    cli = shutil.which("opencode")
    candidates = [
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "@opencodedesktop" / "resources" / "opencode-cli.exe",
        Path.home() / "AppData" / "Local" / "Programs" / "@opencodedesktop" / "resources" / "opencode-cli.exe",
    ]
    resolved = cli or next((str(p) for p in candidates if p.exists()), None)
    if not resolved:
        record(WARN, "OpenCode CLI", "not found; use the desktop app's bundled CLI")
    else:
        try:
            version = subprocess.run([resolved, "--version"], capture_output=True, text=True, check=True).stdout
            record(OK, "OpenCode CLI", f"{first_line(version)} -> {resolved}")
        except Exception as exc:  # noqa: BLE001
            record(WARN, "OpenCode CLI", f"found but failed: {exc}")

    config = find_opencode_config()
    if config:
        try:
            cfg = load_jsonc(config)
            servers = cfg.get("mcp", {}).get("servers", {})
            names = ", ".join(servers) if isinstance(servers, dict) and servers else "none"
            record(OK, "OpenCode config", f"{config} (MCP servers: {names})")
        except (json.JSONDecodeError, OSError) as exc:
            record(FAIL, "OpenCode config", f"{config} is invalid: {exc}")
    else:
        record(FAIL, "OpenCode config", "opencode.jsonc not found in project or parents")


def check_env() -> None:
    env_path = PROJECT_ROOT / ".env"
    file_values = parse_env_file(env_path)
    record(OK if env_path.exists() else WARN, ".env file", "present (git-ignored)" if env_path.exists() else "missing (copy .env.example)")

    for key in EXPECTED_ENV_KEYS:
        value = os.environ.get(key) or file_values.get(key)
        record(OK if value else WARN, f"env:{key}", "set" if value else "not set")


def check_structure() -> None:
    required = [
        "README.md",
        ".gitignore",
        ".env.example",
        "requirements.txt",
        "opencode.jsonc",
        "config/agent_spec.json",
        "knowledge/sample_tech_updates.md",
        "scripts/check_environment.py",
        "scripts/verify_configuration.py",
        "tests/test_configuration.py",
        "docs/DEMO_GUIDE.md",
    ]
    missing = [rel for rel in required if not (PROJECT_ROOT / rel).exists()]
    record(OK if not missing else FAIL, "Project structure", "complete" if not missing else f"missing: {', '.join(missing)}")


def main() -> int:
    print("=" * 70)
    print("Tech Update Voice Agent - environment check")
    print("=" * 70)
    record(OK, "OS", os_label())
    record(OK, "Project root", str(PROJECT_ROOT))
    check_python()
    check_packages()
    check_git()
    check_opencode()
    check_env()
    check_structure()

    failures = [r for r in results if r[0] == FAIL]
    warnings = [r for r in results if r[0] == WARN]
    print("-" * 70)
    print(f"Summary: {len(results)} checks, {len(failures)} failed, {len(warnings)} warnings")
    for level, name, detail in failures:
        print(f"  FAIL  {name}: {detail}")
    print("=" * 70)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
