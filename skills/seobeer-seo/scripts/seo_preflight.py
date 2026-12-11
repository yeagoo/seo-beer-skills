#!/usr/bin/env python3
"""Read-only technical SEO & launch guardrail preflight inspector for `seobeer-seo`.

Checks:
  1. Domain & TLD risk + Wayback Machine CDX snapshot history
  2. Root HTTP status, TTFB, raw SSR HTML substance, H1, canonical, robots/snippet directives
  3. Hreflang locale count & self/x-default hygiene
  4. robots.txt search vs training vs agent crawler policy matrix
  5. XML sitemap / sitemap-index & child sitemap health
  6. Inner-page SSR substance, 5-gram Jaccard boilerplate similarity, and markup for retired Google rich-result features

Zero third-party dependencies (Python 3.10+ stdlib only). Rejects private/loopback/internal targets (SSRF-safe).
"""
from __future__ import annotations

import argparse
import codecs
import html.parser
import http.client
import ipaddress
import json
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from typing import Any

MAX_BYTES = 2 * 1024 * 1024
MAX_HOPS = 5
DEFAULT_UA = "SEOBeer-Preflight/2026.W50 (+https://seo.beer/skills)"
SPAM_HEAVY_TLDS = {"xyz", "top", "wang", "icu", "buzz", "loan", "click", "gq", "cf", "tk", "ml", "ga", "work", "zip", "mov"}
RETIRED_GOOGLE_RICH_RESULT_TYPES = {"HowTo", "SpecialAnnouncement", "CourseInfo", "ClaimReview", "EstimatedSalary", "LearningVideo", "VehicleListing"}

SEARCH_CRAWLERS = ("Googlebot", "Bingbot", "OAI-SearchBot", "Claude-SearchBot", "PerplexityBot", "Baiduspider")
TRAINING_TOKENS = ("Google-Extended", "Applebot-Extended", "GPTBot", "ClaudeBot", "CCBot")
AGENT_FETCHERS = ("Google-Agent", "ChatGPT-User", "Claude-User", "Perplexity-User")


class UnsafeTargetError(ValueError):
    """Raised when a URL resolves to a private, loopback, link-local, or non-HTTP(S) address."""


def _validate_public_ip(addr_str: str, host: str) -> None:
    ip = ipaddress.ip_address(addr_str)
    check_ip = ip.ipv4_mapped if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None else ip
    if (
        not check_ip.is_global
        or check_ip.is_private
        or check_ip.is_loopback
        or check_ip.is_link_local
        or check_ip.is_multicast
        or check_ip.is_reserved
        or check_ip.is_unspecified
    ):
        raise UnsafeTargetError(f"Refusing non-public/non-global IP {ip} for host {host}")


def _connect_verified_public_socket(host: str, port: int, timeout: float | None) -> socket.socket:
    if not host or host.lower() in ("localhost", "localhost.localdomain") or host.endswith(".local") or host.endswith(".internal"):
        raise UnsafeTargetError(f"Refusing internal hostname: {host}")
    try:
        infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM, proto=socket.IPPROTO_TCP)
    except socket.gaierror as exc:
        raise OSError(f"DNS resolution failed for {host}: {exc}") from exc
    if not infos:
        raise OSError(f"No DNS records returned for {host}")
    for info in infos:
        _validate_public_ip(info[4][0], host)
    ordered = sorted(infos, key=lambda item: 0 if item[0] == socket.AF_INET else 1)
    eff_timeout = timeout or 18.0
    per_ip_timeout = min(eff_timeout, 7.0) if len(ordered) > 1 else eff_timeout
    last_err: Exception | None = None
    for idx, (family, socktype, proto, _canon, sockaddr) in enumerate(ordered):
        sock: socket.socket | None = None
        try:
            sock = socket.socket(family, socktype, proto)
            sock.settimeout(eff_timeout if idx == len(ordered) - 1 else per_ip_timeout)
            sock.connect(sockaddr)
            sock.settimeout(eff_timeout)
            return sock
        except Exception as exc:
            last_err = exc
            if sock is not None:
                try:
                    sock.close()
                except Exception:
                    pass
    assert last_err is not None
    raise last_err


def assert_public_http_url(raw_url: str) -> urllib.parse.SplitResult:
    parsed = urllib.parse.urlsplit(raw_url)
    if parsed.scheme not in ("http", "https"):
        raise UnsafeTargetError(f"Unsupported URL scheme: {parsed.scheme!r}")
    host = parsed.hostname
    if not host:
        raise UnsafeTargetError(f"Missing hostname in URL: {raw_url!r}")
    if host.lower() in ("localhost", "localhost.localdomain") or host.endswith(".local") or host.endswith(".internal"):
        raise UnsafeTargetError(f"Refusing internal hostname: {host}")
    try:
        ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        _validate_public_ip(host, host)
    return parsed


class _PinnedHTTPConnection(http.client.HTTPConnection):
    def connect(self) -> None:
        self.sock = _connect_verified_public_socket(self.host, self.port, self.timeout)


