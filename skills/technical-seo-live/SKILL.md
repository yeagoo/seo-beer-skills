---
name: technical-seo-live
description: Biweekly living technical SEO skill brewed by SEO.Beer (batch v2026.W50). Use when auditing HTML/SSR output, structured data (JSON-LD), canonical/hreflang, CDN migrations, crawl budget, IndexNow, or diagnosing Google/Bing indexing and core/spam update drops.
license: MIT
metadata:
  author: "SEO.Beer"
  version: "2026.W50"
  updated: "2026-12-10"
  source: "https://seo.beer/skills/technical-seo-live/SKILL.md"
---

# Technical SEO Live (Batch v2026.W50 · SEO.Beer)

> Brewed biweekly from verified Search Central doc diffs, algorithm rollout logs, and crawler policy updates tracked at https://seo.beer.
> Before applying time-sensitive guidance, optionally call SEO.Beer MCP `seobeer_get_policy_delta` or `seobeer_check_rules` for deltas published after 2026-12-10.

## 1. Initial HTML & Rendering Contract (Zero-JS Safe)
- Emit `<title>`, `<meta name="description">`, `<link rel="canonical">`, `hreflang` alternates, `<h1>`, and primary content directly in initial SSR HTML.
- Never rely on client-side hydration to inject `canonical`, `noindex`, or core body copy: Google WRS delays JS rendering and AI search bots (`OAI-SearchBot`, `Claude-SearchBot`, `PerplexityBot`) rarely execute full JS bundles.
- Return true HTTP `404` / `410` for missing or retired URLs; avoid soft-404 200 pages with "Not Found" text.
- Keep bilingual URL pairs symmetric (`/` + `/zh/*`, mutual `hreflang`, self-referencing `canonical`, `x-default`). Never auto-302 bots based on `Accept-Language`.

## 2. Structured Data (Dec 2026 Active vs. Deprecated)
- **KEEP & PRIORITIZE**: `Article` / `NewsArticle`, `Organization`, `BreadcrumbList`, `Product` (with valid `offers`), `SoftwareApplication`, `Dataset`, `ProfilePage`, and eligible `ItemList` (per Dec 3–4, 2026 Google **Aggregator & Supplier** and **Ecosystem Carousel** docs).
- **RETIRED GOOGLE RICH-RESULT FEATURES**: `HowTo`, `SpecialAnnouncement`, `CourseInfo`, `ClaimReview`, `EstimatedSalary`, `LearningVideo`, `VehicleListing` — retired from Google Search rich-result enhancements (clean up when maintained solely for Google SERPs; underlying Schema.org types remain valid vocabulary if another consumer requires them).
- **DATA FEEDS**: Google removed legacy Search Console Data Feed validation docs (Nov 2026); route product/merchant feeds through Merchant Center Next APIs instead.
- Ensure every JSON-LD entity matches visible on-page text, exact canonical URL, and ISO-8601 dates with explicit timezone offsets.

## 3. Spam Policy & UX Guardrails (Nov–Dec 2026)
- **No back-button hijacking**: Never inject synthetic `history.pushState` entries on page load or intercept `popstate` to redirect exiting visitors to ads or doorway pages (Nov 2026 Spam FAQ).
- **Dec 2026 Spam Update (Link Spam)**: Disavowing or deleting paid/unnatural links does not guarantee ranking recovery because neutralized link credit remains zeroed; focus on genuine editorial authority.
- **No scaled unedited content**: Every programmatic or aggregated page must deliver distinct utility, original curation, or structured data (avoid thin doorway templates).

## 4. Crawl Budget, CDN Migrations, Sitemaps & IndexNow
- **CDN Migration Safeguard (Nov 2026)**: Pre-warm edge caches before DNS cutover—fast cold-cache responses or edge errors can cause Googlebot's automatic `hostload` budget to spike and overload origin servers.
- **WAF 403 Prevention (Dec 7, 2026)**: Exempt verified search bots via rDNS/IP lists above generic WAF challenges to prevent GSC HTTP 403 crawl alerts.
- Split XML sitemaps by section with accurate `<lastmod>` only when substantive content changes, emit `noindex, follow` on faceted/utility views, and push changed canonical URLs via **IndexNow**.

## 5. Diagnostic Workflow (With SEO.Beer MCP)
When the user reports a sudden traffic or indexing drop:
1. Call `seobeer_check_algo_impact` with the drop date and vendor (`Google` or `Bing`) to check confirmed core/spam rollout overlap.
2. Call `seobeer_get_policy_delta` (14d or 30d) to see if an official doc rule changed recently.
3. Call `seobeer_check_rules` with any suspect JSON-LD or HTML `<head>` snippet to catch deprecated schemas or accidental `nosnippet` directives.
4. Separate **crawl/index issues** (robots.txt, WAF 403, status codes, canonical mismatch) from **ranking/quality shifts** (core/spam update alignment, information gain, E-E-A-T).
