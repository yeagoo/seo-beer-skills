# Pre-Launch, pSEO Scaling & Deindexing Recovery Guardrails

Evidence base: Forensic audit of 11 deindexed/stalled sites vs. healthy control domains (`ubuntu.fan`: 9,000 clicks / 539k impressions per 28d; `debian.club`: 3,971 clicks / +153% MoM) across Google's March, August, September, November, and December 2026 Core & Spam Updates.

---

## 1. Pre-Launch & Domain Selection Risk Matrix (`[Official]` Rules vs. `[Hypothesis · n=11]` Starting Ranges)

> **Epistemic Note:** Rows marked `[Official]` reflect documented Google Search policies or protocol rules. Numerical pacing/similarity figures marked `[Hypothesis · 2026 Postmortems, n=11]` are **falsifiable starting hypotheses** derived from an 11-site postmortem sample—not official Google limits or hard pass/fail gates. Always calibrate them against your own domain's GSC `Page indexing` and query impression curves.

| Dimension | High-Risk Anti-Pattern | Recommended Standard / Starting Test Hypothesis |
|---|---|---|
| **Domain History** (`[Official]` Expired Domain Abuse) | Repurposing a domain with prior adult, gambling, pharma, phishing, streaming, or unrelated vertical history on Wayback CDX / security blacklists. | Newly registered clean `.com`/`.org`/`.dev`/`.net`/`.io`, OR uninterrupted same-topic ownership with all legacy sitemaps purged. |
| **Initial Cohort Size** (`[Hypothesis · n=11]`) | Day-1 publishing `500–5,000+` unvalidated programmatic or AI-templated URLs on an unproven zero-authority domain. | Start with a bounded test cohort (`~30–150` pages; `<= 50` on brand-new domains) and check **`~70%` GSC indexation + impressions** over 14–28d as a diagnostic checkpoint before scaling up. |
| **Language Fan-Out** (`[Hypothesis · n=11]` + `[Official]` canonicals) | Launching `5–28` unreviewed machine-translated `hreflang` locales before primary locale proves demand, or serving a bare language-picker splash page at `/`. | Validate `1–2` human-edited languages first before expanding locales; `/` serves full primary content with self-canonical or `301` redirects (`[Official]`). |
| **Template Similarity** (`[Hypothesis · n=11]`) | Cloned boilerplate across permutations (`5-gram Jaccard >= 0.35` + rising `Crawled - currently not indexed` in GSC) with no unique dataset or tool utility. | Target `Jaccard < 0.35` (`~70%+` unique body copy) as an initial lint hypothesis (`WARN`), paired with original datasets/benchmarks/calculators that add clear value beyond the #1 incumbent. |
| **Backlink Profile** (`[Official]` Link Spam Policy) | Relying on footer/`/links`/badge cross-links across your own portfolio sites, or paid link networks. | Zero sibling-network rings; earn genuine third-party links/mentions (GitHub repos, docs, niche communities, trade press). |
| **TTFB & Rendering** (`[Official]` Technical) | Dynamic SSR stalls (`> 5s`), empty JS shell (`<div id="root"></div>`), or HTTP `5xx` under crawl bursts. | SSG or Cloudflare Edge Cache Rules delivering fast HTML (target **`TTFB < 500ms`**), full primary copy & internal links in raw server HTML. |
| **Sitemap & Canonical** (`[Official]` Technical) | Broken/timed-out child sitemaps, `0`-URL sitemaps, stale subdomain sitemaps left in GSC, or `/` returning `200` while canonical points to `/en`. | Single canonical URL convention (`301` enforced); only root `sitemap.xml` / `sitemap-index.xml` submitted; every child sitemap `200 OK` `< 3s`. |

---

## 2. Programmatic SEO (pSEO) Quality & Staged Hypothesis Protocol

