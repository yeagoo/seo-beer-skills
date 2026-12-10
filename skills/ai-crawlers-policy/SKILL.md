---
name: ai-crawlers-policy
description: Biweekly living AI & Search Crawler governance skill brewed by SEO.Beer (batch v2026.W50). Use when auditing or generating robots.txt, separating search citation bots from AI training tokens, verifying Google-Agent / Web Bot Auth, or configuring Cloudflare/WAF crawler rules.
license: MIT
metadata:
  author: "SEO.Beer"
  version: "2026.W50"
  updated: "2026-12-10"
  source: "https://seo.beer/skills/ai-crawlers-policy/SKILL.md"
---

# AI Crawlers & robots.txt Policy (Batch v2026.W50 · SEO.Beer)

> Verified against 18 official vendor specs tracked continuously at https://seo.beer/crawlers.

## 1. The 3 Crawler Buckets (Never Mix Them!)
| Bucket | Verified Tokens | Impact of Blocking |
|---|---|---|
| **Search & AI Citations** | `Googlebot`, `Bingbot`, `OAI-SearchBot`, `Claude-SearchBot`, `PerplexityBot`, `Applebot`, `Amazonbot`, `Baiduspider` | Removes your site from Search / ChatGPT / Claude / Perplexity citations |
| **AI Model Training** | `GPTBot`, `ClaudeBot`, `Google-Extended`*, `GoogleOther`, `Applebot-Extended`*, `Meta-ExternalAgent` | Opts out of model training with **zero** classic search ranking loss |
| **User-Triggered & Agentic Fetch** | `Google-Agent`†, `ChatGPT-User`, `Claude-User`, `Perplexity-User`† | Live user/agent task fetches (†documented as generally ignoring `robots.txt`) |

** `Google-Extended` and `Applebot-Extended` are `robots.txt`-only control tokens—they never appear as standalone HTTP `User-Agent` headers.*

## 2. Recommended Production Policy: "Allow Search Citations, Block AI Training"
```txt
User-agent: Googlebot
Allow: /

User-agent: Bingbot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Applebot
Allow: /

# Opt out of AI foundation model training
User-agent: GPTBot
Disallow: /

User-agent: ClaudeBot
Disallow: /

User-agent: Google-Extended
Disallow: /

User-agent: Applebot-Extended
Disallow: /

User-agent: Meta-ExternalAgent
Disallow: /

User-agent: *
Allow: /
Disallow: /admin/
```

## 3. Critical Edge Cases (Dec 2026)
- **Never write WAF `User-Agent` rules for `Google-Extended` or `Applebot-Extended`**: Both are `robots.txt`-only usage tokens (Apple crawls as `Applebot`, Google crawls as `Googlebot`). Blocking `Applebot` or `Googlebot` in WAF kills search indexing.
- **`Google-Agent` & `Perplexity-User` ignore `robots.txt`**: `Google-Agent` (IPs in `user-triggered-agents.json`, experimenting with **Web Bot Auth** `https://agent.bot.goog`) and `Perplexity-User` are user-triggered fetchers that generally ignore `robots.txt` and do not drive Search citations. Gate private/paid routes with HTTP `401/403` authentication.
- **Prevent GSC HTTP 403 Crawl Alerts (Dec 7, 2026)**: Place verified-bot allow rules (validated via official rDNS/fDNS or published IP JSON lists, never raw UA strings alone) *above* CDN Bot Fight / Managed Challenge rules, and audit Cloudflare "Disallow AI Training" presets so `OAI-SearchBot` and `PerplexityBot` stay unblocked.

## 4. Executable MCP Tools
- Always call `seobeer_audit_robots_txt` when reviewing an existing `robots.txt` file.
- Always call `seobeer_generate_robots_txt` with preset `geo_citations_only`, `block_ai_training`, `allow_all`, or `strict_search_only` to emit a verified production file.
