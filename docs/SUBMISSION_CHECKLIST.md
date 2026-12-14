# Workshop Submission Checklist

**Project:** AI-Powered Tech Update Voice Calling Agent using ElevenLabs, Twilio
and MCP
**Environment:** Windows 11, PowerShell, Python 3.11.9, OpenCode v2.0.24
**Last updated:** see the “Evidence log” at the bottom.

> Status is only upgraded when the corresponding action has actually been
> executed and observed. Configuration files alone are not evidence of a live
> connection or a phone call.

---

## 1. Project summary

### Project name
AI-Powered Tech Update Voice Calling Agent using ElevenLabs, Twilio and Model
Context Protocol (MCP).

### Objective
Build a real ElevenLabs voice agent that delivers 2–4 short technology updates
by phone, waits for consent, handles follow-ups, and ends politely — configured
and verified through the official hosted ElevenLabs MCP server from OpenCode.

### Problem statement
People want to stay current with AI, software, and security news but lack time to
read multiple sources. A short, conversational phone briefing solves this, but
must avoid hallucinated news and must respect consent and telecom rules.

### Technology stack
| Layer | Technology |
| --- | --- |
| Voice agent | ElevenLabs Agents |
| Telephony | Twilio (native integration) |
| Control plane | ElevenLabs hosted MCP server |
| MCP client / IDE | OpenCode v2.0.24 |
| Local tooling | Python 3.11, pytest |
| Version control | Git |

### System architecture
See `docs/ARCHITECTURE.md`. Summary: OpenCode → MCP/OAuth → ElevenLabs workspace
→ Twilio number → recipient. No local server is in the call path.

### MCP explanation
See `docs/MCP_EXPLANATION.md`. OpenCode is the MCP client; the hosted server at
`https://api.elevenlabs.io/v1/mcp` exposes agent tools. OAuth is used; no API key
is stored in project config.

### ElevenLabs explanation
See `docs/ELEVENLABS_SETUP.md`. The agent “Tech Update Assistant” is created from
`config/agent_spec.json` with an exact first message, a female English voice, a
safety-focused system prompt, and a demo-labelled knowledge base.

### Twilio explanation
See `docs/TWILIO_SETUP.md`. A Twilio number is imported via Channels → Telephony
(native integration). India rules are documented: outbound to India must use a
non-Indian caller ID, consent is required, and OTP/2FA is not permitted.

### Implementation details
- `opencode.jsonc` — V2 MCP config, official endpoint, OAuth.
- `config/agent_spec.json` — canonical agent definition.
- `knowledge/sample_tech_updates.md` — DEMO content, not live news.
- `scripts/check_environment.py` — machine/OpenCode/env checks.
- `scripts/verify_configuration.py` — offline validation + secret scan.
- `scripts/check_twilio.py` — read-only Twilio account/number check.
- `tests/test_configuration.py` — offline pytest suite.
- `docs/*` — setup, architecture, demo, troubleshooting, submission.

---

## 2. Agent configuration (to verify in the account)

| Field | Required value | Actual (from read-back) |
| --- | --- | --- |
| Agent ID | Created in the workspace | `agent_7601m9s7dw02fbz8tta638m90n83` |
| Name | Tech Update Assistant | ✅ `Tech Update Assistant` |
| Description | Technology news assistant, voice conversations | Recorded in `config/agent_spec.json`; not exposed as a readable field by the agent API used here |
| Language | English (`en`) | ✅ `en` |
| First message | `Hey, I've got some quick tech updates for you — should I go ahead?` | ✅ Exact match (byte-for-byte) |
| Voice | Natural, warm, clear female English; real ID | ✅ Priya — Friendly, Warm, Crisp, Expressive (en-indian, female) |
| Voice ID | (discovered, not invented) | ✅ `cAH4YVTUer5jdQZqS1Pr` |
| System prompt | From `config/agent_spec.json` | ✅ Read back, 1,831 characters; accuracy, privacy, consent and stop rules present |
| Knowledge base | `knowledge/sample_tech_updates.md` (DEMO) | ✅ `Demo tech updates — not live news` (`Bg5PIgcbJ4AxTxH2Yrhw`), 1 page, usage `auto` |
| Updates per call | 2–4, after consent | ✅ Instructed in the system prompt |

---

## 3. Acceptance criteria

Legend: ✅ done & verified · 🟡 waiting on your account action · ⬜ pending · ❌ blocked

