# Late-2026 Algorithm Updates, GSC Telemetry & Drift Forensics

---

## 1. Late-2026 Google Update Reference Ledger

Always check `https://status.search.google.com/` before declaring an active rollout finished.

| Rollout Window | Update | Key Documented & Observed Mechanics |
|---|---|---|
| **2026-11-10 → 11-24** (13d 20h) | **November 2026 Core Update** | Longest core update of 2026. Peak ranking movement hit Nov 13–14; third-party volatility tools lagged GSC alignment until ~Nov 20. Forensics (Lily Ray, Marie Haynes, Glenn Gabe, SISTRIX) showed sharp **subdirectory/subdomain-level demotions** on templated thin content while core brand/product pages held steady. AI Overviews & AI Mode citations for demoted folders fell in parallel. |
| **2026-11-12** | **Gemini 4 Hydrogen in Search** | Global rollout strengthening multi-step reasoning and **query fan-out** across AI Mode and complex queries. |
| **Late Nov 2026** | **December 2026 Core Update Pre-Announcement** | First-ever advance notice of an upcoming Core Update focused on longer, more complex queries and personalized results (amid UK CMA transparency commitments). |
| **2026-12-08 → Rolling** | **December 2026 Spam Update** | 5th Spam Update of 2026 (dashboard estimated up to 1 week; official social noted up to 2 weeks). Targets scaled content abuse, site reputation abuse, expired domain abuse, and link spam. **Critical official rule**: Google's spam docs explicitly warn that after fixing link-spam issues, natural ranking recovery is **not guaranteed** and carries no fixed timeline. |

### Why Core Updates Move Organic Rankings and AI Citations Together
Google's Nov 24, 2026 documentation (*"Attribution and factuality in Search generative AI features"*) explicitly confirms that **AI Overviews and AI Mode are built directly on top of core Google Search indexing, ranking, and quality systems**. Never treat GEO as detached from core search quality updates.

---

## 2. Google Search Console Late-2026 Telemetry Rules

1. **Generative AI Report / Web Search Integration (June & Dec 1, 2026)**:
   - Impressions, **clicks, and average CTR** from AI Overviews and AI Mode are recorded inside Search Console (`Web` search type / Generative AI reporting, with roughly **~7 months** of backfilled history back to ~May 2026 depending on property availability—do **not** assume 16 months).
   - **Counting mechanics**: Links hidden behind an expander count an impression only *after* the user expands it; every follow-up turn inside AI Mode counts as a **new query**, so one conversation can log multiple impressions for the same URL.
   - **Wide dispersion**: Practitioner datasets show extreme variance by site and query mix (e.g., Barry Schwartz's 10+ site / 165M-impression rollup ranged from `0.09%` to `4.74%` CTR; Nati Elimelech's 250M-impression sample averaged `2.7%` AI CTR vs `7.1%` classic web; Marie Haynes' single-site sample saw mobile AI CTR `1.60%` vs desktop/overall `0.89%`, and UK/CA/DE/ES `1.20%–1.69%` vs US `0.62%`). Always segment your own GSC property by **device, country, and page folder** rather than citing industry averages.
2. **Branded vs Non-Branded API Filter (Nov 2026)**:
   - Use Search Analytics API `brandedClassification` to separate branded demand lift (often catalyzed by zero-click AI answers) from non-branded informational CTR decline.
3. **UK AI Click Parameter (`googsrc=ai-uk`, Dec 2026 Docs)**:
   - `googsrc=ai-uk` identifies clicks from Google AI features **in the United Kingdom only** (regulatory reporting scope). Never use `googsrc=ai-uk` filters to estimate global or US AI traffic.
4. **Site-Level Generative AI Opt-Out (`Settings › Search generative AI`)**:
   - When diagnosing "why a well-ranked Google page never appears in AI Overviews or AI Mode," check GSC **Settings › Search generative AI** first—domain-level exclusion can be inherited silently by child URL-prefix properties.

---

## 3. Ranking & Traffic Drop Diagnostic Procedure

Execute in order during or after an update:

1. **Confirm Rollout Window**: Avoid sweeping site-wide structural rewrites while a Core or Spam Update is still actively rolling out.
2. **Segment GSC (`28d vs prior 28d` and `7d pre-update vs 7d post-peak`)**:
   - Split by **Page folder** (`/blog/*`, `/tools/*`, `/docs/*`, `/products/*`, `/[locale]/*`)
   - Split by **Search appearance / Branded vs Non-Branded**
   - Split by **Device & Country**
3. **Isolate CTR Compression vs Position Drop**:
   - **Impressions flat/up + Average Position stable + Clicks down**: SERP layout / AI Overviews expansion compressing informational CTR (not a quality demotion → upgrade pages with interactive tools, templates, calculators, or commercial comparison intent; hand off to `geocasa-geo`).
   - **Impressions & Position dropping inside specific templated subfolders**: Folder-level quality/scaled-content demotion → apply Lane 2 pruning & information-gain upgrade (`references/launch-and-pseo-guardrails.md`).
   - **Sudden sitewide HTTP 403 / crawl drop**: CDN/WAF rule or origin rate-limit regression (`references/crawlers-waf-and-agentic.md`).

---

## 4. Live Intelligence Lookup via SEO.Beer

When network/MCP tools are enabled and the user asks about changes from the past 14–90 days:
- **MCP endpoint**: `https://seo.beer/api/mcp` (`seobeer_get_policy_delta`, `seobeer_check_algo_impact`, `seobeer_audit_robots_txt`, `seobeer_generate_robots_txt`, `seobeer_check_rules`)
- **Skills manifest**: `https://seo.beer/.well-known/agent-skills/index.json`
- **Public feeds**: `https://seo.beer/feed.xml` (EN) / `https://seo.beer/zh/feed.xml` (ZH)
