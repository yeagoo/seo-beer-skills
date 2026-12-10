# Changelog — SEO.Beer Living SEO & GEO Skills

## v2026.W50 (2026-12-10)

**Cadence:** Biweekly · **Next Batch:** `2026.W52`

### Highlights
- Added flagship seobeer-seo full-stack SEO & pSEO anti-deindexing guardrail skill + /.well-known/agent-skills/index.json SHA-256 discovery manifest
- Absorbed Google Dec 2026 Spam Update (link-spam credit neutralization without recovery guarantee), Dec 3–4 Aggregator/Supplier & Ecosystem Carousel docs, and CDN migration hostload spike warnings
- Added GSC Dec 1, 2026 Search generative AI reporting (generativeAi filter, Settings › Search generative AI exclusion, brandedClassification, googsrc=ai-uk) & Dec 7 HTTP 403 crawl alert rule
- Expanded verified crawler matrix to 18 tokens with Google-Agent (user-triggered-agents.json + Web Bot Auth) and WAF robots.txt-only token safeguards (Google-Extended, Applebot-Extended)

### `seobeer-seo` (SEO.Beer Flagship Technical & Programmatic SEO)
- **Added**: Launched flagship seobeer-seo combining official Search policies, P0→P2 audit triage, and falsifiable pSEO cohort starting hypotheses (n=11 postmortems)
- **Added**: Added Dec 2026 Spam Update link-neutralization diagnostics, CDN migration hostload spike warnings, and Lighthouse AGENTIC_BROWSING X/N fraction rule
- **Updated**: Integrated GSC Dec 1, 2026 Search generative AI reporting, brandedClassification, and Dec 7 HTTP 403 crawl alert checks
- **Updated**: Cross-linked companion GEO Casa skill (geocasa-geo at https://geo.casa/skills/) for 5-tier evidence grading & AI citation architecture
- **Deprecated**: Flagged unthrottled day-1 500+ URL pSEO sitemap dumps and unreviewed 5+ locale AI translation fan-outs as high-risk launch anti-patterns

### `technical-seo-live` (Technical SEO Live)
- **Added**: Added Dec 3–4, 2026 Google Aggregator & Supplier guidelines and Ecosystem Carousel (ItemList) structured data checks
- **Added**: Added Nov 2026 CDN migration cold-cache Googlebot hostload spike safeguard and Dec 7 GSC HTTP 403 crawl alert check
- **Updated**: Updated Search Console Data Feed validation guidance (Merchant Center Next APIs) & Dec 2026 Spam Update link-spam notes
- **Updated**: Tightened SSR HTML-first checklist for zero-JS AI search fetchers
- **Deprecated**: Flagged cleanup for markup maintained solely for retired Google Search rich-result features (HowTo, SpecialAnnouncement, CourseInfo, ClaimReview, LearningVideo)

### `geo-ai-search` (GEO & AI Search Optimization)
- **Added**: Added GSC Dec 1, 2026 'Search generative AI' filter, Settings › Search generative AI exclusion, and googsrc=ai-uk referral tracking
- **Added**: Added China CAC April 2026 anti-data-poisoning & mandatory Sept 2025 AI content labeling compliance guardrails
- **Updated**: Synced claim-check discipline with GEO Casa (geocasa-geo): debunked artificial chunking myths while preserving clear answer-first HTML tables
- **Updated**: Clarified /llms.txt role as an agent/skill discovery map rather than a proven search citation lever
- **Deprecated**: Deprecated third-party 'Google AI rank position' vanity metrics and mass third-party brand-seeding spam

### `ai-crawlers-policy` (AI Crawlers & robots.txt Policy)
- **Added**: Added Google-Agent (user-triggered-agents.json + Web Bot Auth https://agent.bot.goog) bringing the verified matrix to 18 tokens
- **Added**: Added WAF lint rule preventing Google-Extended & Applebot-Extended from being matched as HTTP User-Agent headers + Dec 7 GSC 403 alert safeguard
- **Updated**: Verified all 18 tokens against official Google, Bing, OpenAI, Anthropic, Perplexity, Apple, Meta, Amazon, and Baidu specs
- **Updated**: Linked directly to deterministic MCP tools seobeer_audit_robots_txt and seobeer_generate_robots_txt
- **Deprecated**: Removed conflated 'block all AI bots' WAF/robots templates that accidentally blocked OAI-SearchBot & PerplexityBot

### `search-api-playbook` (LLM Search API Playbook)
- **Added**: Added Google Search Console API Dec 2026 generativeAi & brandedClassification query constraints (no query/position breakdown on generativeAi)
- **Added**: Added indirect prompt-injection fencing & domain allowlist patterns for high-stakes verticals
- **Updated**: Verified OpenAI Responses API web_search url_citation rules, Anthropic max_uses/domain filters, and Gemini Grounding renderedContent chip compliance
- **Updated**: Updated multi-provider caching & cost circuit-breaker matrix for late-2026 SDKs
- **Deprecated**: Deprecated legacy Chat Completions search-preview workarounds where Responses API web_search is supported