| # | Criterion | Status | Evidence / next action |
| --- | --- | --- | --- |
| 1 | Project workspace created | ✅ | `elevenlabs-mcp-project/` with docs, scripts, tests |
| 2 | Python environment verified | ✅ | `scripts/check_environment.py` (see evidence log) |
| 3 | OpenCode MCP configuration created and validated | ✅ | `opencode.jsonc`; `verify_configuration.py` |
| 4 | ElevenLabs MCP authenticated and connected | ✅ | OAuth completed 2026-12-14; `mcp list` → `✓ elevenlabs connected` |
| 5 | Available ElevenLabs tools discovered | ✅ | 275 hosted tools; used `creative_list_voices`, `agents_create`, `agents_get`, `agents_create_kb_text`, `agents_attach_kb_document`, `agents_publish_draft` |
| 6 | Actual Tech Update Assistant created in ElevenLabs | ✅ | `agent_7601m9s7dw02fbz8tta638m90n83` |
| 7 | Female voice selected | ✅ | Priya (`cAH4YVTUer5jdQZqS1Pr`), en-indian, warm and conversational |
| 8 | First message configured | ✅ | Read back exactly: `Hey, I've got some quick tech updates for you — should I go ahead?` |
| 9 | Agent instructions saved | ✅ | System prompt read back (1,831 characters) with accuracy/privacy/consent rules |
| 10 | Current-news accuracy behaviour addressed | ✅ (design + config) | Prompt rules plus published demo-labelled knowledge base; no live conversation test yet |
| 11 | Twilio account and permissions checked | 🟡 | `scripts/check_twilio.py` after filling `.env` |
| 12 | Twilio integration configured, if eligible | 🟡 | Import number in ElevenLabs; needs paid account + approval |
| 13 | Outbound calling capability verified, if eligible | ⬜ | Dashboard outbound test with consent/approval |
| 14 | Local tests executed successfully | ✅ | `python -m pytest -q` (see evidence log) |
| 15 | README and setup documentation completed | ✅ | `README.md`, `docs/SETUP_GUIDE.md` |
| 16 | Demonstration guide completed | ✅ | `docs/DEMO_GUIDE.md` |
| 17 | Workshop submission checklist completed | ✅ | This file |

---

## 4. Testing evidence

| Check | Command | Result | Notes |
| --- | --- | --- | --- |
| Environment | `python scripts/check_environment.py` | ✅ PASS | 18 checks, 0 failed, 7 warnings (unset secrets are expected) |
| Config + secrets | `python scripts/verify_configuration.py` | ✅ PASS | 23 checks, 0 failed, 0 warnings (voice ID now recorded) |
| Unit tests | `python -m pytest -q` | ✅ PASS | 28 passed in 0.19s |
| MCP status | `opencode-cli.exe mcp list` (from workspace root) | ✅ `✓ elevenlabs connected` | OAuth completed 2026-12-14 |
| Voice discovery | MCP `creative_list_voices` | ✅ | Female English results returned; selected Priya `cAH4YVTUer5jdQZqS1Pr` |
| Agent creation | MCP `agents_create` | ✅ | `agent_7601m9s7dw02fbz8tta638m90n83` |
| Agent read-back | MCP `agents_get` | ✅ | Name, `en`, first message and voice ID all exact; prompt 1,831 chars |
| Knowledge publish | MCP `agents_create_kb_text` → `agents_attach_kb_document` → `agents_publish_draft` | ✅ | Document `Bg5PIgcbJ4AxTxH2Yrhw`, live version `agtvrsn_2901m9s7fr1fed28sbh9k2xbskqn`, 1 page |
| Twilio (read-only) | `python scripts/check_twilio.py` | 🟡 `WARN` | Credentials not set; no paid action taken |

> Paste the real command output (or a screenshot) here after running. Never
> write “passed” for a command you did not run.

---

## 5. Screenshots required

See `screenshots/README.md`. Minimum set:

- [ ] OpenCode open in the project
- [ ] `mcp list` showing `connected`
- [ ] Discovered ElevenLabs MCP tools
- [ ] Agent overview (name, language, voice)
- [ ] First message field (exact)
- [ ] System prompt section
- [ ] Knowledge base doc labelled DEMO
- [ ] Accuracy caveat (“cannot verify live news”)
- [ ] Conversation transcript (greeting → consent → updates → close)
- [ ] ElevenLabs Telephony page (if enabled)
- [ ] Twilio Active Numbers (if enabled)
- [ ] Calls History (only if a call was made)

Redact phone numbers, tokens, and account identifiers where appropriate.

---

## 6. Known limitations

1. **No live news feed.** The agent uses a demo-labelled knowledge file and is
   instructed to say it cannot verify live news. A real feed can be added later
   via an agent webhook tool or MCP server.
