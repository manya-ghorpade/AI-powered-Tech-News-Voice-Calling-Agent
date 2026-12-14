# MCP Explained (Beginner-Friendly)

## 1. What is MCP?

**Model Context Protocol (MCP)** is an open standard that lets an AI assistant
use external tools and data in a consistent way. Think of it as a **USB-C port
for AI tools**:

- The **client** (OpenCode) speaks MCP.
- The **server** (ElevenLabs) exposes tools, resources, and prompts.
- The assistant calls a tool, gets a result, and continues.

MCP does **not** make the voice call. It is the **control channel** used to
create and manage the agent.

---

## 2. The three pieces in this project

```text
OpenCode (client)  ──MCP/HTTPS──►  ElevenLabs hosted MCP server  ──►  your workspace
       │                                                                    │
       └── local files: agent_spec.json, knowledge/, opencode.jsonc         └── agent + voice
```

| Piece | Job |
| --- | --- |
| OpenCode | Reads local config, authenticates, calls tools |
| ElevenLabs MCP server | Validates calls, applies changes to your workspace |
| Your workspace | Stores the agent that Twilio will run on calls |

---

## 3. Hosted server vs. the old local package

You may find references to a local `elevenlabs-mcp` Python repository. That was
a **stdio** server you installed and ran on your own machine.

| | Hosted (this project) | Legacy local package |
| --- | --- | --- |
| Install | None | `pip`/`uv` install |
| Auth | OAuth in the browser | API key in env |
| Updates | Managed by ElevenLabs | You update it |
| Endpoint | `https://api.elevenlabs.io/v1/mcp` | local process |
| Recommendation | **Use this** | Only if a workshop explicitly requires it |

The **official current documentation** describes the hosted server as the
supported path. Unless your workshop mandates the legacy package, use hosted.

---

## 4. The configuration format (OpenCode V2)

OpenCode **V2** nests servers under `mcp.servers`. This is the format this
project uses and the installed version (v2.0.24) accepts:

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

Key points:

- `"type": "remote"` → Streamable HTTP transport.
- `"url"` must be the **official** endpoint.
- **OAuth is on by default** for remote servers. Do not add `"oauth": false`.
- Do **not** put an API key in `headers`. OAuth keeps secrets out of the file.
- Use `"disabled": true` (not `"enabled"`) if you want to keep it configured but
  offline.

Region variants (only for isolated data-residency workspaces):

| Region | URL |
| --- | --- |
| Global | `https://api.elevenlabs.io/v1/mcp` |
| EU | `https://api.eu.residency.elevenlabs.io/v1/mcp` |
| India | `https://api.in.residency.elevenlabs.io/v1/mcp` |
| Singapore | `https://api.sg.residency.elevenlabs.io/v1/mcp` |

---

## 5. What happens during OAuth

1. OpenCode asks the server for its auth metadata.
2. It registers itself (dynamic client registration or client metadata document).
3. It opens a browser to the ElevenLabs consent page.
4. You sign in, pick a workspace, and approve scopes.
5. The browser redirects to a local loopback URL.
6. OpenCode exchanges the code for tokens and stores them **outside** the project.
7. The server shows `connected`, and tools become available.

You can revoke access later from ElevenLabs account settings, and remove local
tokens with:

```powershell
& $cli mcp logout elevenlabs
```

---

## 6. Tools, resources, and prompts

- **Tools** = actions. Example: create an agent, update its prompt, list voices.
- **Resources** = readable data. Example: workspace documents.
- **Prompts** = reusable prompt templates exposed as commands.

Under Code Mode, OpenCode groups tools by server:

```text
tools.elevenlabs.create_agent(...)
tools.elevenlabs.get_agent(...)
tools.elevenlabs.list_voices(...)
```

The exact names come from the server at runtime. **Discover, don’t guess.**

---

## 7. What MCP can and cannot do here

| Can | Cannot |
| --- | --- |
| Create/update the agent | Place a phone call by itself |
| Set prompt, first message, language, voice | Bypass Twilio/India regulations |
| Attach knowledge base documents | Grant consent on behalf of a recipient |
| Read conversations and tests | Spend money without your approval |
| Generate speech samples | Guarantee live news accuracy without a source |

Telephony is Twilio’s job; MCP only configures the agent.

---

## 8. Verifying the connection (honestly)

Run:

```powershell
$cli = "$env:LOCALAPPDATA\Programs\@opencodedesktop\resources\opencode-cli.exe"
& $cli mcp list
```

States you may see:

| State | Meaning | Action |
| --- | --- | --- |
| `connected` | Tools available | Proceed |
| `needs authentication` | OAuth not done | Run `/mcps` or `mcp auth` |
| `error` | Endpoint/network problem | Check URL, proxy, VPN |
| `disabled` | Config says `disabled: true` | Remove that field |

A config file alone is **not** proof of connection. Only `connected` plus a
successful tool call is.

---

## 9. Security notes

- OAuth tokens are stored by OpenCode outside the repo.
- `.env` is for optional local scripts only and is git-ignored.
- MCP scopes limit what the assistant can touch.
- Updating an agent through MCP publishes immediately; review changes.
- Never paste tokens into chat or screenshots.

---

## 10. Further reading

- OpenCode MCP docs: https://opencode.ai/docs/mcp-servers/
- ElevenLabs MCP server docs:
  https://elevenlabs.io/docs/eleven-api/resources/mcp-server
- MCP specification: https://modelcontextprotocol.io
