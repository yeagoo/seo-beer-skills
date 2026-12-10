---
name: ai-crawlers-policy
description: 由 SEO.Beer 每两周酿造更新的 AI 爬虫与 robots.txt 治理技能（批次 v2026.W50）。用于审计或生成 robots.txt、精准区分搜索引用爬虫与训练控制 Token、校验 Google-Agent / Web Bot Auth，以及配置 Cloudflare / WAF 防误封与防搬运策略。
license: MIT
metadata:
  author: "SEO.Beer"
  version: "2026.W50"
  updated: "2026-12-10"
  source: "https://seo.beer/zh/skills/ai-crawlers-policy/SKILL.md"
---

# AI 爬虫与 robots.txt 治理策略（Batch v2026.W50 · SEO.Beer）

> 所有 18 个 Token 均与 https://seo.beer/zh/crawlers 实时监控的官方文档一一核验。

## 1. 三类爬虫严禁混为一谈
| 分类 | 官方核验 Token | 屏蔽后的后果 |
|---|---|---|
| **搜索与 AI 引用索引** | `Googlebot`、`Bingbot`、`OAI-SearchBot`、`Claude-SearchBot`、`PerplexityBot`、`Applebot`、`Amazonbot`、`Baiduspider` | 会直接失去搜索引擎或 ChatGPT / Claude / Perplexity 的引用曝光 |
| **AI 模型训练控制** | `GPTBot`、`ClaudeBot`、`Google-Extended`*、`GoogleOther`、`Applebot-Extended`*、`Meta-ExternalAgent` | 退出大模型训练语料，**不影响**传统搜索排名 |
| **用户与 Agent 实时抓取** | `Google-Agent`†、`ChatGPT-User`、`Claude-User`、`Perplexity-User`† | 用户/Agent 实时访问触发（†官方说明通常忽略 `robots.txt`） |

** 注：`Google-Extended` 与 `Applebot-Extended` 仅为 `robots.txt` 控制指令，不会作为独立 HTTP `User-Agent` 请求头出现。*

## 2. 推荐生产策略：“放行搜索引用，屏蔽模型训练”
```txt
User-agent: Googlebot
Allow: /

User-agent: Bingbot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Applebot
Allow: /

# 独立退出大模型训练语料
User-agent: GPTBot
Disallow: /

User-agent: ClaudeBot
Disallow: /

User-agent: Google-Extended
Disallow: /

User-agent: Applebot-Extended
Disallow: /

User-agent: Meta-ExternalAgent
Disallow: /

User-agent: *
Allow: /
Disallow: /admin/
```

## 3. 2026 年 12 月必知边界与反搬运防线
- **严禁在 WAF UA 规则里匹配 `Google-Extended` 或 `Applebot-Extended`**：它们只是 `robots.txt` 权限标记（实际抓取仍用 `Googlebot` / `Applebot`），若在 WAF 误封底层爬虫会直接导致搜索掉索引。
- **`Google-Agent` 与 `Perplexity-User` 通常忽略 `robots.txt`**：`Google-Agent`（IP 见 `user-triggered-agents.json`，支持 **Web Bot Auth** `https://agent.bot.goog` 签名核验）属于用户任务抓取器，不决定搜索引用；付费墙与内部路由必须使用 HTTP `401/403` 真实鉴权。
- **防范 GSC HTTP 403 抓取告警（12 月 7 日提醒）**：在 Cloudflare / CDN 人机质询前优先豁免经官方 rDNS 或 JSON IP 段验证的真实搜索爬虫，并核查 Cloudflare “禁止 AI 训练”一键策略是否误伤 `OAI-SearchBot` 与 `PerplexityBot`。

## 4. 联动可执行 MCP 工具
- 审查现有 `robots.txt` 时，优先调用 `seobeer_audit_robots_txt` 获取逐条风险诊断与修复版文件。
- 新建或重构配置时，调用 `seobeer_generate_robots_txt` 按预设（`geo_citations_only` / `block_ai_training` / `allow_all` / `strict_search_only`）生成标准文件。