class _PinnedHTTPSConnection(http.client.HTTPSConnection):
    def connect(self) -> None:
        raw_sock = _connect_verified_public_socket(self.host, self.port, self.timeout)
        try:
            self.sock = self._context.wrap_socket(raw_sock, server_hostname=self.host)
        except BaseException:
            raw_sock.close()
            raise


class _PinnedHTTPHandler(urllib.request.HTTPHandler):
    def http_open(self, req):
        return self.do_open(_PinnedHTTPConnection, req)


class _PinnedHTTPSHandler(urllib.request.HTTPSHandler):
    def https_open(self, req):
        return self.do_open(_PinnedHTTPSConnection, req, context=self._context)


class _SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    def __init__(self, chain: list[str]) -> None:
        super().__init__()
        self._chain = chain

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        hop = len(self._chain)
        if hop > MAX_HOPS:
            raise urllib.error.HTTPError(newurl, code, "Too many redirects", headers, fp)
        resolved = urllib.parse.urljoin(req.full_url, newurl)
        assert_public_http_url(resolved)
        self._chain.append(resolved)
        return super().redirect_request(req, fp, code, msg, headers, resolved)


def _collect_headers(msg) -> dict[str, str]:
    if not msg:
        return {}
    out: dict[str, str] = {}
    for key in {k.lower() for k in msg.keys()}:
        vals = [v.strip() for v in (msg.get_all(key) or []) if v is not None]
        if vals:
            out[key] = " ; ".join(vals) if key == "x-robots-tag" else ", ".join(vals)
    return out


def extract_applicable_x_robots(raw_x_robots: str, target_bots: tuple[str, ...] = ("googlebot", "bingbot")) -> list[str]:
    """Parse combined X-Robots-Tag values, ignoring rules scoped exclusively to unrelated user-agents
    while preserving target-bot rules in comma-combined headers (e.g. 'otherbot: index, googlebot: noindex')."""
    applicable: list[str] = []
    prefix_re = re.compile(r"^([a-z0-9_-]+)\s*:\s*(.+)$", re.I)
    directive_prefixes = ("max-snippet", "max-image-preview", "max-video-preview", "unavailable_after")
    for chunk in raw_x_robots.split(";"):
        current_bot: str | None = None
        for raw_seg in chunk.split(","):
            seg = raw_seg.strip()
            if not seg:
                continue
            m = prefix_re.match(seg)
            if m:
                prefix = m.group(1).lower()
                rest = m.group(2).strip().lower()
                if prefix in directive_prefixes:
                    if current_bot is None or current_bot in target_bots:
                        applicable.append(f"{prefix}:{rest}")
                else:
                    current_bot = prefix
                    if current_bot in target_bots:
                        applicable.append(rest)
            else:
                if current_bot is None or current_bot in target_bots:
                    applicable.append(seg.lower())
    return applicable


@dataclass
class FetchResult:
    requested_url: str
    final_url: str
    status: int
    ttfb_ms: int
    headers: dict[str, str]
    body: str
    redirect_chain: list[str] = field(default_factory=list)
    error: str | None = None


def safe_fetch(url: str, timeout: float = 18.0, user_agent: str = DEFAULT_UA) -> FetchResult:
    assert_public_http_url(url)
    last_exc: Exception | None = None
    for attempt in range(2):
        t0 = time.monotonic()
        chain: list[str] = [url]
        try:
            ctx = ssl.create_default_context()
            opener = urllib.request.build_opener(
                urllib.request.ProxyHandler({}),
                _SafeRedirectHandler(chain),
                _PinnedHTTPHandler(),
                _PinnedHTTPSHandler(context=ctx),
            )
            req = urllib.request.Request(
                url,
                headers={
                    "User-Agent": user_agent,
                    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                    "Connection": "close",
                },
            )
            with opener.open(req, timeout=timeout) as resp:
                ttfb_ms = int((time.monotonic() - t0) * 1000)
                raw = resp.read(MAX_BYTES + 1)[:MAX_BYTES]
                hdrs = _collect_headers(resp.headers)
                raw_cs = resp.headers.get_content_charset() or "utf-8"
                try:
                    codecs.lookup(raw_cs)
                    charset = raw_cs
                except LookupError:
                    charset = "utf-8"
                text = raw.decode(charset, errors="replace")
                if resp.geturl() and chain[-1] != resp.geturl():
                    chain.append(resp.geturl())
                return FetchResult(url, resp.geturl(), resp.status, ttfb_ms, hdrs, text, chain)
        except UnsafeTargetError:
            raise
        except urllib.error.HTTPError as exc:
            ttfb_ms = int((time.monotonic() - t0) * 1000)
            hdrs = _collect_headers(exc.headers)
            body = ""
            try:
                body = exc.read(65536).decode("utf-8", errors="replace")
            except Exception:
                pass
            return FetchResult(url, exc.geturl() or chain[-1], exc.code, ttfb_ms, hdrs, body, chain, f"HTTP {exc.code}")
        except urllib.error.URLError as exc:
            if isinstance(exc.reason, UnsafeTargetError):
                raise exc.reason from exc
            last_exc = exc
            if attempt == 0 and isinstance(exc.reason, (TimeoutError, socket.timeout)):
                continue
            ttfb_ms = int((time.monotonic() - t0) * 1000)
            return FetchResult(url, url, 0, ttfb_ms, {}, "", [url], str(exc))
        except (TimeoutError, socket.timeout) as exc:
            last_exc = exc
            if attempt == 0:
                continue
            ttfb_ms = int((time.monotonic() - t0) * 1000)
            return FetchResult(url, url, 0, ttfb_ms, {}, "", [url], str(exc))
        except Exception as exc:
            ttfb_ms = int((time.monotonic() - t0) * 1000)
            return FetchResult(url, url, 0, ttfb_ms, {}, "", [url], str(exc))
    return FetchResult(url, url, 0, 0, {}, "", [url], str(last_exc or "fetch failed"))


