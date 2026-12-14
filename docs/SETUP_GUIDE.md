# Setup Guide (Windows 10/11 + PowerShell)

This guide takes you from a clean machine to a verified MCP connection and a
configured ElevenLabs agent. Commands are PowerShell.

---

## 0. Prerequisites

| Requirement | Check | Notes |
| --- | --- | --- |
| Windows 10/11 | `winver` | Tested on Windows 11 |
| PowerShell 5.1+ | `$PSVersionTable.PSVersion` | 5.1 or 7+ |
| Python 3.10+ | `python --version` | Tested with 3.11.9 |
| Git | `git --version` | Optional but recommended |
| OpenCode desktop | App installed | Bundles the CLI |
| ElevenLabs account | https://elevenlabs.io | Free tier works for agent creation |
| Twilio account | https://console.twilio.com | Needs payment for a number |

> The OpenCode CLI may not be on `PATH`. Use the bundled path:
> `$env:LOCALAPPDATA\Programs\@opencodedesktop\resources\opencode-cli.exe`

---

## 1. Create and activate the virtual environment

```powershell
cd "C:\Users\<you>\...\elevenlabs-mcp-project"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

You should see `(.venv)` in the prompt.

---

## 2. Install dependencies

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Only `python-dotenv` and `pytest` are needed. The agent runs in the cloud.

---

## 3. Create your local `.env`

```powershell
Copy-Item .env.example .env
```

Edit `.env` in your editor. **Do not commit it.** It is already in `.gitignore`.
Leave values empty until you actually have them.

---

## 4. Verify the machine

```powershell
python scripts/check_environment.py
```

Expected highlights:

- `Python >= 3.10` → OK
- `Virtual environment` → OK
- `OpenCode CLI` → OK (shows the bundled path)
- `OpenCode config` → OK, `MCP servers: elevenlabs`
- `.env file` → OK
- env keys → `not set` until you fill them (this is fine)

Hard failures must be fixed before continuing.

---

## 5. Validate project configuration (offline)

```powershell
python scripts/verify_configuration.py
```

This checks:

- required files exist,
- `opencode.jsonc` parses and points at an official endpoint,
- OAuth is not disabled and no API key is in the config,
- the first message matches the brief exactly,
- the system prompt contains the safety/accuracy rules,
- the knowledge file is labelled as demonstration content,
- `.env` and `.venv` are git-ignored,
- no credential-like strings are hard-coded.

Run the automated tests too:

```powershell
python -m pytest -q
```

---

## 6. Connect the ElevenLabs MCP server

The project config already declares the server:

```jsonc
// opencode.jsonc
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "elevenlabs": {
        "type": "remote",
        "url": "https://api.elevenlabs.io/v1/mcp"
      }
    }
  }
}
```

Check what OpenCode sees:

```powershell
$cli = "$env:LOCALAPPDATA\Programs\@opencodedesktop\resources\opencode-cli.exe"
& $cli mcp list
```

> **Where the config must live:** `opencode.jsonc` has to sit at the root of the
> folder you open as the OpenCode workspace. This build keeps the active copy at
> the parent workspace root and a portable copy inside `elevenlabs-mcp-project/`.
> If `mcp list` says `No MCP servers configured`, you are running it against a
> workspace whose root does not contain the file — open the correct folder or copy
> `opencode.jsonc` there.

Typical output before sign-in:

```text
elevenlabs  needs authentication
```

### Authorise with OAuth (human action required)

Either:

**Option A — inside OpenCode**

1. Run `/mcps`.
2. Select `elevenlabs`.
3. Choose sign in / connect.
4. Your browser opens the ElevenLabs consent screen.
5. Sign in, choose the workspace, review scopes, click **Authorize**.
6. Return to OpenCode; the server should show `connected`.

**Option B — CLI**

```powershell
& $cli mcp auth elevenlabs
```

This starts the same browser flow. If the browser cannot reach OpenCode, copy
the full `http://127.0.0.1:<port>/callback?...` URL from the address bar and
paste it into the prompt.

> Free accounts: if the consent screen rejects a scope, approve only the agent
> scopes you need. Do not grant more than necessary.

### Confirm the connection

```powershell
& $cli mcp list
```

Look for `connected`. **Do not claim success until you see it.**

---

## 7. Discover the ElevenLabs tools

After connecting, OpenCode exposes the server's tools (Code Mode):

```text
tools.elevenlabs.<tool_name>(...)
```

To inspect them, ask OpenCode something like:

> “List the ElevenLabs MCP tools available and describe the agent-management ones.”

You can also list MCP resources:

```text
opencode_list_mcp_resources(server="elevenlabs")
```

Record the tool names you actually see in
`docs/SUBMISSION_CHECKLIST.md`. Never invent tool names.

---

## 8. Create the agent

OpenCode reads `config/agent_spec.json` and creates the agent through MCP. The
spec includes:

- name: **Tech Update Assistant**
- description, language `en`
- exact first message
- full system prompt
- knowledge base: `knowledge/sample_tech_updates.md`
- voice criteria (the actual `voice_id` is chosen from **your** workspace)

Detailed prompts to use are in `docs/ELEVENLABS_SETUP.md`.

After creation, **read the agent back** and confirm:

- name,
- first message byte-for-byte,
- voice is a female English voice,
- knowledge base attached,
- prompt saved.

---

## 9. Connect Twilio (optional, paid, requires approval)

Follow `docs/TWILIO_SETUP.md`. Summary:

1. Create/verify a Twilio account.
2. Buy a number **or** verify a caller ID (outbound only).
3. Import the number in ElevenLabs → Channels → Telephony.
4. Assign the agent (inbound-capable numbers).
5. Test with the dashboard’s outbound call button.

India-specific limits are documented there. Do not attempt to bypass them.

---

## 10. Run the final checks

```powershell
python scripts/check_environment.py
python scripts/verify_configuration.py
python -m pytest -q
& $cli mcp list
```

Then complete `docs/DEMO_GUIDE.md` and `docs/SUBMISSION_CHECKLIST.md`.

---

## 11. Troubleshooting

See `docs/TROUBLESHOOTING.md` for activation errors, MCP auth loops, invalid
config, and Twilio issues.
