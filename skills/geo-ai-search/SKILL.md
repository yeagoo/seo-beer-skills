---
name: geo-ai-search
description: Biweekly living GEO (Generative Engine Optimization) skill brewed by SEO.Beer (batch v2026.W50). Use when optimizing content architecture, citation readiness, GSC Search generative AI measurement, and visibility in Google AI Overviews / AI Mode, ChatGPT Search, Perplexity, Claude Search, and Chinese AI search.
license: MIT
metadata:
  author: "SEO.Beer"
  version: "2026.W50"
  updated: "2026-12-10"
  source: "https://seo.beer/skills/geo-ai-search/SKILL.md"
---

# GEO & AI Search Optimization (Batch v2026.W50 · SEO.Beer)

> Grounded in verified search engine documentation tracked at https://seo.beer and cross-checked with **[GEO Casa (`geocasa-geo`)](https://geo.casa/skills/)** — zero hype, zero fabricated "AI SEO hacks".

## 1. Hard Access Prerequisites (Before Touching Copy)
1. **Index eligibility**: Google AIO / AI Mode uses `Googlebot`; ChatGPT Search uses `OAI-SearchBot` + Bing; Perplexity uses `PerplexityBot`; Claude uses `Claude-SearchBot`.
2. **Snippet & site-level eligibility**: Never emit `nosnippet` or `max-snippet:0` on citation-target pages. Note that as of **Dec 1, 2026**, site-level opt-out from Google Search generative AI lives in **Search Console › Settings › Search generative AI** (blocking `Google-Extended` only opts out of Gemini/Vertex training, not AI Overviews).
3. **Zero-JS SSR HTML**: Core answers, specs, pricing, and comparison tables must render in initial server HTML without click-to-fetch tabs.

## 2. Evidence-Backed Page Structure (No Artificial "AI Chunking")
- **Ignore artificial chunking myths**: Google explicitly advises against mechanically slicing prose into artificial micro-chunks for LLMs. Write naturally for humans with clear semantic hierarchy (`<h1>`–`<h3>`, `<table>`, `<ul>`, `<dl>`).
- **Answer-First Lead (40–80 words)**: State the direct answer, scope, constraints, and verification date (`Verified YYYY-MM-DD`) right under `<h1>`.
- **Primary Fact Tables & Query Fan-Out**: Put specs, pricing tiers, compatibility matrices, and trade-offs ("best for X / not ideal for Y") in real HTML `<table>` elements so fan-out sub-queries retrieve exact facts.
- **Multi-Surface Corroboration**: Pair core guides with YouTube videos carrying clean manual transcripts & descriptive chapters, plus accurate Merchant Center / GBP feeds for transactional or local queries.

## 3. Measurement & Myth Filters (Dec 2026)
- **GSC `Search generative AI` Filter (Dec 1, 2026)**: Use GSC's native appearance filter (backfilled to `2026-05-18`) for Google AI clicks/impressions/CTR. Do **not** trust third-party "Google AI rank position" claims—even GSC's `generativeAi` API omits query breakdowns and average position. Watch `googsrc=ai-uk` referrals where applicable.
- **`/llms.txt` Reality Check**: `/llms.txt` is an optional navigation aid for developer/coding agents; claims that it boosts search rankings or AI citations remain **unsupported** (no major search/AI platform documents using it for ranking/citation, Google states Search does not use it, and large-scale studies found no visibility lift). Never dump full article archives into `llms-full.txt`.

## 4. Chinese AI Search Ecosystem & Regulatory Guardrails
- **Ecosystem-Siloed Sources**: Tencent Yuanbao prioritizes WeChat Official Accounts/Video Channels; Doubao favors Douyin/Toutiao; Wenxin favors Baidu Baijiahao/Baike; Kimi & DeepSeek blend authoritative domestic web pages with vertical hubs. Match platform-native channels alongside `Baiduspider`-friendly SSR web pages.
- **Mandatory Compliance**: Strictly prohibit fabricated "brand seeding" or review manipulation—China's CAC April 2026 Qinglang campaign actively prosecutes black-hat GEO manipulation as **AI data poisoning (AI 数据投毒)**, and China's **Sept 1, 2025 AI Content Labeling Measures** require explicit + metadata labeling on AI-generated content.

## 5. Deep Audits & Live MCP Tools
- Install companion skill **`geocasa-geo`** (`https://geo.casa/skills/`) for the full 6-step access gate, 5-level Evidence Grading (`[Official]` → `[Disputed]`), 7 Claim Checks, and 28-day volatility-aware prompt panels.
- Call SEO.Beer MCP `seobeer_audit_robots_txt` and `seobeer_check_rules` (`topic: "geo-content"` or `"meta-robots"`) before shipping template changes.
