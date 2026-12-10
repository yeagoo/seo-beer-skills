---
name: seobeer-seo
description: "Production technical SEO, pre-launch & programmatic SEO (pSEO) anti-deindexing guardrails, 18-crawler & Cloudflare WAF governance, Agentic Browsing readiness, and Google Core/Spam Update diagnostics powered by SEO.Beer (batch v2026.W50). Use first for technical SEO, domain selection, new site launch, pSEO scaling, 'Crawled - currently not indexed', sitemap/canonical/hreflang debugging, robots.txt or WAF 403 blocks, Core Web Vitals, Google rich-result markup cleanup, Merchant Center feeds, Core/Spam Update drops, GSC telemetry, or '技术 SEO / 网站不收录 / 老域名 / pSEO / 算法降权 / 爬虫封禁'. Pair with geocasa-geo for AI answer citability and China/Global GEO."
license: MIT
compatibility: Python 3.10+ standard library (for scripts/seo_preflight.py); optional SEO.Beer MCP / GSC tools.
metadata:
  author: "SEO.Beer"
  version: "2026.W50"
  updated: "2026-12-10"
  homepage: "https://seo.beer/skills"
  source: "https://seo.beer/skills/seobeer-seo/SKILL.md"
---

# SEOBEER SEO Skill (`seobeer-seo`)

Evidence-backed technical SEO engineering, pre-launch anti-deindexing guardrails, crawler/WAF governance, and algorithm diagnostics distilled from **SEO.Beer**'s live intelligence archive (863+ tracked official updates and empirical studies through late 2026) and real multi-site postmortems.

> **Division of labor:** `seobeer-seo` owns **crawlability, clean indexation, pre-launch/pSEO safety gates, rendering/CWV, Schema/Feed validity, WAF/Agentic readiness, and ranking-drop forensics**. When the task shifts to **winning citations inside AI answers (Google AI Overviews/AI Mode, ChatGPT, Perplexity, DeepSeek/Yuanbao/Baidu AI), Query Fan-Out, or volatility-aware citation measurement**, load `geocasa-geo`.

---

## 1. Priority Gate Model (`P0 → P1 → P2`)

Never recommend lower-priority polish while a measured **P0** gate fails. Always label checks you could not run (e.g., private GSC or WAF logs on a third-party domain) as **`Not Tested`** rather than guessing.

| Tier | Scope | Pass Criteria (`[Official]` Rules) & Starting Hypotheses (`[Hypothesis · n=11 Postmortems]`) |
|---|---|---|
| **P0 · Veto & Access Gates** | Domain history, crawler/WAF access, HTTP 200 + TTFB, SSR HTML substance, canonical/noindex integrity | **`[Official]` + Measured**: No off-topic expired-domain abuse history; `Googlebot` allowed in `robots.txt` and edge WAF (no 403/CAPTCHA); fast HTML response (target TTFB `< 500ms`, warn `> 1s`, fail `> 5s`); primary copy present in raw HTML without JS; self-referencing canonical on indexable pages; zero stray `noindex`/`none`/`nosnippet`. |
| **P1 · Architecture & Scale** | Rollout pacing, i18n discipline, template uniqueness, sitemap health, CWV, active Schema & Feeds | **`[Official]`**: Every child sitemap HTTP 200 with `> 0` URLs; `LCP <= 2.5s`, `INP <= 200ms`, `CLS <= 0.1`; markup maintained solely for retired Google rich-result features cleaned where unused. **`[Hypothesis · 2026 Postmortems, n=11]`** *(starting test ranges, not hard gates)*: start unproven domains with a small cohort (`~30–150` URLs; `<= 50` on brand-new domains) and check GSC indexation trajectory (`~70%` indexed checkpoint over 14–28d) before scaling; launch `1–2` verified locales first; investigate boilerplate if 5-gram Jaccard `>= 0.35` coincides with rising `Crawled - currently not indexed`. |
| **P2 · Enhancements & Agentic** | Lighthouse Agentic Browsing `X/N`, `Content-Signal` / AIPREF, Markdown endpoints, drift baselines | Valid accessibility tree for browser agents; explicit `robots.txt` separation of search vs training vs user-fetch bots; `/.well-known/agent-skills/index.json` where applicable; baseline snapshot recorded before major migrations or template edits. |

---

## 2. Deterministic Pre-Flight CLI (Run Before Guessing)

Before auditing a live site, approving a new domain, launching a pSEO batch, or diagnosing `"Crawled - currently not indexed"`, run the bundled zero-dependency read-only inspector (resolve `<SKILL_DIR>` to the folder containing this `SKILL.md`, e.g. `.agents/skills/seobeer-seo`, `.claude/skills/seobeer-seo`, or `~/.agents/skills/seobeer-seo`):