1. **Incumbent Diff First**: Before generating a single template, write down the top ranking incumbent (e.g., `endoflife.date`, `pkgs.org`, `caniuse.com`) and verify at least **two concrete elements of unique value** your pages compute or verify (e.g., tested migration commands, live compatibility test logs, verified regional pricing/tariffs, interactive calculators).
2. **Falsifiable Cohort Rollout (`[Hypothesis · n=11]`)**:
   - **Cohort 1**: Ship `~30–100` highest-demand entities. Submit sitemap, monitor GSC `Page indexing` for 14–28 days.
   - **Expansion Signal**: When `Indexed / Submitted` trends healthy (around `~70%+`) with growing impressions, scale Cohort 2 (`2x` size) and re-measure.
   - **Diagnostic Signal**: If `Crawled - currently not indexed` climbs past `~30%` of submitted pages, treat it as evidence that template differentiation or domain authority is not yet supporting the current batch velocity—pause expansion and upgrade template utility before publishing thousands more URLs.
3. **Subfolder Isolation Risk**: In the November 2026 Core Update (Nov 10–24), Google repeatedly demoted weak templated subdirectories (`/glossary/*`, `/tools/*`, `/fix/*`) or subdomains while leaving main product pages untouched—and AI Overviews / AI Mode citations for those folders dropped in tandem. Keep experimental programmatic hubs cleanly segmented in GSC properties so you can measure folder-level CTR and indexation independently.

---

## 3. Three-Lane Recovery Decision Tree (`0–10` Indexed Pages or `"Crawled - currently not indexed"`)

### Step 0: Collect Facts (Never Guess)
- Run `python3 <SKILL_DIR>/scripts/seo_preflight.py https://example.com --samples 5 --json` (where `<SKILL_DIR>` is the installed `seobeer-seo` folder).
- In GSC URL Inspection, test 5 representative inner URLs and record exact `coverageState`:
  - `URL is unknown to Google` / `Discovered - currently not indexed` (discovery/crawl budget/sitemap or domain-trust ceiling)
  - `Crawled - currently not indexed` (Google fetched the HTML and judged quality/uniqueness/domain trust insufficient)
- Check Cloudflare Security Events / WAF logs for `ASN 15169` (Googlebot) blocks or challenges.

### Lane 1 · Pure Technical, Sitemap, Canonical, or Timeout Failure
- **Symptoms**: Clean domain history + solid original content, but `/` canonical points elsewhere with HTTP 200, child sitemap times out, SSR TTFB `> 3–10s`, stray `noindex`, or WAF `403`.
- **Action**: Fix canonical `301`, repair/resubmit root sitemap, put public HTML behind edge cache (`TTFB < 500ms`), whitelist verified crawlers, and request inspection on 3–5 hub pages.
- **Expected Timeline**: **2–6 weeks**.

### Lane 2 · Algorithmic `"Crawled - currently not indexed"` on a Clean or Same-Topic Domain
- **Symptoms**: Googlebot fetches pages with `HTTP 200` (`SUCCESSFUL`), domain history is clean, yet indexation stalls or dropped 70–95% during a 2026 Core or Spam Update due to thin pages, premature 10+ language translation, or high template boilerplate.
- **Action**:
  1. **Targeted Pruning**: Return `410 Gone` (or `noindex` for utility pages users still visit directly) on thin, zero-impression, or unreviewed machine-translated locale pages (often 60–80% of bloated catalogs in audited postmortems).
  2. **De-Boilerplate**: Strip repeated hero/sidebar/FAQ filler so unique page body dominates (using `Jaccard < 0.35` as a diagnostic lint hypothesis alongside GSC re-crawl telemetry).
  3. **Authority Seed**: Earn 5–10 genuine external links from relevant third-party domains (remove any portfolio link-ring widgets).
- **Expected Timeline**: **1 full Core/Spam Update cycle (typically 2–4 months)**; note that if the root cause was **link spam**, Google explicitly documents that ranking recovery is **not guaranteed** even after cleanup.

### Lane 3 · Off-Topic Expired Domain or Cloned Directory Network
- **Symptoms**: Domain previously hosted adult, gambling, phishing, or unrelated content (`xemvip.com` pattern), or shares a cloned directory codebase across sibling domains.
- **Action**: **Abandon the domain.** Migrate only genuinely differentiated, rewritten assets to a fresh clean domain. **Never `301` redirect** a spam-flagged expired domain to the new domain (it transfers negative spam signals).
