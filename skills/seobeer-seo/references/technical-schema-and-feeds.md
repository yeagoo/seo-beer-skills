# Technical SEO, Rendering, Schema.org Hygiene & Commerce Feeds

---

## 1. Server Rendering, Hydration & Core Web Vitals

1. **Raw HTML First**: Fetch target pages without JS (`curl -sL`). Headings (`<h1>`–`<h3>`), lead answers, pricing tables, product specs, canonical/hreflang links, and internal navigation links must exist in the initial HTML payload.
   - *Why*: While `Googlebot` renders JS via Evergreen Chromium (subject to render queue latency and JS error fragility), many AI search/user fetchers (`ChatGPT-User`, `Claude-SearchBot`, lightweight RAG fetchers) do not execute client-side bundles.
   - *Hydration Trap*: Never let client hydration overwrite server-rendered meta tags (`<title>`, `<link rel="canonical">`, `<meta name="robots">`) or replace SSR text with a loading skeleton.
2. **Core Web Vitals Thresholds (75th Percentile CrUX Field Data)**:
   - **LCP** `<= 2.5s` (preload hero image with `fetchpriority="high"`, never `loading="lazy"` on above-the-fold LCP element; keep HTML TTFB `< 500ms`).
   - **INP** `<= 200ms` (break up main-thread Hydration/third-party tag tasks `> 50ms`; yield before heavy analytics).
   - **CLS** `<= 0.1` (explicit `width`/`height` or `aspect-ratio` on every image, embed, ad slot, and webfont fallback).

---

## 2. Canonical, Hreflang & Pagination Discipline

1. **Canonical Alignment**:
   - Every indexable `200 OK` page must carry exactly one self-referencing `<link rel="canonical" href="https://..." />` matching the sitemap URL byte-for-byte (scheme, host, trailing slash).
   - Never combine `noindex` with a canonical pointing to another URL (conflicting signals).
2. **Hreflang Reciprocity Checklist**:
   - Every locale variant must list **all** live indexable translations **including itself** + `x-default`.
   - Never include `noindex`, `404`, redirecting (`301`/`302`), or untranslated fallback pages in `hreflang` clusters (look at how `geo.casa` enforces `noindex` + canonical to English when a locale translation is still in draft, omitting it from `hreflang` until published).
   - Use valid ISO 639-1 + ISO 3166-1 codes (`en`, `zh-Hans` or `zh-CN`, `ja`, `de-DE` — never `en-UK`; UK is `en-GB`).

---

## 3. Schema.org JSON-LD in Late 2026: What Works vs What Was Retired

### Empirical Scope Note
- Controlled experiment evidence (**Ahrefs, May 2026**: 1,885 pages with newly added JSON-LD vs 4,000 control pages) found **no statistically significant standalone lift** in Google AI Overviews (`-4.6%`), AI Mode, or ChatGPT citations.
- Deploy Schema for its **proven, documented purposes**: **Google Rich Results eligibility**, **Merchant/Product price & availability accuracy**, and **unambiguous entity disambiguation** (`@id`, `sameAs`).

### Retired / Restricted Google Rich-Result Features (Clean Up When Maintained Only for Google SERPs)
- **Google Search Rich-Result Features Retired (2023–2026)**: `HowTo`, `SpecialAnnouncement`, `CourseInfo`, `ClaimReview`, `EstimatedSalary`, `LearningVideo`, `VehicleListing` (Google retired these rich-result visual enhancements and Search Console reports; note the underlying Schema.org types remain valid vocabulary if another consumer explicitly requires them, so remove them only when they serve no remaining consumer).
- **Restricted in Google Search**: `FAQPage` (Google rich results restricted primarily to authoritative government/health sites; do not add to generic marketing pages expecting Google SERP accordions) and self-serving `Review` snippets on `Organization`/`LocalBusiness`.

### High-Value Active Schema Types
- **`Organization` / `WebSite`** (homepage): canonical `name`, `url`, `logo` (non-SVG format supported by Google Search such as PNG/WebP, >= 112x112), `sameAs` links to verified official profiles.
- **`Article` / `NewsArticle` / `BlogPosting`**: `headline`, `datePublished`, accurate `dateModified` (must match visible review/update date and sitemap `<lastmod>`—never bump `dateModified` on build without substantive edits), named `author` (`Person` with credentials/profile URL).
- **`Product` + `Offer` / `MerchantReturnPolicy` / `OfferShippingDetails`**: exact match with visible PDP price, currency, availability, SKU/GTIN, and Merchant Center feed.
- **`SoftwareApplication`**: `applicationCategory`, `operatingSystem`, `offers`.
- **`BreadcrumbList`** & **`Dataset`** (for original benchmark/research tables).

---

## 4. Ecommerce Feeds & Late-2026 Google Commercial Surfaces

1. **Merchant Center Next Migration**: Google removed legacy Data Feed validation rules from Search Console docs in Nov 2026. Validate and sync product feeds directly through **Merchant Center Next** (and Shopify / ChatGPT Business Hub feed integrations where applicable).
2. **Aggregator, Supplier & Ecosystem Carousel Eligibility (Dec 3–4, 2026 Docs Update)**:
   - **Aggregator & Supplier markup/features**: Google confirmed eligible implementations can surface across **both AI Mode and AI Overviews** (apply *only* to genuine marketplace/aggregator listing pages or verified supplier sites—never spoof on single-brand DTC blogs).
   - **Ecosystem Carousel**: Confirmed eligible to display inside **AI Mode** for qualifying multi-entity/marketplace experiences.
3. **Anti-Deceptive UX Spam (Nov 2026 Spam FAQ)**:
   - Audit third-party monetization/pop-up scripts to ensure zero `history.pushState` + `popstate` **back-button hijacking** or deceptive exit redirects.
