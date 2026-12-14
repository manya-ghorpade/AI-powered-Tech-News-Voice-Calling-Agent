"""Read-only Twilio account check (optional).

Reads credentials from the environment or the project's .env file and asks the
Twilio REST API for basic account details. It never prints the SID/token values
and never changes anything in your Twilio account.

Usage (PowerShell, from the project folder):
    .\\.venv\\Scripts\\python.exe scripts/check_twilio.py

Requires TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN to be set. No extra packages.
"""

from __future__ import annotations

import base64
import json
import os
import sys
import urllib.error
import urllib.request

from config_utils import PROJECT_ROOT, parse_env_file


def load_credentials() -> tuple[str | None, str | None]:
    env = parse_env_file(PROJECT_ROOT / ".env")
    sid = os.environ.get("TWILIO_ACCOUNT_SID") or env.get("TWILIO_ACCOUNT_SID")
    token = os.environ.get("TWILIO_AUTH_TOKEN") or env.get("TWILIO_AUTH_TOKEN")
    return (sid or None, token or None)


def api_get(url: str, sid: str, token: str) -> dict:
    request = urllib.request.Request(url)
    credentials = base64.b64encode(f"{sid}:{token}".encode()).decode()
    request.add_header("Authorization", f"Basic {credentials}")
    request.add_header("Accept", "application/json")
    with urllib.request.urlopen(request, timeout=20) as response:  # noqa: S310 - fixed https URL
        return json.loads(response.read().decode())


def mask(value: str) -> str:
    return value[:4] + "..." + value[-2:] if len(value) > 8 else "***"


def main() -> int:
    sid, token = load_credentials()
    if not sid or not token:
        print("[WARN] TWILIO_ACCOUNT_SID / TWILIO_AUTH_TOKEN are not set.")
        print("       Copy .env.example to .env and fill them from https://console.twilio.com/.")
        return 0

    print(f"Using account {mask(sid)} (value masked)")
    base = f"https://api.twilio.com/2010-04-01/Accounts/{sid}.json"
    try:
        account = api_get(base, sid, token)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode(errors="ignore")[:300]
        print(f"[FAIL] Twilio API returned HTTP {exc.code}: {body}")
        print("       Check the SID/token, or whether the account is suspended.")
        return 1
    except urllib.error.URLError as exc:
        print(f"[FAIL] Could not reach Twilio: {exc.reason}")
        return 1

    print("[OK] Account reachable")
    print(f"     Friendly name : {account.get('friendly_name')}")
    print(f"     Status        : {account.get('status')}")
    print(f"     Type          : {account.get('type')}")

    try:
        numbers = api_get(
            f"https://api.twilio.com/2010-04-01/Accounts/{sid}/IncomingPhoneNumbers.json?PageSize=50",
            sid,
            token,
        )
    except urllib.error.HTTPError as exc:
        print(f"[WARN] Could not list phone numbers: HTTP {exc.code}")
        return 0

    items = numbers.get("incoming_phone_numbers", [])
    print(f"[OK] Incoming phone numbers: {len(items)}")
    for item in items:
        capabilities = item.get("capabilities", {})
        voice = "voice" if capabilities.get("voice") else "no-voice"
        print(f"     - {item.get('phone_number')} ({voice})")

    if not items:
        print("     No numbers yet. Buy/verify one in the Twilio console before importing into ElevenLabs.")
    print("\nReminder: Indian voice regulations apply. Read https://www.twilio.com/en-us/guidelines/in")
    return 0


if __name__ == "__main__":
    sys.exit(main())