2. **OAuth is human-gated.** The workspace owner completed sign-in on
   2026-12-14. OAuth tokens can expire; if `mcp list` stops showing `connected`,
   re-run `mcp auth elevenlabs` (or `/mcps` in OpenCode).
3. **Twilio costs money.** Buying a number and calling require explicit
   approval; the project never does this automatically.
4. **India telephony constraints.** Twilio: outbound calls to India must
   originate from international (non-Indian) numbers; voice OTP/2FA is not
   permitted; high volumes of short calls may be blocked; consent is required
   under TRAI/TCCCPR. A +91 caller ID is blocked by Do Not Originate.
5. **Trial accounts** generally call only verified numbers.
6. **No live call is claimed** unless one was actually placed and observed.
7. **No live conversation test was run.** The agent was verified by configuration
   read-back; a dashboard/widget conversation or phone call is still required to
   confirm conversational behaviour end-to-end.
8. **Screenshot files were not captured by automation.** The required screenshots
   remain a manual step; do not tick them until the images exist.

---

## 7. Final outcome (be precise)

Tick exactly one row per capability. Do not blur “configured” with “verified”.

| Capability | Completed locally | Connected externally | Created in ElevenLabs | Verified via Twilio | Demonstrated by real call |
| --- | --- | --- | --- | --- | --- |
| Project files, scripts, tests | ✅ | — | — | — | — |
| MCP server config | ✅ | ✅ | — | — | — |
| MCP OAuth connection | — | ✅ | — | — | — |
| Agent definition | ✅ | — | ✅ | — | — |
| Voice + first message | — | — | ✅ | — | — |
| Knowledge/accuracy setup | ✅ | — | ✅ | — | — |
| Twilio number import | — | ☐ | — | ☐ | — |
| Outbound call | — | — | — | ☐ | ☐ |

### Narrative outcome (edit after the demo)

> Locally: the workspace, configuration validation, and 28 offline tests are
> complete. Externally: the hosted MCP server is connected via OAuth
> (`mcp list` → `✓ elevenlabs connected`). In ElevenLabs: **Tech Update
> Assistant** is created (`agent_7601m9s7dw02fbz8tta638m90n83`) with **Priya**
> (`cAH4YVTUer5jdQZqS1Pr`), the exact first message, a 1,831-character
> safety/accuracy prompt, and a published demo-labelled knowledge base (1 page).
> Twilio: no number was imported and no call was placed because no Twilio
> account/payment approval or recipient consent was provided. Verification is by
> configuration read-back, **not** by a live conversation test.

---

## 8. Evidence log

| Date | Action | Result |
| --- | --- | --- |
| 2026-12-13 | Inspected environment | Windows 11, Python 3.11.9, Git 2.56, OpenCode 2.0.24 |
| 2026-12-13 | Created project scaffold | Structure, docs, config, scripts, tests |
| 2026-12-13 | Configured ElevenLabs MCP | `opencode.jsonc` (V2, official endpoint, OAuth) |
| 2026-12-13 | Ran environment check | 18 checks, 0 failed, 7 expected warnings |
| 2026-12-13 | Ran config verifier | 23 checks, 0 failed, 1 expected warning |
| 2026-12-13 | Ran test suite | 28 passed |
| 2026-12-13 | Checked MCP state | `elevenlabs  needs authentication` |
| 2026-12-13 | Checked Twilio | No credentials set; read-only helper warned, no spend |
| 2026-12-13 | Committed baseline | `bc61af2`, 23 tracked files |
| 2026-12-14 | Fixed OpenCode DNS failure | Restarted background service; `mcp list` recovered |
| 2026-12-14 | Completed ElevenLabs OAuth | `✓ elevenlabs connected` |
| 2026-12-14 | Discovered hosted MCP tools | 275 tools available; agent/voice/knowledge tools identified |
| 2026-12-14 | Selected real workspace voice | Priya — `cAH4YVTUer5jdQZqS1Pr` |
| 2026-12-14 | Created Tech Update Assistant | `agent_7601m9s7dw02fbz8tta638m90n83` |
| 2026-12-14 | Published demo knowledge base | `Bg5PIgcbJ4AxTxH2Yrhw`, 1 page, live version `agtvrsn_2901m9s7fr1fed28sbh9k2xbskqn` |
| 2026-12-14 | Verified agent read-back | Name, `en`, first message and voice exact; prompt 1,831 chars |
| 2026-12-14 | Re-ran local checks | 18/0/7; 23/0/0; 28 tests passed |
| 2026-12-14 | Committed live evidence | `bebbaf9`, 5 files updated |
