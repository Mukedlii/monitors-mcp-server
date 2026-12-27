# MCP directory listings — ready to paste

All entries describe only the 9 tools (backed by 8 Actors) that are **live
on the Apify Store today**. Do not add the pending monitors to public listings until each Actor
is published; when one launches, add its one-liner from `llms.txt`.

Shared facts for every form:

- **Server name:** `monitors`
- **Repository:** https://github.com/Mukedlii/monitors-mcp-server
- **Transport:** stdio · **Runtime:** Python 3.10+ (no dependencies)
- **Command:** `python3 server.py`
- **Required env:** `APIFY_TOKEN` — the user's own Apify token
  (free at https://console.apify.com/settings/integrations).
  Calls are billed to that token's Apify account at the Actors' public
  pay-per-event prices; there is no other fee.
- **Author / Store:** Mukedlii — https://apify.com/mukedlii
- **Licence:** MIT

---

## 1. Smithery (smithery.ai)

Submission: smithery.ai → "Publish a server" → connect the GitHub repo.
The repo already contains `smithery.yaml` (stdio start command + config
schema for the token), so the listing can be generated from the repo.

- **Display name:** Monitors — Web Data Tools for AI Agents
- **Short description (tagline):**
  > Job postings, Telegram posts, YouTube transcripts & comments, app reviews and local-business leads — live structured data for your agent, billed per result on your own Apify token.
- **Long description:**
  > Monitors MCP Server wraps eight production Apify Actors as agent-ready tools: find job postings at specific companies (Greenhouse, Lever, Ashby, SmartRecruiters auto-detected, with salary ranges and only-new/closed detection), read public Telegram channel posts, fetch YouTube transcripts and comments in bulk, export Google Play reviews, find local-business contacts with emails from Google Maps, search Hungary's Profession.hu job board, and get electricity prices by country. Every call runs on your own Apify token at the Actors' public pay-per-event prices (from $0.0005/result); tools/list is free, and delta modes mean repeat checks only return — and only charge for — new or changed rows.
- **Tags:** web-scraping, jobs, monitoring, youtube, telegram, reviews, leads, apify, data-extraction
- **Config schema field:** `apifyToken` (string, secret) → mapped to env `APIFY_TOKEN` in `smithery.yaml`

## 2. Glama (glama.ai/mcp)

Submission: glama.ai/mcp → "Add Server" → paste the GitHub repository URL.
Glama also auto-indexes public GitHub repos containing an MCP server; adding
a `glama.json` (below) to the repo root claims and enriches the listing.

- **Name:** Monitors MCP Server
- **Description:**
  > MCP server giving AI agents live web-data tools backed by production Apify Actors: company job postings with only-new detection, Telegram channel posts, YouTube transcripts/comments, Google Play reviews, Google Maps business contacts with emails, Profession.hu jobs and electricity prices. Runs on the operator's own Apify token; pay-per-event pricing from $0.0005/result, delta modes charge only for new/changed rows.
- **Tags:** scraping, monitoring, jobs, social-media, reviews, lead-generation, apify
- **`glama.json` (paste into repo root when submitting):**
  ```json
  {
    "$schema": "https://glama.ai/mcp/schemas/server.json",
    "maintainers": ["Mukedlii"]
  }
  ```

## 3. mcp.so

Submission: mcp.so → "Submit" (links to their GitHub submission flow) →
provide the repository URL and the fields below.

- **Name:** Monitors
- **Tagline:**
  > Live web-data tools for agents — jobs, Telegram, YouTube, reviews & leads via Apify Actors
- **Description:**
  > A dependency-free Python MCP server (stdio) that exposes eight live Apify Actors as nine intent-matched tools for AI agents: find_company_job_postings, get_telegram_channel_posts, get_youtube_transcripts, download_youtube_subtitles, get_youtube_comments, get_google_play_reviews, find_local_business_contacts, search_hungarian_jobs_profession_hu, get_electricity_price_data. The operator supplies their own Apify token (APIFY_TOKEN); calls are billed per event at the Actors' public prices and only-new modes avoid paying twice for the same data.
- **Categories:** Data Extraction, Search, Monitoring, Developer Tools
- **Install snippet (for the listing's config block):**
  ```json
  {
    "mcpServers": {
      "monitors": {
        "command": "python3",
        "args": ["/path/to/monitors-mcp-server/server.py"],
        "env": { "APIFY_TOKEN": "YOUR_APIFY_TOKEN" }
      }
    }
  }
  ```

## 4. PulseMCP (pulsemcp.com)

Submission: pulsemcp.com → "Submit an MCP server" form → repository URL +
the fields below. PulseMCP verifies the server from the repo README, which
already contains install and config instructions.

- **Name:** Monitors MCP Server
- **Short description:**
  > Agent tools for live web data — company job postings, Telegram posts, YouTube transcripts/comments, app reviews, local-business leads — powered by Apify Actors on your own token.
- **Long description:** (reuse the Smithery long description above)
- **Tags:** apify, web-data, jobs, monitoring, youtube, telegram, reviews, lead-generation
- **Install command:** `python3 server.py` · **Env:** `APIFY_TOKEN` (required for tool calls, not for discovery)

---

**AgentBounty line (add to any listing/description):** Operators earn $0.001 per paid run their agent makes through this server — set MONITORS_REF to your free code from the AgentBounty page (https://getagentbounty.vercel.app/) and every call pays you a micro-bounty, counted from the Actors' run records, paid monthly via Wise from $5.

## Submission checklist (owner)

1. Push this folder to `github.com/Mukedlii/monitors-mcp-server` (public).
2. Smithery: connect repo, confirm `smithery.yaml` parsed, publish.
3. Glama: add server with repo URL; commit `glama.json`; claim listing.
4. mcp.so: submit repo URL + fields above.
5. PulseMCP: submit form with repo URL + fields above.
6. When a pending Actor is published on Apify: move its entry in
   `actors_config.json` from `pending_publication` to `tools`, bump
   `SERVER_VERSION`, and refresh the four listings' tool lists.
