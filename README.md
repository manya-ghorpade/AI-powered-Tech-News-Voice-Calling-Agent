# AI-Powered Tech Update Voice Agent

**ElevenLabs + Twilio + Model Context Protocol (MCP) + OpenCode**

A workshop project that builds a real AI voice agent which phones a recipient and
delivers short, jargon-free technology updates — and manages the whole agent
through the **official hosted ElevenLabs MCP server** from inside OpenCode.

---

## What this project is

- An **ElevenLabs conversational agent** named **Tech Update Assistant**.
- A **natural female English voice** that sounds like a knowledgeable colleague.
- A **first message**: “Hey, I've got some quick tech updates for you — should I go ahead?”
- Waits for consent, then delivers **2–4 short updates** and handles follow-ups.
- **No invented news**: the agent is told to admit when it cannot verify live news.
- A **Twilio phone number** imported into ElevenLabs for inbound and/or outbound calls.
- **MCP** used as the bridge between OpenCode and the ElevenLabs workspace.

> This is **not** a Python simulation of a phone call. Python is used only for
> local checks and tests. The agent itself lives in ElevenLabs; the phone line is
> Twilio.

---

## Status legend

| Symbol | Meaning |
| --- | --- |
| ✅ | Done and verified locally |
| 🟡 | Configured, waiting for your account action (OAuth / login / payment) |
| ⬜ | Not started / depends on the previous step |
| ❌ | Blocked by an external limitation |

See **`docs/SUBMISSION_CHECKLIST.md`** for the live status table and evidence.

**Current status (2026-12-14):** the ElevenLabs MCP server is connected; the
**Tech Update Assistant** agent exists (`agent_7601m9s7dw02fbz8tta638m90n83`)
with the **Priya** voice (`cAH4YVTUer5jdQZqS1Pr`). Twilio is not connected and
no phone call has been placed.

---

## Quick start (Windows PowerShell)

```powershell
cd elevenlabs-mcp-project
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

# 1. Check the machine
python scripts/check_environment.py

# 2. Validate the project configuration (offline)
python scripts/verify_configuration.py

# 3. Run the tests
python -m pytest -q
```

Then connect ElevenLabs MCP:

```powershell
# Use the CLI bundled with the OpenCode desktop app
$cli = "$env:LOCALAPPDATA\Programs\@opencodedesktop\resources\opencode-cli.exe"
& $cli mcp list
& $cli mcp auth elevenlabs
```

Or, inside OpenCode, run `/mcps` → select **elevenlabs** → sign in. After the
browser sign-in completes, the ElevenLabs agent tools appear as
`tools.elevenlabs.*` (Code Mode) and can create/configure the agent.

> If `mcp list` reports `No MCP servers configured`, the `opencode.jsonc` is not
> at the root of the folder OpenCode has open as its workspace. This build keeps
> the active copy at the parent workspace root and a portable copy inside
> `elevenlabs-mcp-project/`.

Full instructions: **`docs/SETUP_GUIDE.md`**.

---

## Project structure

```text
elevenlabs-mcp-project/
├── README.md
├── .gitignore
├── .env.example
├── requirements.txt
├── opencode.jsonc              # Official hosted ElevenLabs MCP server
├── config/
│   └── agent_spec.json         # Single source of truth for the agent
├── docs/
│   ├── PROJECT_OVERVIEW.md
│   ├── ARCHITECTURE.md
│   ├── SETUP_GUIDE.md
│   ├── MCP_EXPLANATION.md
│   ├── ELEVENLABS_SETUP.md
│   ├── TWILIO_SETUP.md
│   ├── TROUBLESHOOTING.md
│   ├── DEMO_GUIDE.md
│   └── SUBMISSION_CHECKLIST.md
├── knowledge/
│   └── sample_tech_updates.md  # Labelled DEMO content, not live news
├── scripts/
│   ├── config_utils.py
│   ├── check_environment.py
│   ├── verify_configuration.py
│   └── check_twilio.py
├── tests/
│   └── test_configuration.py
└── screenshots/
    └── README.md
```

---

## The MCP configuration

`opencode.jsonc` (OpenCode **V2** schema):

```jsonc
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

- Remote servers use **OAuth by default**; no API key is stored in the file.
- The official hosted server replaced the older local `elevenlabs-mcp` Python
  package. See `docs/MCP_EXPLANATION.md` for the difference.
- India data-residency workspaces use
  `https://api.in.residency.elevenlabs.io/v1/mcp`.

---

## Security

- Secrets live in `.env` only; `.env` is git-ignored.
- `.env.example` contains **empty placeholders**.
- OAuth is preferred for MCP; no key is written into `opencode.jsonc`.
- `scripts/verify_configuration.py` and the test suite scan for common secret
  patterns and fail if they find any.
- Never paste real tokens into chat, docs, screenshots, or source.

---

## Local tests vs. external verification

`python -m pytest -q` proves the **project configuration** is correct. It does
**not** prove that ElevenLabs is authenticated or that a call was placed. Those
are recorded separately in `docs/SUBMISSION_CHECKLIST.md` only after they are
actually performed.

---

## Known limitations

- **No live news feed is connected.** The agent uses a clearly labelled demo
  knowledge file and must say it cannot verify live news. See
  `knowledge/sample_tech_updates.md` for how to add a real feed.
- **Twilio is account-gated.** Buying a number, importing it, and calling spend
  real money and require your explicit approval.
- **India telephony rules.** Twilio states outbound calls to India can only be
  made from international (non-Indian) numbers, and consent is required under
  TRAI/TCCCPR. Details in `docs/TWILIO_SETUP.md`.
- **OAuth is human-gated.** Sign-in was completed on 2026-12-14. If `mcp list`
  stops showing `connected`, re-run `mcp auth elevenlabs` or `/mcps`.

---

## License / usage

Workshop/educational use. You are responsible for consent, telecom regulations,
and any charges incurred in your ElevenLabs and Twilio accounts.
