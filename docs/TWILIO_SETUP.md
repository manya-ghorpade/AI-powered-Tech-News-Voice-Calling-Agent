# Twilio Setup

Twilio provides the phone number. ElevenLabs provides the voice agent. The
**native integration** connects them; you do not need ngrok, TwiML, or a local
web server for this project.

> **Money and consent:** buying a number and placing calls cost money and affect
> real people. Do not buy, upgrade, or call without explicit approval and
> recipient consent. This project never does that automatically.

---

## 1. Create and verify a Twilio account

1. Go to https://console.twilio.com/ and sign up.
2. Verify your **email**.
3. Verify your **mobile number** (Twilio sends a code).
4. Complete any onboarding questions.
5. Open the Console dashboard and note:
   - **Account SID** (`AC...`)
   - **Auth Token** (keep secret)
   - **Trial balance / status**

Recommended: create a **restricted API Key** (Console → Account → API keys &
tokens) instead of using the account Auth Token for the ElevenLabs import.
ElevenLabs accepts an API Key SID (`SK...`) + secret, and recommends it.

> Never paste the Auth Token into chat, source, docs, or screenshots.

---

## 2. Trial vs. paid

| Capability | Trial | Paid |
| --- | --- | --- |
| Call **verified** numbers | Usually yes | Yes |
| Call arbitrary numbers | No | Yes |
| Buy a phone number | Limited/region-dependent | Yes |
| Custom caller ID | Restricted | Yes (subject to rules) |
| Remove trial message | No | Yes |

If your goal is only to demonstrate the agent, the **dashboard web test** and
the **agent tester** work without Twilio. Use those until you deliberately
approve telephony costs.

---

## 3. India-specific rules (read before dialling)

Source: Twilio **India: Voice Guidelines**
https://www.twilio.com/en-us/guidelines/in/voice (checked December 2026).

Key statements from that page:

- **Outbound calls to India can only be made from international (non-Indian)
  numbers.**
- **Voice OTP/2FA is not permitted** and may be blocked.
- **High volumes of short-duration calls** may trigger automated carrier blocks.
- **Consent is required.** Without it, TRAI treats the call as Unsolicited
  Commercial Communication (UCC), which can lead to blocking or account
  termination.
- For **outbound international caller ID**, the number must be `+E.164`.
- Emergency calling is **not** supported.

Related, independent context (verify current pages yourself):

- Twilio’s India locale does **not** offer general voice-enabled local numbers;
  you use numbers from other locales.
- Outbound calls that present an **Indian (+91) caller ID** are subject to a
  **Do Not Originate** block (since 1 August 2024) and fail with error
  **13247 “Dial: Invalid From number (caller ID)”**.
- TRAI’s 2026 amendments tighten rules for **A2P / robocalls**, including
  consent, DLT declaration, and dedicated number series for commercial calls.

### What this means for your demo

- If **you** are in India and want a call to your Indian mobile:
  - use a **non-Indian Twilio number** (e.g., a US number) as the caller ID,
  - call only a number you control or a recipient who has **explicitly
    consented**,
  - keep volume low; this is a one-off demo, not a campaign,
  - expect trial restrictions (verified numbers only) and possible carrier
    filtering.
- **Do not** try to spoof or present a +91 caller ID.
- **Do not** use this for OTP/2FA.
- If the call fails, report the exact Twilio error — do not fake success.

> The project owner is responsible for legal compliance. This is not legal
> advice.

---

## 4. Buy a phone number (only with approval)

1. Console → **Phone Numbers** → **Manage** → **Buy a number**.
2. Filter by **Voice** capability and a country you are allowed to use
   (for calling India, a non-Indian number such as US/UK is appropriate).
3. Check the monthly and per-minute price.
4. Buy only after you approve the spend.
5. The number appears under **Active numbers**.

For outbound-only demos you can instead verify a **Caller ID**:
Console → Phone Numbers → **Verified Caller IDs** → add and verify. Verified
caller IDs cannot receive inbound calls or be assigned to an agent.

---

## 5. Import the number into ElevenLabs