class _HTMLInspector(html.parser.HTMLParser):
    SKIP_TAGS = {"script", "style", "noscript", "svg", "template"}
    BOILERPLATE_TAGS = {"nav", "footer", "aside"}

    def __init__(self) -> None:
        super().__init__()
        self.title = ""
        self._in_title = False
        self.h1s: list[str] = []
        self._in_h1 = False
        self._h1_buf: list[str] = []
        self.metas: list[dict[str, str]] = []
        self.links: list[dict[str, str]] = []
        self.anchors: list[str] = []
        self.jsonld_blocks: list[str] = []
        self._in_jsonld = False
        self._jsonld_buf: list[str] = []
        self.has_data_nosnippet = False
        self._skip_depth = 0
        self._boiler_depth = 0
        self.main_chunks: list[str] = []
        self.all_chunks: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        ad = {k.lower(): (v or "") for k, v in attrs}
        if "data-nosnippet" in ad:
            self.has_data_nosnippet = True
        if t == "title":
            self._in_title = True
        elif t == "h1":
            self._in_h1 = True
            self._h1_buf = []
        elif t == "meta":
            self.metas.append(ad)
        elif t == "link":
            self.links.append(ad)
        elif t == "a" and ad.get("href"):
            self.anchors.append(ad["href"])
        elif t == "script" and "ld+json" in ad.get("type", "").lower():
            self._in_jsonld = True
            self._jsonld_buf = []
        if t in self.SKIP_TAGS:
            self._skip_depth += 1
        if t in self.BOILERPLATE_TAGS:
            self._boiler_depth += 1

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "title":
            self._in_title = False
        elif t == "h1" and self._in_h1:
            self._in_h1 = False
            txt = " ".join("".join(self._h1_buf).split())
            if txt:
                self.h1s.append(txt)
        elif t == "script" and self._in_jsonld:
            self._in_jsonld = False
            raw = "".join(self._jsonld_buf).strip()
            if raw:
                self.jsonld_blocks.append(raw)
        if t in self.SKIP_TAGS and self._skip_depth > 0:
            self._skip_depth -= 1
        if t in self.BOILERPLATE_TAGS and self._boiler_depth > 0:
            self._boiler_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._in_jsonld:
            self._jsonld_buf.append(data)
            return
        if self._in_title:
            self.title += data
        if self._in_h1:
            self._h1_buf.append(data)
        if self._skip_depth == 0:
            s = " ".join(data.split())
            if s:
                self.all_chunks.append(s)
                if self._boiler_depth == 0:
                    self.main_chunks.append(s)


