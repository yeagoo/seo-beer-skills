---
name: search-api-playbook
description: Biweekly living LLM Search API, Grounding & Search Console telemetry playbook brewed by SEO.Beer (batch v2026.W50). Use when integrating OpenAI Web Search, Anthropic Web Search, Google Gemini Grounding, Perplexity Sonar, GSC Search Analytics API, Tavily, or Exa in AI apps and agents.
license: MIT
metadata:
  author: "SEO.Beer"
  version: "2026.W50"
  updated: "2026-12-10"
  source: "https://seo.beer/skills/search-api-playbook/SKILL.md"
---

# LLM Search API Playbook (Batch v2026.W50 · SEO.Beer)

> Practical engineering & compliance guide updated biweekly as model vendors and search platforms change tool schemas, citation rules, and pricing.

## 1. Provider Selection Matrix
| Provider / Tool | Best Use Case | Mandatory Attribution / Compliance | Key Cost / Quality Controls |
|---|---|---|---|
| **OpenAI Responses API (`web_search`)** | General web-grounded answers inside GPT workflows | Render inline clickable `url_citation` titles & links | Tune `search_context_size` (`low` / `medium` / `high`), pass `user_location` when geo-sensitive |
| **Anthropic (`web_search` server tool)** | Deep research & synthesis in Claude agents | Preserve cited text spans & source URLs | Always set `max_uses` (3–5) and `allowed_domains` / `blocked_domains` |
| **Google Gemini Grounding** | Freshness-critical queries leveraging Google Search | Must render `searchEntryPoint.renderedContent` chip + `groundingChunks` | Use dynamic retrieval threshold so non-fresh queries skip grounding cost |
| **Perplexity Sonar API** | Fast single-call search + synthesis with citations | Display returned `citations[]` array | Set `search_recency_filter` and `search_domain_filter` |
| **Tavily / Exa / Serper** | Custom RAG pipelines needing raw snippets/SERPs | Respect source robots/terms; do not mirror full copyrighted bodies | Cache by normalized query + TTL; cap `max_results` to 5–8 |

## 2. Search Console API Telemetry Nuances (Dec 2026)
- **`generativeAi` Search Appearance Filter**: Available in GSC Search Analytics API (data back to `2026-05-18`), returning clicks, impressions, and CTR for AI Overviews / AI Mode—**however, query dimensions and average position are intentionally omitted**. Guard dashboard schemas against null/unsupported dimension combinations.
- **`brandedClassification`**: Supported in late-2026 GSC API queries to segment branded vs. non-branded organic demand cleanly without brittle regex lists.

## 3. Production Guardrails & Anti-Patterns
- **Separate query routing from generation**: Only invoke paid web search when the prompt requires post-cutoff facts, live prices, docs, or recent news; cache normalized queries for 5–30 minutes.
- **Treat search snippets as untrusted input**: Fence external snippets clearly so indirect prompt injections embedded in web pages cannot trigger tool abuse.
- **Never strip mandatory attribution**: Never hide `url_citation` links or Gemini `renderedContent` chips, never run unbounded agent loops without `max_uses` / budget circuit breakers, and never use search APIs to bulk-clone publisher sites.

## 4. Staying Current
Call SEO.Beer MCP `seobeer_get_policy_delta` (filter `vendor: "OpenAI"`, `"Anthropic"`, `"Google"`, or `"Perplexity"`) or `seobeer_check_rules` (`topic: "search-api"`) whenever upgrading search SDKs.