Dashboard path (current docs): **Channels → Telephony → + Import number → From
Twilio**.

Fill in:

| Field | Value |
| --- | --- |
| Label | e.g. `Tech Update Demo Line` |
| Phone Number | your Twilio number in E.164 |
| Twilio SID | Account SID (`AC...`) or API Key SID (`SK...`) |
| Twilio Token | Auth Token or API Key secret |

Notes:

- ElevenLabs **automatically configures** the Twilio voice webhook and detects
  whether the number supports inbound, outbound, or both.
- Purchased numbers: inbound + outbound.
- Verified caller IDs: **outbound only** (cannot be assigned to an agent).
- If the number isn’t found, confirm it is active in the same Twilio account
  and that the credentials are correct.

You can also import via API (`POST /v1/convai/phone-numbers`) but the dashboard
is simpler for a workshop.

### Verify the import

- The number appears under **Channels → Telephony** in ElevenLabs.
- Its capability badges match your Twilio setup.
- For inbound-capable numbers, assign **Tech Update Assistant**.
- Optionally ask OpenCode to list phone numbers through the MCP tools and
  confirm the entry is present.

---

## 6. Inbound webhook (advanced / reference)

The workshop brief mentions:

```text
https://api.us.elevenlabs.io/twilio/inbound_call
```

**What is current:**

- ElevenLabs lists `https://api.us.elevenlabs.io` as its **Production US** API
  server, alongside the global `https://api.elevenlabs.io` and the EU/India/
  Singapore residency servers.
- The inbound handler path used by the Twilio integration is
  `/twilio/inbound_call` (as seen in ElevenLabs’ Twilio examples).
- Therefore `https://api.us.elevenlabs.io/twilio/inbound_call` is a valid
  **US-region** inbound endpoint. The correct host depends on your workspace
  region, e.g. global `https://api.elevenlabs.io/twilio/inbound_call` or
  `https://api.in.residency.elevenlabs.io/twilio/inbound_call` for an India
  residency workspace.

**What you should actually do:**

- With the **native integration**, do **not** hand-edit the webhook. The import
  configures it automatically and keeps it consistent with your region. Manual
  edits are a common cause of “application error” on inbound calls.
- Only set a webhook manually if you are using the advanced **register call**
  pattern with your own server. In that case, validate `X-Twilio-Signature`.

If inbound calls fail, check: number imported (not just purchased), agent
assigned, paid/active subscription, correct region host, and Twilio number voice
configuration.

---

## 7. Outbound calls

Current native flow:

1. ElevenLabs → **Channels → Telephony**.
2. Find your imported number → **Outbound call**.
3. Select **Tech Update Assistant**.
4. Enter the recipient number in E.164.
5. **Send Test Call**.

The recipient’s phone rings; when answered, the agent speaks first with the
configured greeting. Calls appear in **Calls History**.

Prerequisites:

- A paid Twilio account and an active number (or verified caller ID).
- Enough ElevenLabs credits/concurrency.
- Recipient consent and compliance with local rules.
- For India: international (non-Indian) caller ID, low volume.

> Do not place a call as part of this build until the recipient has consented
> and you have explicitly approved it.

---

## 8. If a call is not possible

Perfectly acceptable outcomes for the workshop:

1. **Agent dashboard test** (text or microphone) — shows the real agent.
2. **Shareable agent widget/link** — browser-based voice demo.
3. **MCP-driven configuration + read-back** — proves the integration works.
4. **Twilio import screenshot** — proves telephony is connected.

Document the exact limitation (trial, region, cost, consent) and stop there. Do
not simulate a successful call and present it as real.

---

## 9. Verification checklist

- [ ] Twilio account verified and status known
- [ ] Number purchased or caller ID verified (with approval)
- [ ] Number imported into ElevenLabs (Channels → Telephony)
- [ ] Capabilities correct (inbound/outbound)
- [ ] Agent assigned (if inbound-capable)
- [ ] Dashboard test conversation succeeds
- [ ] Outbound test call succeeds (only with consent/approval)
- [ ] Call appears in Calls History
- [ ] India rules reviewed and followed
