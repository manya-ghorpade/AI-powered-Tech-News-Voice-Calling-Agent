# Architecture

## 1. High-level diagram

```text
┌──────────────────────────────────────────────────────────────────────────┐
│                           Your Windows machine                           │
│                                                                          │
│  ┌───────────────┐      MCP over HTTPS (OAuth)      ┌─────────────────┐  │
│  │   OpenCode    │ ───────────────────────────────► │ ElevenLabs      │  │
│  │  (MCP client) │                                  │ hosted MCP      │  │
│  │               │ ◄─────────────────────────────── │ server          │  │
│  └──────┬────────┘        tool results              └────────┬────────┘  │
│         │                                                    │           │
│         │ reads                                              │ manages   │
│         ▼                                                    ▼           │
│  ┌───────────────┐                                  ┌─────────────────┐  │
│  │ agent_spec    │                                  │ ElevenLabs      │  │
│  │ + knowledge   │                                  │ workspace       │  │
│  │ + opencode    │                                  │  • Agent        │  │
│  │   .jsonc      │                                  │  • Voice        │  │
│  └───────────────┘                                  │  • Prompt       │  │
│                                                     └────────┬────────┘  │
└──────────────────────────────────────────────────────────────┼───────────┘
                                                               │
                                          native integration   │
                                                               ▼
                                                    ┌─────────────────────┐
                                                    │      Twilio         │
                                                    │  phone number (PSTN)│
                                                    └──────────┬──────────┘
                                                               │
                                                               ▼
                                                    ┌─────────────────────┐
                                                    │  Recipient's phone  │
                                                    │  (consented)        │
                                                    └─────────────────────┘
```

## 2. Components

### 2.1 OpenCode (MCP client)

- Reads `opencode.jsonc` from the workspace.
- Connects to the remote MCP server using Streamable HTTP.
- Handles OAuth (PKCE) and stores tokens outside project files.
- Exposes ElevenLabs tools, grouped as `tools.elevenlabs.*` under Code Mode.
- Runs the local Python scripts and tests.

### 2.2 ElevenLabs hosted MCP server

- Endpoint: `https://api.elevenlabs.io/v1/mcp`.
- OAuth-scoped access to your workspace.
- Provides agent tools: create/update agents, read configurations, manage
  knowledge base, conversations, tests, phone numbers, voices, TTS.
- Creative tools (speech/image/video) also exist but are not required here.

### 2.3 ElevenLabs workspace

- Stores the **Tech Update Assistant** agent definition:
  - system prompt (accuracy + safety rules),
  - first message,
  - language,
  - selected voice,
  - knowledge base document(s),
  - LLM/TTS settings.
- Executes the conversation at call time (turn-taking, speech synthesis).

### 2.4 Twilio

- Owns the phone number and PSTN connectivity.
- The **native ElevenLabs integration** imports the number and configures the
  voice webhook automatically.
- Inbound: Twilio forwards the call to ElevenLabs, which runs the agent.
- Outbound: ElevenLabs asks Twilio to place the call; the agent speaks first.

### 2.5 Local project files

| File | Responsibility |
| --- | --- |
| `config/agent_spec.json` | Canonical agent definition used for creation/verification |
| `knowledge/sample_tech_updates.md` | Demo-safe knowledge, clearly labelled |
| `opencode.jsonc` | MCP connection only; no secrets |
| `.env` (local, ignored) | Credentials for optional scripts |
| `scripts/*.py` | Environment + config validation, Twilio read-only check |
| `tests/*.py` | Offline regression tests |

## 3. Request / data flows

### 3.1 Agent creation (setup time)

```text
OpenCode
  └─ reads config/agent_spec.json
  └─ calls tools.elevenlabs.<create/update agent>
        └─ ElevenLabs validates + stores agent
  └─ calls tools.elevenlabs.<get agent>
        └─ returns stored config
  └─ human verifies name, voice, first message
```

### 3.2 Phone call (run time)

```text
Caller/recipient ◄──PSTN──► Twilio number
                               │  (native integration)
                               ▼
                        ElevenLabs agent
                         • speaks first message
                         • waits for consent
                         • delivers 2–4 updates
                         • answers follow-ups
                         • ends politely
```

No local server is in the call path. This is why the project does not need
ngrok, a WebSocket bridge, or a Python web framework.

### 3.3 Verification flow

```text
python scripts/verify_configuration.py
  ├─ parses opencode.jsonc (JSONC)
  ├─ checks official MCP endpoint + OAuth
  ├─ checks agent_spec first message byte-for-byte
  ├─ checks knowledge file is labelled DEMO
  ├─ checks .gitignore protects .env and .venv
  ├─ scans source for credential-like strings
  └─ exits non-zero on any hard failure
```

## 4. Trust boundaries

| Boundary | Risk | Control |
| --- | --- | --- |
| OpenCode → ElevenLabs | Unauthorised workspace changes | OAuth scopes + user approval in the browser |
| Local machine → repo | Leaked credentials | `.env` ignored, placeholder-only example, secret scan |
| Agent → recipient | Misinformation, privacy harm | Prompt rules: no invented news, no secrets, consent, stop on request |
| ElevenLabs → Twilio | Unwanted spend | Number import and calls require explicit user action/approval |
| Region → India | Regulatory breach | Document Twilio India rules; do not bypass |

## 5. Why this architecture

- **Fewest moving parts:** hosted MCP + native Twilio integration.
- **Beginner-friendly:** configuration lives in files you can read.
- **Auditable:** the agent spec is version-controllable.
- **Safe:** no secrets in code, no calls without consent, honest about limits.
- **Extensible:** a live news webhook or MCP tool can be added later without
  changing the telephony layer.