```bash
# 1. Domain selection gate only (TLD risk + Wayback CDX history & topic-gap check):
python3 <SKILL_DIR>/scripts/seo_preflight.py example.com --domain-only --json

# 2. Full technical & anti-bloat preflight (Wayback + latency + SSR substance + robots/meta + canonical/hreflang + sitemaps + boilerplate Jaccard + retired Google rich-result lint):
python3 <SKILL_DIR>/scripts/seo_preflight.py https://example.com --samples 5 --json
```

- Exit code `0`: no `FAIL` gates triggered (review any `WARN` items, such as elevated Jaccard similarity or retired Google rich-result feature markup, against GSC telemetry).
- Exit code `1`: one or more `FAIL` hard technical guardrails triggered (broken HTTP/canonical/sitemap, `noindex`/`none`, blocked `Googlebot`, empty non-JS HTML)—fix every `FAIL` before submitting to GSC or scaling page count.
- Exit code `2`: target URL rejected by SSRF / non-public IP safety check.
- If workspace GSC CLI tools are available, cross-check GSC `coverageState` directly alongside `seo_preflight.py`.

---

## 3. Eight Launch & pSEO Risk Guardrails (`[Official]` Policy vs. `[Hypothesis · n=11]` Starting Ranges)

Distilled from Google's documented spam policies plus a 2026 forensic sample of 11 deindexed/stalled sites vs. healthy controls (`references/launch-and-pseo-guardrails.md`). **Important epistemic boundary:** Google publishes no fixed page-count, indexation-percentage, or Jaccard cutoffs; treat numerical figures below strictly as **falsifiable starting hypotheses (`[Hypothesis · 2026 Postmortems, n=11]`)** to calibrate against each domain's own GSC `Page indexing` and impression curves, never as universal hard gates:

1. **Expired Domain Veto (`[Official]` Policy + `[Observed · 2026, n=11]`)**: Never build on an expired domain with off-topic history (adult, gambling, phishing, streaming, or unrelated verticals). Under Google's **Expired Domain Abuse** policy, repurposed domains risk site-wide demotion or single-digit indexation stalls. Reuse a historical domain *only* for the same entity/topic after verifying clean GSC Manual Actions/Security Issues and purging stale legacy sitemaps. Avoid spam-heavy cheap TLDs (`.xyz`, `.top`, `.wang`, `.icu`) for search-reliant launches.
2. **Staged Cohort Pacing (`[Hypothesis · 2026 Postmortems, n=11]`)**: Instead of day-1 publishing 500–5,000 programmatic permutations on an unproven domain, test a bounded initial cohort first (e.g., `~30–150` URLs, or `<= 50` on a brand-new domain). Use **`~70%` GSC indexation + real impressions over 14–28 days** as a diagnostic checkpoint before doubling batch size; if a trusted vertical indexes faster with low `Crawled - currently not indexed`, scale faster, whereas rising exclusions signal you should pause and improve template utility.
3. **Initial Locale Focus (`[Hypothesis · 2026 Postmortems, n=11]`)**: Avoid launching a low-authority domain with 5–28 unreviewed machine-translated `hreflang` folders at once. Start with `1–2` human-verified languages to validate demand first, then expand locales once primary pages earn stable impressions. Ensure `/` serves full primary content with a self-referencing canonical or `301` cleanly (`[Official]`—never a bare 20-word language-picker splash page).
4. **Substantive Differentiation (`[Official]` Scaled Content Policy + `[Hypothesis · Jaccard < 0.35]`)**: Name the #1 incumbent before building any tracker/directory/reference site and document what unique data or tooling your page adds. Use `5-gram Jaccard < 0.35` (`~70%+` page-specific body copy) as an initial lint signal (`WARN`, not a hard fail)—validate against actual GSC `Crawled - currently not indexed` rates rather than treating Jaccard alone as proof of thinness; never clone the same directory template across multiple domains.
5. **No Portfolio Link Rings**: Never cross-link your own sibling domains via sitewide footers, `/links`, or widget rings as a primary backlink strategy. Earn 5–10 authentic third-party references (GitHub, ecosystem docs, niche communities, trade press). Note Google's December 2026 Spam Update reminder: **link-spam demotions carry no guaranteed recovery timeline** even after links are removed.
6. **Edge Speed & True Google Telemetry**: Keep HTML TTFB `< 500ms` via SSG or Cloudflare Edge Cache Rules. Never mistake high Cloudflare request volume (often AI scrapers and bots) for Google indexing health—verify via GSC URL Inspection.
7. **Single-Hop Canonical & Clean Sitemaps**: Enforce one URL canonical form (protocol, host, trailing slash) with direct `301`s. Submit only `sitemap.xml` / `sitemap-index.xml` in GSC (never submit both index and child sitemaps separately), delete stale legacy sitemaps immediately, and ensure every child sitemap returns HTTP 200 in `<3s`.
8. **High-Scrutiny Niche Filter**: Avoid thin sites in malware-adjacent or heavily spammed niches (DLL/driver downloads, generic scraped AI tool directories) without verifiable first-party engineering authority.

---

## 4. Workflow Router & Progressive References

Load **only** the reference file matching the user's task to keep context sharp:

### Workflow A · New Domain, Site Launch, Redesign, pSEO Scaling, or `"Crawled - currently not indexed"`
1. Run `scripts/seo_preflight.py <url> --samples 5 --json`.
2. Read **`references/launch-and-pseo-guardrails.md`**.
3. Classify stuck sites into **Lane 1 (Technical/Timeout/Canonical bug → 2–6w fix)**, **Lane 2 (Algorithmic thin/bloat on clean domain → prune 60–80% thin URLs via `410`/`noindex` + 1 Core Update cycle)**, or **Lane 3 (Poisoned expired domain / clone directory → abandon domain without blind 301)**.

### Workflow B · `robots.txt`, CDN/WAF 403s, AI Crawler Governance, or Agentic Browsing
1. Read **`references/crawlers-waf-and-agentic.md`**.
2. Separate **Search/Citation bots** (`Googlebot`, `Bingbot`, `OAI-SearchBot`, `Claude-SearchBot`, `PerplexityBot`, `Baiduspider`), **Training tokens/crawlers** (`Google-Extended`, `Applebot-Extended`, `GPTBot`, `ClaudeBot`), and **User/Agent fetchers** (`Google-Agent`, `ChatGPT-User`, `Claude-User`, `Perplexity-User`).
3. Remember critical late-2026 nuances:
   - `Google-Extended` and `Applebot-Extended` are **`robots.txt` usage-declaration tokens only**—they never appear as HTTP `User-Agent` headers and cannot be matched in WAF UA rules.
   - `Google-Agent` supports official IP-list + Web Bot Auth verification; blanket CDN bot challenges or cold-cache `hostload` spikes trigger Search Console HTTP `403` alerts.
   - Report Lighthouse `AGENTIC_BROWSING` strictly as its raw `X/N` fraction (never convert to a percentage).

### Workflow C · Technical SEO, SSR/JS, Hreflang, Schema Cleanup, or Ecommerce Feeds
1. Read **`references/technical-schema-and-feeds.md`**.
2. Clean up markup maintained solely for retired Google Search rich-result features (`HowTo`, `SpecialAnnouncement`, `CourseInfo`, `ClaimReview`, `EstimatedSalary`, `LearningVideo`, `VehicleListing`—note the underlying Schema.org types remain valid vocabulary if another non-Google consumer requires them); focus Google rich-result & entity work on `Article`, `Product`, `Organization`, `BreadcrumbList`, `Dataset`, and `SoftwareApplication` (do **not** pitch generic JSON-LD as a standalone AI-citation hack—Ahrefs May 2026 controlled study of 1,885 vs 4,000 pages found no significant AIO/ChatGPT lift).
3. For ecommerce/marketplaces: migrate legacy GSC Data Feed workflows to **Merchant Center Next**, sync PDP price/stock/returns with feeds, and check Dec 2026 eligibility for **Aggregator / Supplier** features (AI Mode + AIO) and **Ecosystem Carousels** (AI Mode).
4. Audit against deceptive UX spam (`history.pushState` back-button hijacking explicitly flagged in Google's Nov 2026 Spam Policy FAQ).

### Workflow D · Algorithm Update Forensics, GSC Telemetry, or Live Policy Delta
1. Read **`references/algo-updates-and-gsc-telemetry.md`**.
2. Segment drops **by subdirectory/subdomain** first (Nov 2026 Core Update heavily demoted templated subfolders while sparing core product pages, dragging down AI citations for those same folders because AIO/AI Mode sit directly on core search ranking systems).
3. Use GSC's late-2026 telemetry accurately:
   - Generative AI clicks/CTR inside Web Search (rolled out Dec 1, 2026; ~7 months history where available, blended into Web Search totals);
   - Search Analytics API `brandedClassification` filter (Nov 2026) to separate brand vs non-brand trends;
   - `googsrc=ai-uk` URL parameter applies **only** to UK Google AI feature clicks;
   - Check GSC **Settings › Search generative AI** to ensure a property (or parent domain property) hasn't opted out of generative AI features.
4. If connected to SEO.Beer's live MCP server (`https://seo.beer/api/mcp`) or public REST endpoints, query `seobeer_get_policy_delta`, `seobeer_check_algo_impact`, or `seobeer_audit_robots_txt` for the latest biweekly changes.

---

## 5. Required Audit Output Contract

Always structure audit or diagnostic deliverables in this exact sequence:

1. **Executive Verdict**: 2–3 sentences stating pass/block status, primary bottleneck, and `P0` failure count.
2. **Measured Evidence vs Not Tested**: Separate verified HTTP/HTML/Wayback/GSC facts from items requiring owner credentials.
3. **Prioritized Fixes (`P0 → P1 → P2`)**: For every item, state:
   - **Finding & Evidence** (exact URL, HTTP status/header, `robots.txt` line, Jaccard score, or selector)
   - **Concrete Fix** (drop-in config, code diff, or pruning rule)
   - **Verification Step** (exact command or GSC check proving the fix worked)
