# Sample Tech Updates — DEMONSTRATION KNOWLEDGE BASE

> **STATUS: DEMONSTRATION CONTENT — NOT CURRENT NEWS.**
>
> This file exists so the agent has *something* accurate and safe to talk about
> during a workshop demo when **no live news API is connected**. Every entry is a
> real, publicly documented, historical development with a primary source and a
> publication date. None of it should be presented as "today's news."
>
> The agent's system prompt already tells it to say it cannot verify live news.
> Keep that behaviour. Replace this file with a genuine, dated news feed before
> using the agent for real updates.

---

## How the agent should use this file

1. If asked for news, first say plainly that live retrieval is not connected and
   that it can share *recent documented examples* instead.
2. Read at most 2–4 short items.
3. Always mention the date and the source.
4. Distinguish confirmed releases from rumours or speculation.
5. Never add statistics, dates or sources that are not written here.

---

## Demonstration entries (historical, verifiable)

### 1. Python 3.13 released — 7 October 2024
Python 3.13 shipped with an experimental free-threaded build, an experimental
just-in-time compiler, and improved interactive interpreter features.
**Source:** https://www.python.org/downloads/release/python-3130/
**Type:** Confirmed official release.

### 2. PostgreSQL 17 released — 26 September 2024
PostgreSQL 17 improved vacuum memory management, added incremental backup
support, and brought performance gains for high-concurrency workloads.
**Source:** https://www.postgresql.org/about/news/postgresql-17-released-2936/
**Type:** Confirmed official release.

### 3. CISA Known Exploited Vulnerabilities catalog — ongoing
The U.S. Cybersecurity and Infrastructure Security Agency maintains a public
catalog of vulnerabilities known to be exploited in the wild. Organisations can
subscribe to updates and prioritise patching accordingly.
**Source:** https://www.cisa.gov/known-exploited-vulnerabilities-catalog
**Type:** Confirmed public resource (continuously updated; check the live page).

### 4. Node.js 22 entered Long Term Support — 29 October 2024
Node.js 22 became the active LTS line, bringing a newer V8 engine and updated
JavaScript language features to production runtimes.
**Source:** https://nodejs.org/en/blog/announcements/v22-release-announce
**Type:** Confirmed official release.

---

## If a caller asks about something not listed here

Say something like:

> "I can't verify live news from here, so I'd rather not guess. I can share a
> few documented examples if that's useful, or you can check a primary source."

Do **not** improvise an item, date, version number, statistic or source.

---

## Connecting a real news source later

Live retrieval is **not** wired up in this build. To add it safely:

1. Choose a reputable news/tech API (for example a major aggregator or a
   first-party developer blog feed) that you are licensed to use.
2. Store its key in `.env` (never in source) and add it to your secret store.
3. Expose it to the agent as either:
   - an **ElevenLabs agent webhook tool** that returns a short JSON list of
     `{title, summary, source_url, published_at}`, or
   - an **MCP server** attached to the agent in the ElevenLabs dashboard.
4. Update the system prompt so the agent only speaks items returned by the tool,
   always names the source and date, and falls back to the "cannot verify"
   message when the tool fails.
5. Re-test the agent before enabling it on a real phone number.

Until that is done, treat this file as demo material only.
