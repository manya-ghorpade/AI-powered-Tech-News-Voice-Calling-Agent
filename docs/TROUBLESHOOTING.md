# Troubleshooting

## PowerShell / Python

### `Activate.ps1 cannot be loaded because running scripts is disabled`

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

This affects only the current PowerShell session.

### `python` opens the Microsoft Store or is not found

Install Python 3.10+ from https://www.python.org/downloads/windows/ and tick
**Add python.exe to PATH**. Then reopen PowerShell and check `python --version`.

### `No module named dotenv` / `pytest`

The venv is not active or dependencies are missing:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Tests fail because files are “missing”

Some tests assert the documentation exists. Create the full structure (or run
from the project root). `python scripts/verify_configuration.py` lists exactly
what is missing.

---

## OpenCode / MCP

### `opencode` is not recognized

The desktop app bundles the CLI. Use:

```powershell
$cli = "$env:LOCALAPPDATA\Programs\@opencodedesktop\resources\opencode-cli.exe"
& $cli --version
```

### `mcp list` shows `needs authentication`

OAuth has not completed:

```powershell
& $cli mcp auth elevenlabs
```

or run `/mcps` inside OpenCode and sign in. A browser window must open.

### Browser sign-in ends on a page that will not load

Copy the full `http://127.0.0.1:<port>/callback?...` URL from the address bar and
paste it into the OpenCode/CLI prompt.

### `mcp list` shows `error`

- Confirm the URL is exactly `https://api.elevenlabs.io/v1/mcp`.
- If you use an isolated workspace, use the matching residency URL.
- Check VPN/proxy/firewall; MCP uses HTTPS (443).
- Re-run with logs:
  ```powershell
  & $cli --print-logs mcp list
  ```
- A 401/403 usually means expired or missing OAuth — run `mcp auth` again.

### MCP shows `connected` but no tools appear

- Restart the OpenCode session/app so it reloads the tool catalogue.
- Ask OpenCode to list MCP tools; under Code Mode they are grouped as
  `tools.elevenlabs.*`.
- Check permissions: a deny rule matching `elevenlabs_*` hides the tools.
- Confirm the server isn’t `disabled: true`.

### I edited config but nothing changed

- Ensure you edited the config for the **workspace OpenCode is running in**.
- A higher-precedence project config replaces the whole server object with the
  same name — repeat every field.
- Reload configuration with the `reload` command or restart OpenCode.

### Config parse error

`opencode.jsonc` allows comments but not unquoted keys or single quotes. Run:

```powershell
python scripts/verify_configuration.py
```

to get a precise parse error.

### OAuth succeeds but tools still say unauthorised

- The OAuth grant may lack the agent scopes; revoke and re-authorise, approving
  the agent permissions.
- You may be signed into a different workspace than expected — check the
  workspace picker on the consent screen.
- Free-tier restrictions may apply to some tools.

---

## ElevenLabs agent

### Agent creation fails with “voice not found”

You used an invented/incorrect voice ID. List voices first and use a real ID
from the authenticated workspace.

### First message does not match the brief

Copy the exact string from `config/agent_spec.json`. Watch for:

- straight apostrophe in “I've”
- em dash `—` (not a hyphen)
- trailing spaces

The verifier checks this exactly.

### Agent invents news

- Confirm the full system prompt from the spec was saved.
- Confirm the demo knowledge file is attached and still labelled DEMO.
- Re-test with “What happened in tech news today?” and expect a refusal to
  verify live news.
- If it persists, add an explicit line: “If no tool returned items, say you
  cannot verify live news and offer documented examples only.”

### Voice sounds wrong / too salesy

Pick another female English voice from the workspace and re-read the agent to
confirm the ID changed. Update `config/agent_spec.json`.

### Changes publish immediately

Updating via MCP publishes on the targeted branch (default `main`). This is
expected. Review before changing production agents.

---

## Twilio

### Import fails: “number not found”

- The number must be **active** in the **same** Twilio account whose SID you
  used.
- Use E.164 format (`+1415...`).
- For API Key imports, you may also need the Account Auth Token
  (`account_auth_token`) so inbound signatures validate.

### Import fails on SMS configuration

Some numbers don’t support SMS. When importing via API, set `enable_sms: false`.
The dashboard usually handles this automatically.

### Outbound call fails with error 13247

“Dial: Invalid From number (caller ID).” You are presenting an Indian (+91)
caller ID, which is blocked by Do Not Originate. Use a **non-Indian** number.

### Trial account cannot call the number

Trial accounts can usually call only **verified** numbers. Verify the recipient
in Twilio, or upgrade (costs money — get approval).

### Call connects but no audio / application error

- Confirm the number was imported into ElevenLabs, not only bought in Twilio.
- Confirm an agent is assigned (inbound).
- Confirm the webhook matches your workspace region; prefer the auto-configured
  value from the native import.
- Confirm the workspace has an active paid subscription/credits.
- Check **Calls History** for the failure reason.

### Calls to India fail or are blocked

Review the India rules in `docs/TWILIO_SETUP.md` §3. Use an international
non-Indian caller ID, low volume, and a consented recipient. Some routes are
filtered by carriers; this is outside your control. Record the exact error.

### I don’t want to spend money

Don’t buy a number. Use the ElevenLabs dashboard tester and widget for the demo,
and document that telephony was not enabled.

---

## Security

### I accidentally exposed a token

1. Rotate/revoke it immediately in the provider console.
2. Remove it from files and Git history.
3. Never paste it into chat or screenshots again.

### `.env` appears in `git status`

It should not. Confirm `.gitignore` contains `.env` and run:

```powershell
git check-ignore -v .env
```

If it was already committed, remove it from the index and rotate the secret:

```powershell
git rm --cached .env
```

---

## Getting more signal

```powershell
# Environment
python scripts/check_environment.py

# Config + secret scan
python scripts/verify_configuration.py

# Tests
python -m pytest -q

# MCP state
& $cli mcp list

# Optional Twilio account check (read-only)
python scripts/check_twilio.py
```
