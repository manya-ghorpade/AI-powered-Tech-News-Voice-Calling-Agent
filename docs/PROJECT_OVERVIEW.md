# Project Overview

## 1. Project name

**AI-Powered Tech Update Voice Calling Agent using ElevenLabs, Twilio and Model
Context Protocol (MCP).**

## 2. Objective

Build a working AI voice agent that calls a consenting recipient and delivers a
short, friendly technology briefing covering AI, programming, software
engineering, and cybersecurity — then answers a few follow-up questions and ends
the call politely.

The agent must be **real**: created and stored in the ElevenLabs workspace, not
simulated in Python. MCP is the control plane that lets OpenCode create and
configure that agent.

## 3. Problem statement

Technology moves quickly, but most people do not have time to read several
newsletters or follow dozens of feeds. A short, conversational phone briefing —
available on demand — makes staying informed easier and more accessible,
including for people who prefer audio over text.

At the same time, an AI agent that talks about "news" must not hallucinate
announcements, dates, statistics, or security warnings. This project therefore
treats **accuracy and consent as first-class requirements**, not afterthoughts.

## 4. Goals

1. Create a real ElevenLabs agent named **Tech Update Assistant**.
2. Give it a natural, warm **female English voice**.
3. Start with the exact configured greeting and wait for consent.
4. Deliver **2–4** short, jargon-free updates.
5. Handle simple follow-ups and end politely.
6. Connect a **Twilio** phone number for real calls.
7. Use **MCP** from OpenCode to manage the agent.
8. Be honest about what is verified, what needs account access, and what is
   blocked by regional rules.

## 5. Non-goals

- Building a Python replacement for the ElevenLabs agent runtime.
- Scraping or republishing news without a licence.
- Circumventing Twilio, TRAI, or telecom restrictions.
- Calling anyone without explicit consent.
- Spending money (numbers, credits) without approval.

## 6. Technology stack

| Layer | Technology | Role |
| --- | --- | --- |
| Voice agent | ElevenLabs Agents | LLM, TTS, turn-taking, prompt, voice |
| Telephony | Twilio | Phone number, PSTN connectivity, call delivery |
| Control plane | MCP (hosted) | Lets OpenCode read/write the ElevenLabs workspace |
| MCP client | OpenCode v2 | Runs this project, authenticates MCP, exposes tools |
| Local tooling | Python 3.10+ | Environment checks, config validation, tests |
| Version control | Git | Local history; `.env` and `.venv` excluded |

Deliberately **not** included: Flask/FastAPI servers, ngrok tunnels, custom
WebSocket audio bridges, LangChain, or extra agent frameworks. The official
native ElevenLabs↔Twilio integration removes the need for them.

## 7. What is produced

| Artifact | Where | Notes |
| --- | --- | --- |
| Agent configuration (source of truth) | `config/agent_spec.json` | Name, prompt, first message, voice criteria |
| MCP server config | `opencode.jsonc` | Official hosted endpoint, OAuth |
| Demo knowledge base | `knowledge/sample_tech_updates.md` | Clearly labelled, not live news |
| Environment checker | `scripts/check_environment.py` | Python, packages, OpenCode, env presence |
| Config verifier | `scripts/verify_configuration.py` | Offline validation, secret scan |
| Twilio checker | `scripts/check_twilio.py` | Read-only account/number status |
| Tests | `tests/test_configuration.py` | Offline, repeatable |
| Documentation | `docs/` | Setup, architecture, demo, limitations |

## 8. What success looks like

**Technical success (achievable locally):**

- Project structure valid.
- MCP server configured against the official endpoint.
- Configuration and secret-handling tests pass.
- Agent specification matches the brief exactly.

**External success (requires your account):**

- ElevenLabs OAuth completed.
- Agent exists in the workspace with the correct voice and first message.
- Twilio number imported and shown in ElevenLabs.
- A test call connected to the agent (only with consent and approval).

The final report distinguishes these clearly. A local test pass is never
presented as proof of a live call.

## 9. Why MCP matters here

Without MCP you would click through the ElevenLabs dashboard or write REST calls
by hand. With MCP, OpenCode can:

- discover the tools ElevenLabs exposes,
- create the agent from a structured spec,
- read the agent back to verify its settings,
- update the prompt, first message, and voice,
- inspect conversations and tests.

That makes the setup **repeatable, reviewable, and scriptable** rather than a
one-off manual configuration. See `MCP_EXPLANATION.md`.
