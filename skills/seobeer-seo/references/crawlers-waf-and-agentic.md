# Crawlers, CDN/WAF Governance & Agentic Browsing Readiness

Updated through **December 2026** (SEO.Beer Search Docs Watch & verified vendor specs).

---

## 1. Three-Tier Crawler Separation (Never Merge These in Policy)

Always separate `robots.txt` and CDN/WAF rules into three distinct operational purposes:

### Tier 1 · Search & Live Citation Indexers (`ALLOW` for Search + GEO Visibility)
Blocking any of these removes or severely degrades your site in the corresponding search / AI answer product:

| Token | Vendor | Scope & Verification |
|---|---|---|
| `Googlebot` | Google | Powers Google Web Search, **AI Overviews**, and **AI Mode**. Verify via rDNS/fDNS (`*.googlebot.com` / `*.google.com`) or official Google IP JSON lists. |
| `Bingbot` | Microsoft | Powers Bing Search, **Copilot**, and downstream Bing-backed AI search indices. Verify via rDNS or `bingbot.json`. |
| `OAI-SearchBot` | OpenAI | Dedicated **ChatGPT Search** citation crawler. OpenAI documents that opting out removes pages from ChatGPT search answer citations (independent of `GPTBot`). |
| `Claude-SearchBot` | Anthropic | Powers web search citations inside Claude. Independent of `ClaudeBot`. |
| `PerplexityBot` | Perplexity | Primary search index crawler for Perplexity cited answers. |
| `Applebot` | Apple | Powers Siri, Spotlight, and Safari search features. |
| `Baiduspider` | Baidu | Primary crawler for Baidu Search and Baidu AI Search (essential for Simplified Chinese web pages). |
| `Amazonbot` | Amazon | Powers Alexa answers and Amazon search surfaces. |

### Tier 2 · Foundation Model Pre-Training Tokens & Crawlers (Policy-Based Opt-Out)
Can be disallowed without harming Tier-1 organic rankings or live search citations:

| Token | Vendor | Critical Technical Nuance |
|---|---|---|
| `Google-Extended` | Google | **`robots.txt`-only usage token** (controls Gemini / Vertex AI training). **Has NO separate HTTP `User-Agent` string**—never write WAF UA rules for `Google-Extended`. Does *not* opt out of Google Search AI Overviews / AI Mode (those are governed by `Googlebot`, snippet tags, and GSC *Settings › Search generative AI*). |
| `Applebot-Extended` | Apple | **`robots.txt`-only usage token** for Apple Intelligence training; actual fetches arrive as `Applebot`. Never block `Applebot` in WAF if you only intend to opt out of training. |
| `GPTBot` | OpenAI | HTTP crawler for OpenAI model training; can be disallowed in `robots.txt` while keeping `OAI-SearchBot` allowed. |
| `ClaudeBot` | Anthropic | HTTP crawler for Anthropic model training; independent of `Claude-SearchBot`. |
| `Meta-ExternalAgent` | Meta | Meta AI training and product corpus crawler. |
| `CCBot` | Common Crawl | Open web crawl dataset widely consumed by third-party model trainers. |

### Tier 3 · User-Triggered & Agentic Live Fetchers (Rate-Limit & Edge-Cache, Avoid Blanket 403)
Triggered when a human user or delegated agent requests a live page, checks pricing, or reads docs:

| Token | Vendor | Governance Rule |
|---|---|---|
| `Google-Agent` | Google | User-triggered fetcher documented by Google (`google-user-triggered-fetchers`); uses `user-triggered-agents.json` IP ranges and experiments with **Web Bot Auth** (`https://agent.bot.goog`). **Generally ignores `robots.txt` rules**, and Google notes agent-readiness helps complete user tasks rather than acting as a proven AI search citation lever. |
| `ChatGPT-User` | OpenAI | Live user/Custom-GPT URL fetch; published IP ranges available from OpenAI. Often does **not** execute heavy client-side JS. |
| `Claude-User` | Anthropic | User-initiated webpage fetch in Claude. |
| `Perplexity-User` | Perplexity | Perplexity documents that user-triggered fetches generally ignore `robots.txt`; protect private routes via real authentication, never `robots.txt`. |

---

## 2. Cloudflare & CDN/WAF Pitfalls (Late-2026 Field Alerts)

1. **Blanket Bot Fight / Managed Challenge Traps**: Enabling aggressive bot challenges or CAPTCHAs without exempting verified search bots triggers Google Search Console **HTTP 403 crawl alerts** (highlighted in Google's Dec 7, 2026 GSC notification guidance). Always place verified-bot allow rules *above* generic WAF rate/bot blocks.
2. **Cloudflare `"Disallow AI Training"` vs Full AI Block**: In Seer Interactive's Dec 2026 audit of 28 publishers, 6 of 28 unintentionally blocked citation-deciding search bots alongside training bots. Use Cloudflare's training-only robots/WAF controls rather than blocking `OAI-SearchBot` or `PerplexityBot` if you want AI citations.
3. **CDN Migration Cold-Cache `hostload` Spike**: Google's Nov 2026 CDN migration guide warns that switching CDNs can initially *speed up* fast edge responses or errors, causing Googlebot's automatic `hostload` budget to ramp up and overwhelm an uncached origin. Pre-warm edge caches and monitor origin 5xx/429 rates during DNS cutovers.
4. **Private Routes Require Auth, Not `robots.txt`**: Never rely on `robots.txt` to hide staging, admin, or paid files—user-triggered agents may ignore `robots.txt`, and externally linked URLs can still be indexed without a crawl unless they send `X-Robots-Tag: noindex` or HTTP `401/403` authentication.

---

## 3. Agentic Browsing Readiness (`AGENTIC_BROWSING`)

Makes pages operable by browser agents (Gemini in Chrome, ChatGPT Browser, Claude in Chrome):

1. **Core Foundations (Survive Every Draft Standard)**:
   - **Accessibility Tree**: Every interactive control (`<button>`, `<a>`, `<input>`, `<select>`) has a programmatic accessible name, valid ARIA role, and is never trapped behind hover-only menus.
   - **Visual & Layout Stability**: `CLS <= 0.1` so agent click coordinates and DOM snapshots do not shift mid-action.
   - **SSR Primary Content**: Core facts, specs, pricing, and links exist in initial server HTML without waiting for hydration.
   - **Real `404` Status Codes**: Unknown paths (especially under `/.well-known/*` or `/llms.txt`) must return a real HTTP `404`, never a soft-200 SPA catch-all shell.
2. **Lighthouse `AGENTIC_BROWSING` Reporting Rule**:
   - Report the score strictly as its raw **`X/N` fraction** (where `N <= 6` after `N/A` and informative checks drop out). **Never convert `X/N` to a percentage.**
3. **Discovery & Draft Standards (Label Status Honestly)**:
   - **`/.well-known/agent-skills/index.json`** (Agent Skills Discovery RFC, 2026): Machine-readable skill manifest with `sha256:<hex>` digests for deterministic agent ingestion.
   - **Markdown Twins** (`/path.md` or `Accept: text/markdown` with `Vary: Accept`): High-signal convenience for coding/research agents reading docs.
   - **IETF AIPREF / `Content-Signal`** (`search=yes, ai-input=yes, ai-train=no`), **Web Bot Auth**, **UCP** (`/.well-known/ucp`), and **WebMCP** (`document.modelContext`): Always label these as **evolving draft/vendor specifications** with the verification date; treat WebMCP as an optional progressive enhancement for transactional forms (Chrome-led; WebKit opposes), never a baseline SEO requirement.