def count_substance_units(text: str) -> tuple[int, int]:
    """Return (latin_words, cjk_chars) and treat 2 CJK chars ~= 1 word equivalent."""
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
    latin = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9_-]*", text))
    return latin + (cjk // 2), cjk


def shingle_tokens(text: str, k: int = 5) -> set[str]:
    tokens = re.findall(r"[A-Za-z0-9]{2,}|[\u4e00-\u9fff]{2}", text.lower())
    if len(tokens) < k:
        return set(tokens)
    return {" ".join(tokens[i : i + k]) for i in range(len(tokens) - k + 1)}


def check_wayback(domain: str) -> dict[str, Any]:
    q = urllib.parse.urlencode(
        {"url": domain, "output": "json", "fl": "timestamp,statuscode,original", "collapse": "timestamp:6", "limit": "200"}
    )
    cdx_url = f"https://web.archive.org/cdx/search/cdx?{q}"
    res = safe_fetch(cdx_url, timeout=8.0)
    if res.status != 200 or not res.body.strip():
        return {"reachable": False, "snapshots": 0, "error": res.error or f"HTTP {res.status}"}
    try:
        rows = json.loads(res.body)
    except Exception as exc:
        return {"reachable": False, "snapshots": 0, "error": str(exc)}
    if len(rows) <= 1:
        return {"reachable": True, "snapshots": 0, "years": [], "max_year_gap": 0}
    years = sorted({int(r[0][:4]) for r in rows[1:] if r and len(r[0]) >= 4 and r[0][:4].isdigit()})
    gaps = [years[i + 1] - years[i] for i in range(len(years) - 1)]
    return {
        "reachable": True,
        "snapshots": len(rows) - 1,
        "first_year": years[0] if years else None,
        "last_year": years[-1] if years else None,
        "years": years,
        "max_year_gap": max(gaps) if gaps else 0,
    }


_UNRESERVED_ASCII = frozenset(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~")
_PCT_RE = re.compile(r"%([0-9A-Fa-f]{2})")


def _normalize_robots_uri(value: str) -> str:
    """RFC 9309 §2.2.2 normalization: decode unreserved ASCII %XX, uppercase other %XX, percent-encode raw UTF-8 >0x7F."""
    def _repl(m: re.Match[str]) -> str:
        b = int(m.group(1), 16)
        return chr(b) if b in _UNRESERVED_ASCII else f"%{m.group(1).upper()}"

    step1 = _PCT_RE.sub(_repl, value)
    out: list[str] = []
    for ch in step1:
        if ord(ch) > 0x7F:
            for b in ch.encode("utf-8"):
                out.append(f"%{b:02X}")
        else:
            out.append(ch)
    return "".join(out)


def _compile_robots_pattern(pattern: str) -> re.Pattern[str]:
    norm = _normalize_robots_uri(pattern)
    anchored = norm.endswith("$")
    core = norm[:-1] if anchored else norm
    regex = "^" + ".*".join(re.escape(seg) for seg in core.split("*"))
    if anchored:
        regex += "$"
    return re.compile(regex)


def _normalize_ua_product_token(raw_ua: str) -> str:
    """Normalize a robots.txt User-agent value: strip version '/...', treat pure '*' as wildcard, strip trailing '*' on named tokens (e.g. 'Googlebot*' -> 'googlebot')."""
    base = raw_ua.split("/", 1)[0].strip().lower()
    if not base:
        return ""
    if base.strip("*") == "":
        return "*"
    return base.rstrip("*").strip()


def _select_robots_rules_for_token(
    groups: list[tuple[list[str], list[tuple[str, str]]]],
    token: str,
) -> tuple[list[tuple[str, str]], bool]:
    """RFC 9309 §2.2.1 + Google user-agent precedence: longest matching non-wildcard UA token wins; merge equal-specificity groups."""
    tl = token.lower()
    best_spec = 0
    matched_rules: list[tuple[str, str]] = []
    for agents, rules in groups:
        grp_spec = 0
        for raw_ua in agents:
            ua = _normalize_ua_product_token(raw_ua)
            if not ua or ua == "*":
                continue
            # RFC 9309 + Google spec: case-insensitive prefix match, with trailing '*' on product token ignored ('Googlebot*' == 'Googlebot').
            if ua == tl or tl.startswith(ua):
                grp_spec = max(grp_spec, len(ua))
        if grp_spec > best_spec:
            best_spec = grp_spec
            matched_rules = list(rules)
        elif grp_spec > 0 and grp_spec == best_spec:
            matched_rules.extend(rules)
    if best_spec > 0:
        return matched_rules, True
    wildcard_rules = [r for agents, rules in groups if any(_normalize_ua_product_token(a) == "*" for a in agents) for r in rules]
    return wildcard_rules, False


def evaluate_robots_txt(robots_body: str, tokens: tuple[str, ...], target_path: str = "/") -> dict[str, str]:
    groups: list[tuple[list[str], list[tuple[str, str]]]] = []
    cur_agents: list[str] = []
    cur_rules: list[tuple[str, str]] = []
    seen_rule = False
    for raw_line in robots_body.lstrip("\ufeff").splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        k, v = [x.strip() for x in line.split(":", 1)]
        kl = k.lower()
        if kl == "user-agent":
            if seen_rule and cur_agents:
                groups.append((cur_agents, cur_rules))
                cur_agents, cur_rules, seen_rule = [], [], False
            cur_agents.append(v.lower())
        elif kl in ("allow", "disallow"):
            seen_rule = True
            cur_rules.append((kl, v))
    if cur_agents:
        groups.append((cur_agents, cur_rules))

    norm_target = _normalize_robots_uri(target_path)

    def verdict_for(token: str) -> str:
        active_rules, is_specific = _select_robots_rules_for_token(groups, token)
        best_len = -1
        best_kind = "allow"
        for kind, pattern in active_rules:
            if pattern == "":
                continue
            norm_pat = _normalize_robots_uri(pattern)
            if _compile_robots_pattern(norm_pat).match(norm_target):
                plen = len(norm_pat)
                if plen > best_len or (plen == best_len and kind == "allow"):
                    best_len = plen
                    best_kind = kind
        return "blocked" if best_kind == "disallow" and best_len >= 0 else ("explicit_group" if is_specific else "allowed_default")

    return {t: verdict_for(t) for t in tokens}


def parse_sitemap_xml(xml_text: str) -> tuple[str, list[str]]:
    cleaned = xml_text.strip()
    if re.search(r"<!(?:DOCTYPE|ENTITY)\b", cleaned, re.I):
        return "unsafe_xml_dtd", []
    try:
        root = ET.fromstring(cleaned)
    except ET.ParseError:
        return "invalid", []
    tag = root.tag.split("}")[-1].lower()
    locs = [el.text.strip() for el in root.findall(".//{*}loc") if el.text and el.text.strip()]
    if tag == "sitemapindex":
        return "index", locs
    if tag == "urlset":
        return "urlset", locs
    return "unknown", locs


def _safe_fetch_discovered(raw_url: str, base_url: str, timeout: float = 10.0) -> FetchResult:
    """Resolve and fetch a URL discovered inside remote robots.txt, XML sitemap, or HTML links without crashing the whole preflight on malformed/non-HTTP/private values."""
    resolved = urllib.parse.urljoin(base_url, raw_url.strip())
    try:
        return safe_fetch(resolved, timeout=timeout)
    except UnsafeTargetError as exc:
        return FetchResult(resolved, resolved, 0, 0, {}, "", [], f"unsafe_or_invalid_url: {exc}")


@dataclass
class CheckFinding:
    gate: str
    severity: str  # PASS | WARN | FAIL
    message: str
    evidence: dict[str, Any] = field(default_factory=dict)


def normalize_target(raw: str) -> tuple[str, str]:
    s = raw.strip()
    if not re.match(r"^https?://", s, re.I):
        s = f"https://{s}"
    parsed = urllib.parse.urlsplit(s)
    domain = (parsed.hostname or "").lower()
    base = f"{parsed.scheme}://{parsed.netloc}{parsed.path or '/'}"
    return domain, base


def extract_jsonld_types(blocks: list[str]) -> list[str]:
    found: list[str] = []
    for raw in blocks:
        try:
            doc = json.loads(raw)
        except Exception:
            continue
        stack = [doc]
        while stack:
            cur = stack.pop()
            if isinstance(cur, dict):
                t = cur.get("@type")
                if isinstance(t, str):
                    found.append(t)
                elif isinstance(t, list):
                    found.extend(str(x) for x in t)
                stack.extend(cur.values())
            elif isinstance(cur, list):
                stack.extend(cur)
    return found


def run_preflight(target: str, domain_only: bool = False, samples: int = 5) -> dict[str, Any]:
    domain, root_url = normalize_target(target)
    findings: list[CheckFinding] = []
    tld = domain.rsplit(".", 1)[-1] if "." in domain else ""

    if tld in SPAM_HEAVY_TLDS:
        findings.append(CheckFinding("domain_tld", "WARN", f"TLD '.{tld}' sits in a high-spam-scrutiny bucket; prefer clean .com/.org/.dev/.net/.io for search-reliant launches.", {"tld": tld}))
    else:
        findings.append(CheckFinding("domain_tld", "PASS", f"Domain '{domain}' uses standard TLD '.{tld}'.", {"tld": tld}))

    wb = check_wayback(domain)
    if not wb.get("reachable"):
        findings.append(CheckFinding("wayback_history", "WARN", f"Wayback CDX check inconclusive ({wb.get('error')}); verify archive.org manually before domain purchase.", wb))
    elif wb.get("snapshots", 0) == 0:
        findings.append(CheckFinding("wayback_history", "PASS", "No prior Wayback snapshots found (clean greenfield domain signal).", wb))
    elif wb.get("max_year_gap", 0) >= 2:
        findings.append(CheckFinding("wayback_history", "WARN", f"Historical domain has {wb['snapshots']} Wayback snapshots ({wb['first_year']}–{wb['last_year']}) with a {wb['max_year_gap']}-year gap. Manually confirm 100% same-topic continuity and zero legacy spam.", wb))
    else:
        findings.append(CheckFinding("wayback_history", "PASS", f"Continuous Wayback history ({wb['first_year']}–{wb['last_year']}, {wb['snapshots']} monthly buckets); confirm topic continuity if repurposing.", wb))

    if domain_only:
        fails = sum(1 for f in findings if f.severity == "FAIL")
        warns = sum(1 for f in findings if f.severity == "WARN")
        return {"domain": domain, "mode": "domain-only", "passed": fails == 0, "fail_count": fails, "warn_count": warns, "findings": [asdict(f) for f in findings]}

    # 2. Root fetch & HTML inspection
    root_res = safe_fetch(root_url)
    if root_res.status != 200:
        findings.append(CheckFinding("root_http", "FAIL", f"Root URL returned HTTP {root_res.status} ({root_res.error or 'non-200'}).", {"url": root_url, "final_url": root_res.final_url, "status": root_res.status}))
        fails = sum(1 for f in findings if f.severity == "FAIL")
        warns = sum(1 for f in findings if f.severity == "WARN")
        return {"domain": domain, "url": root_url, "passed": False, "fail_count": fails, "warn_count": warns, "findings": [asdict(f) for f in findings]}

    if root_res.ttfb_ms > 5000:
        findings.append(CheckFinding("ttfb", "FAIL", f"Root HTML end-to-end latency (connect+TLS+headers) is {root_res.ttfb_ms}ms (> 5000ms hard cap). Enable SSG or Cloudflare Edge Cache.", {"latency_ms": root_res.ttfb_ms}))
    elif root_res.ttfb_ms > 1000:
        findings.append(CheckFinding("ttfb", "WARN", f"Root HTML end-to-end latency (connect+TLS+headers) is {root_res.ttfb_ms}ms (target < 1000ms from same region; cross-ocean RTT adds 1–3s).", {"latency_ms": root_res.ttfb_ms}))
    else:
        findings.append(CheckFinding("ttfb", "PASS", f"Fast HTML response ({root_res.ttfb_ms}ms < 1000ms including connect+TLS).", {"latency_ms": root_res.ttfb_ms}))

    hp = _HTMLInspector()
    hp.feed(root_res.body)
    main_text = " ".join(hp.main_chunks)
    words_eq, cjk_count = count_substance_units(main_text)

    if words_eq < 40 or not hp.h1s:
        findings.append(CheckFinding("root_ssr_substance", "FAIL", f"Root raw HTML has thin substance ({words_eq} word-eq, {len(hp.h1s)} H1s)—possible empty JS shell or language-picker splash page.", {"word_equivalent": words_eq, "h1_count": len(hp.h1s)}))
    else:
        findings.append(CheckFinding("root_ssr_substance", "PASS", f"Root raw HTML contains {words_eq} word-equivalents and {len(hp.h1s)} H1(s) without JS.", {"word_equivalent": words_eq, "h1": hp.h1s[0][:100]}))

    canonicals = [l.get("href", "").strip() for l in hp.links if "canonical" in l.get("rel", "").lower().split()]
    if len(canonicals) != 1:
        findings.append(CheckFinding("canonical", "FAIL", f"Expected exactly 1 canonical link on root page, found {len(canonicals)}.", {"canonicals": canonicals}))
    else:
        c_abs = urllib.parse.urljoin(root_res.final_url, canonicals[0])
        if c_abs.rstrip("/") != root_res.final_url.rstrip("/"):
            findings.append(CheckFinding("canonical", "FAIL", f"Root page serves HTTP 200 at '{root_res.final_url}' while canonical points to '{c_abs}'. Use a 301 redirect or self-canonical.", {"final_url": root_res.final_url, "canonical": c_abs}))
        else:
            findings.append(CheckFinding("canonical", "PASS", f"Self-referencing canonical verified ({c_abs}).", {"canonical": c_abs}))

    robots_directives = [
        m.get("content", "").lower()
        for m in hp.metas
        if m.get("name", "").lower() in ("robots", "googlebot")
    ]
    if "x-robots-tag" in root_res.headers:
        robots_directives.extend(extract_applicable_x_robots(root_res.headers["x-robots-tag"]))
    joined_rob = " ; ".join(robots_directives)
    if re.search(r"(?<![a-z0-9_-])(?:noindex|none)(?![a-z0-9_-])", joined_rob):
        findings.append(CheckFinding("meta_robots", "FAIL", "Root page carries 'noindex' or 'none' in meta robots or X-Robots-Tag.", {"directives": joined_rob}))
    elif "nosnippet" in joined_rob or re.search(r"max-snippet\s*:\s*0\b", joined_rob):
        findings.append(CheckFinding("meta_robots", "WARN", "Restrictive 'nosnippet' or 'max-snippet:0' detected—blocks Google AI Overviews & AI Mode snippet grounding.", {"directives": joined_rob}))
    elif hp.has_data_nosnippet:
        findings.append(CheckFinding("meta_robots", "WARN", "Page contains 'data-nosnippet' HTML attribute(s)—verify key answer passages are not wrapped inside excluded containers.", {"directives": joined_rob or "default", "data_nosnippet": True}))
    else:
        findings.append(CheckFinding("meta_robots", "PASS", "No blocking noindex/nosnippet directives on root page.", {"directives": joined_rob or "default"}))

    hreflangs = [(l.get("hreflang", ""), l.get("href", "")) for l in hp.links if "alternate" in l.get("rel", "").lower().split() and l.get("hreflang")]
    non_default_locales = [hl for hl, _ in hreflangs if hl.lower() != "x-default"]
    if len(non_default_locales) > 5:
        findings.append(CheckFinding("hreflang_discipline", "WARN", f"Detected {len(non_default_locales)} hreflang locales. On new/low-authority domains, >2 machine-translated locales risk 'Crawled - currently not indexed'.", {"locales": non_default_locales}))
    elif hreflangs:
        has_xdef = any(hl.lower() == "x-default" for hl, _ in hreflangs)
        findings.append(CheckFinding("hreflang_discipline", "PASS" if has_xdef else "WARN", f"Detected {len(non_default_locales)} locale(s); x-default={'present' if has_xdef else 'missing'}.", {"locales": non_default_locales, "x_default": has_xdef}))

    # 3. robots.txt matrix
    origin = f"{urllib.parse.urlsplit(root_res.final_url).scheme}://{urllib.parse.urlsplit(root_res.final_url).netloc}"
    rob_res = safe_fetch(f"{origin}/robots.txt")
    if rob_res.status == 200:
        search_map = evaluate_robots_txt(rob_res.body, SEARCH_CRAWLERS)
        train_map = evaluate_robots_txt(rob_res.body, TRAINING_TOKENS)
        agent_map = evaluate_robots_txt(rob_res.body, ("ChatGPT-User", "Claude-User"))
        agent_map["Google-Agent"] = "uncontrolled_by_robots_spec"
        agent_map["Perplexity-User"] = "uncontrolled_by_robots_spec"
        blocked_search = [k for k, v in search_map.items() if v == "blocked"]
        if "Googlebot" in blocked_search:
            findings.append(CheckFinding("robots_txt", "FAIL", "robots.txt blocks Googlebot on '/'.", {"search": search_map}))
        elif blocked_search:
            findings.append(CheckFinding("robots_txt", "WARN", f"robots.txt blocks search/citation crawlers: {', '.join(blocked_search)}.", {"search": search_map, "training": train_map, "agent": agent_map}))
        else:
            findings.append(CheckFinding("robots_txt", "PASS", "robots.txt allows all core search & AI citation crawlers.", {"search": search_map, "training": train_map, "agent": agent_map}))
    elif rob_res.status == 0:
        findings.append(CheckFinding("robots_txt", "FAIL", f"/robots.txt unreachable due to network/TLS/timeout error ({rob_res.error or 'fetch failed'}); Google generally halts crawling when robots.txt cannot be fetched.", {"status": 0, "error": rob_res.error}))
    elif rob_res.status == 429 or rob_res.status >= 500:
        findings.append(CheckFinding("robots_txt", "FAIL", f"/robots.txt returned HTTP {rob_res.status} (Google treats 5xx and HTTP 429 on /robots.txt as server errors and suspends crawling).", {"status": rob_res.status}))
    elif rob_res.status in (401, 403):
        findings.append(CheckFinding("robots_txt", "WARN", f"/robots.txt returned HTTP {rob_res.status} (per RFC 9309 & Google's robots.txt spec, 4xx other than 429 on /robots.txt is treated as no robots restrictions, but 401/403 often signals a WAF/auth rule that may block page URLs).", {"status": rob_res.status}))
    elif 400 <= rob_res.status < 500:
        findings.append(CheckFinding("robots_txt", "WARN", f"/robots.txt returned HTTP {rob_res.status} (treated as allow-all by RFC 9309 & Google's spec; publish an explicit 200 OK robots.txt for crawler governance).", {"status": rob_res.status}))
    else:
        findings.append(CheckFinding("robots_txt", "WARN", f"/robots.txt returned unexpected HTTP {rob_res.status}; verify direct 200 OK delivery.", {"status": rob_res.status}))

    # 4. Sitemap hygiene & inner sample collection
    sm_candidates = [urllib.parse.urljoin(f"{origin}/", c) for c in re.findall(r"(?im)^\s*sitemap:\s*(\S+)", rob_res.body if rob_res.status == 200 else "")]
    if not sm_candidates:
        sm_candidates = [f"{origin}/sitemap.xml", f"{origin}/sitemap-index.xml"]
    sample_urls: list[str] = []
    primary_sm = sm_candidates[0]
    sm_res = _safe_fetch_discovered(primary_sm, f"{origin}/")
    if sm_res.status == 200:
        kind, locs = parse_sitemap_xml(sm_res.body)
        if kind == "index":
            broken_children = []
            slow_children = []
            for child_url in locs[:6]:
                cr = _safe_fetch_discovered(child_url, sm_res.final_url, timeout=10.0)
                ck, clocs = parse_sitemap_xml(cr.body) if cr.status == 200 else ("error", [])
                if cr.status != 200 or not clocs:
                    broken_children.append({"url": child_url, "status": cr.status, "error": cr.error, "latency_ms": cr.ttfb_ms, "urls": len(clocs)})
                else:
                    if cr.ttfb_ms > 3000:
                        slow_children.append({"url": child_url, "latency_ms": cr.ttfb_ms, "urls": len(clocs)})
                    sample_urls.extend(urllib.parse.urljoin(cr.final_url, u) for u in clocs[:samples])
            if broken_children:
                findings.append(CheckFinding("sitemap", "FAIL", f"{len(broken_children)} child sitemap(s) failed or contained 0 URLs.", {"broken": broken_children}))
            elif slow_children:
                findings.append(CheckFinding("sitemap", "WARN", f"Sitemap index valid ({len(locs)} child sitemaps), {len(slow_children)} responded > 3s from current network.", {"slow": slow_children}))
            else:
                findings.append(CheckFinding("sitemap", "PASS", f"Sitemap index healthy ({len(locs)} child sitemaps verified).", {"sitemap": primary_sm, "children": len(locs)}))
        elif kind == "urlset" and locs:
            sample_urls.extend(urllib.parse.urljoin(sm_res.final_url, u) for u in locs[: samples * 2])
            findings.append(CheckFinding("sitemap", "PASS", f"Sitemap urlset healthy ({len(locs)} URLs).", {"sitemap": primary_sm, "url_count": len(locs)}))
        else:
            findings.append(CheckFinding("sitemap", "FAIL", f"Sitemap '{primary_sm}' is empty or invalid XML ({kind}).", {"sitemap": primary_sm}))
    else:
        detail = f" ({sm_res.error})" if sm_res.status == 0 and sm_res.error else f" (HTTP {sm_res.status})"
        findings.append(CheckFinding("sitemap", "WARN", f"No reachable XML sitemap at '{primary_sm}'{detail}.", {"sitemap": primary_sm, "status": sm_res.status, "error": sm_res.error}))

    # Fallback to internal anchors if sitemap had no inner pages
    if len(sample_urls) < samples:
        for href in hp.anchors:
            full = urllib.parse.urljoin(root_res.final_url, href).split("#", 1)[0]
            if full.startswith(origin) and full.rstrip("/") != root_res.final_url.rstrip("/") and full not in sample_urls:
                sample_urls.append(full)
            if len(sample_urls) >= samples * 2:
                break

    # 5. Sample inner pages for SSR substance, Jaccard template boilerplate, and retired Schema
    picked = [u for u in sample_urls if u.rstrip("/") != root_res.final_url.rstrip("/")][: max(0, samples)]
    shingle_sets: list[tuple[str, set[str]]] = []
    thin_pages: list[dict[str, Any]] = []
    all_schema_types: set[str] = set(extract_jsonld_types(hp.jsonld_blocks))

    for u in picked:
        sr = _safe_fetch_discovered(u, root_res.final_url, timeout=8.0)
        if sr.status != 200:
            continue
        sp = _HTMLInspector()
        sp.feed(sr.body)
        txt = " ".join(sp.main_chunks)
        weq, _ = count_substance_units(txt)
        if weq < 180:
            thin_pages.append({"url": u, "word_equivalent": weq})
        shingle_sets.append((u, shingle_tokens(txt)))
        all_schema_types.update(extract_jsonld_types(sp.jsonld_blocks))

    if thin_pages:
        findings.append(CheckFinding("inner_substance", "WARN", f"{len(thin_pages)}/{len(picked)} sampled inner page(s) have < 180 word-equivalents in raw SSR HTML.", {"thin_pages": thin_pages}))
    elif picked:
        findings.append(CheckFinding("inner_substance", "PASS", f"All {len(picked)} sampled inner page(s) carry substantial SSR text.", {"sampled": len(picked)}))

    if len(shingle_sets) >= 2:
        pairs: list[float] = []
        for i in range(len(shingle_sets)):
            for j in range(i + 1, len(shingle_sets)):
                a, b = shingle_sets[i][1], shingle_sets[j][1]
                union = len(a | b)
                if union > 0:
                    pairs.append(len(a & b) / union)
        avg_jaccard = round(sum(pairs) / len(pairs), 3) if pairs else 0.0
        if avg_jaccard >= 0.35:
            findings.append(CheckFinding("boilerplate_similarity", "WARN", f"Elevated 5-gram template similarity across sampled pages (Jaccard {avg_jaccard} >= 0.35 starting hypothesis)—cross-check GSC 'Crawled - currently not indexed' before scaling template volume.", {"avg_jaccard": avg_jaccard, "pairs": len(pairs)}))
        else:
            findings.append(CheckFinding("boilerplate_similarity", "PASS", f"Healthy page-to-page differentiation (5-gram Jaccard {avg_jaccard} < 0.35 starting hypothesis).", {"avg_jaccard": avg_jaccard, "pairs": len(pairs)}))

    retired_hit = sorted(all_schema_types & RETIRED_GOOGLE_RICH_RESULT_TYPES)
    if retired_hit:
        findings.append(CheckFinding("schema_hygiene", "WARN", f"Detected markup for retired Google Search rich-result feature(s) ({', '.join(retired_hit)}); underlying Schema.org types remain valid vocabulary, so keep only if used by non-Google consumers.", {"retired_google_features": retired_hit, "all_types": sorted(all_schema_types)}))
    elif all_schema_types:
        findings.append(CheckFinding("schema_hygiene", "PASS", f"JSON-LD Schema types detected ({', '.join(sorted(all_schema_types))}) with no markup targeting retired Google Search rich-result features.", {"all_types": sorted(all_schema_types)}))

    fails = sum(1 for f in findings if f.severity == "FAIL")
    warns = sum(1 for f in findings if f.severity == "WARN")
    return {
        "domain": domain,
        "url": root_res.final_url,
        "passed": fails == 0,
        "fail_count": fails,
        "warn_count": warns,
        "sampled_inner_urls": picked,
        "findings": [asdict(f) for f in findings],
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="SEOBEER Technical SEO & Launch Guardrail Preflight CLI (read-only).")
    ap.add_argument("target", help="Domain or https:// URL to inspect")
    ap.add_argument("--domain-only", action="store_true", help="Run only TLD & Wayback CDX history checks before buying/building on a domain")
    ap.add_argument("--samples", type=int, default=4, help="Number of inner URLs to sample for SSR substance & Jaccard boilerplate (default: 4)")
    ap.add_argument("--json", action="store_true", help="Emit machine-readable JSON output")
    args = ap.parse_args()

    try:
        report = run_preflight(args.target, domain_only=args.domain_only, samples=max(0, min(10, args.samples)))
    except UnsafeTargetError as exc:
        err = {"passed": False, "error": str(exc)}
        if args.json:
            print(json.dumps(err, ensure_ascii=False, indent=2))
        else:
            print(f"[BLOCKED] {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        verdict = "PASS" if report["passed"] else "FAIL"
        print(f"=== SEOBEER SEO Preflight [{verdict}] · {report.get('url', report['domain'])} ===")
        for f in report["findings"]:
            print(f"  [{f['severity']:4s}] {f['gate']}: {f['message']}")
        print(f"Summary: {report['fail_count']} FAIL, {report['warn_count']} WARN")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
