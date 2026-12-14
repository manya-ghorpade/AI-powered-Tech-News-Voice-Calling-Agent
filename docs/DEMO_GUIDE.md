# Demo Guide

A complete, honest demonstration sequence for the workshop. It shows what is
real, what is configured, and what still requires account action.

> **Rule:** never present a simulated call or a config file as proof of a live
> phone call. Only mark a step “shown” if you actually showed it.

---

## 0. Pre-demo checklist (15 minutes before)

- [ ] OpenCode is running in the `elevenlabs-mcp-project` workspace.
- [ ] `.venv` is active.
- [ ] `python scripts/check_environment.py` passes (warnings are fine).
- [ ] `python scripts/verify_configuration.py` passes.
- [ ] `python -m pytest -q` passes.
- [ ] `& $cli mcp list` shows `elevenlabs  connected`.
- [ ] ElevenLabs dashboard is signed in in another browser tab.
- [ ] Twilio console is signed in (if telephony is part of the demo).
- [ ] Recipient has consented; the number is verified if on trial.
- [ ] Screen recording or screenshots folder is ready.
- [ ] No `.env`, token, or phone number is visible on screen.

Start the terminal in the project folder:

```powershell
cd elevenlabs-mcp-project
.\.venv\Scripts\Activate.ps1
$cli = "$env:LOCALAPPDATA\Programs\@opencodedesktop\resources\opencode-cli.exe"
```

---

## 1. Show the project structure (1 min)

```powershell
Get-ChildItem
Get-ChildItem docs, config, scripts, tests, knowledge
```

**Say:** “The agent definition is in `config/agent_spec.json`; MCP config is in
`opencode.jsonc`; the knowledge file is explicitly labelled demo content.”

---

## 2. Show local validation (2 min)

```powershell
python scripts/check_environment.py
python scripts/verify_configuration.py
python -m pytest -q
```

Highlight:

- Python/venv/OpenCode detected.
- MCP config points at the official endpoint.
- First message matches exactly.
- Secret scan passes; `.env` is ignored.

**Screenshot:** terminal summary of the three commands.

---

## 3. Show the MCP connection (2 min)

```powershell
& $cli mcp list
```

Expected:

```text
elevenlabs  connected
```

If it says `needs authentication`, stop and complete the OAuth flow before the
demo (see `SETUP_GUIDE.md` §6). Do not pretend it is connected.

Inside OpenCode, run `/mcps` to show the server and its tools.

**Screenshot:** `mcp list` showing `connected`.

---

## 4. Show available MCP tools (2 min)

Ask OpenCode:

> “List the ElevenLabs MCP tools available, grouped by agent management,
> voices, knowledge base, and conversations.”

Show that the tools are real and named by the server. Do not read out tokens.

**Screenshot:** the tool list.

---

## 5. Show the agent in ElevenLabs (3 min)

In the dashboard:

1. Open **Agents**.
2. Open **Tech Update Assistant**.
3. Show name, description, language.
4. Show the **first message** exactly:
   `Hey, I've got some quick tech updates for you — should I go ahead?`
5. Show the **voice** (female English) and preview it.
6. Show the **system prompt** (accuracy + safety rules).
7. Show the attached **knowledge base** document, labelled DEMO.

Or ask OpenCode to read the agent back and quote the first message exactly.

**Screenshot:** agent overview + first message + voice.
**Screenshot:** system prompt section.

---

## 6. Show the knowledge/accuracy behaviour (2 min)

Ask the agent tester: “What happened in tech news today?”

Expected: it says it cannot verify live news and offers documented examples
instead. This is the intended honest behaviour.

**Screenshot:** the refusal/caveat message.

---

## 7. Show conversation behaviour (3 min)

Use the dashboard tester (text or microphone):

1. Agent greets and asks permission.
2. You: “Yes, go ahead.”
3. It delivers 2–4 short updates.
4. You: “Tell me more about the first one.”
5. It answers briefly.
6. You: “That's enough, thanks.”
7. It ends politely.

**Screenshot:** a short transcript showing the greeting, consent, updates, and
polite close.

---

## 8. Show Twilio integration (3 min) — only if enabled

In ElevenLabs:

1. **Channels → Telephony**.
2. Show the imported Twilio number and its capabilities.
3. Show the agent assignment (for inbound-capable numbers).

In Twilio Console:

4. Show **Phone Numbers → Active numbers** (mask the full number if needed).

**Screenshot:** ElevenLabs Telephony page with the number.
**Screenshot:** Twilio Active Numbers page.

If telephony is **not** enabled, say so explicitly and show the limitation
section instead. Use the fallback below.

---

## 9. Actual outbound call (optional, explicit approval required)

**Only if** the recipient consented and you approved the spend/call.

1. ElevenLabs → Channels → Telephony → your number → **Outbound call**.
2. Select **Tech Update Assistant**.
3. Enter the consented recipient number in E.164.
4. **Send Test Call**.
5. On speakerphone, demonstrate: greeting → consent → 2–4 updates → follow-up
   → polite close.
6. Show the call in **Calls History**.

If it fails, show the exact error (e.g., trial restriction, 13247, carrier
block) and explain it. Do not retry aggressively.

**Screenshot:** Calls History entry (redact numbers).

---

## 10. Fallback demo (no phone call)

If a call is not possible, demonstrate in this order:

1. **MCP connected** (`mcp list`).
2. **Tools discovered**.
3. **Agent read-back** with correct name, voice, first message.
4. **Live agent tester** conversation in the dashboard.
5. **Widget/share link** if available.
6. **Twilio import** screenshot if the number was imported.
7. **Exact limitation** (trial, region, cost, consent) stated plainly.

This is a complete, credible workshop demo without pretending a call happened.

---

## 11. Narration script (short)

> “I built this with three pieces: ElevenLabs runs the voice agent, Twilio
> provides the phone line, and MCP lets OpenCode create and verify the agent
> instead of clicking through dashboards.
>
> The agent is called Tech Update Assistant. It greets you, waits for consent,
> gives two to four short updates, answers a follow-up, and ends politely.
>
> Accuracy was a design constraint: no live news feed is connected, so the agent
> is instructed to say it cannot verify live news and to use only the labelled
> demo knowledge or a real source when one is added.
>
> Locally, the configuration and tests pass. The MCP server is connected and the
> agent is visible in my workspace. Twilio telephony is <enabled/not enabled>
> because <reason>. I’m not claiming a phone call unless we actually place one.”

---

## 12. Screenshots you must capture manually

See `screenshots/README.md` for the full list and redaction rules. At minimum:

1. OpenCode running in the project.
2. `mcp list` showing `connected`.
3. Discovered MCP tools.
4. Agent overview (name, voice, language).
5. First message field.
6. System prompt section.
7. Knowledge base doc labelled DEMO.
8. Accuracy caveat in the tester.
9. Conversation transcript.
10. ElevenLabs Telephony page (if enabled).
11. Twilio Active Numbers (if enabled).
12. Calls History (if a call was made).

---

## 13. Timing

| Section | Time |
| --- | --- |
| Structure + local checks | 3 min |
| MCP connection + tools | 4 min |
| Agent + voice + prompt | 5 min |
| Accuracy + conversation test | 5 min |
| Twilio + call or fallback | 5 min |
| Q&A | 3 min |
| **Total** | **~25 min** |
