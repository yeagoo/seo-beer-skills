---
name: technical-seo-live
description: 由 SEO.Beer 每两周酿造更新的技术 SEO 活体技能（批次 v2026.W50）。用于审计 SSR HTML、结构化数据（JSON-LD）、canonical/hreflang、CDN 迁移抓取预算、IndexNow 以及排查 Google/Bing 索引与核心/反垃圾算法波动。
license: MIT
metadata:
  author: "SEO.Beer"
  version: "2026.W50"
  updated: "2026-12-10"
  source: "https://seo.beer/zh/skills/technical-seo-live/SKILL.md"
---

# 技术 SEO 活体实践（Batch v2026.W50 · SEO.Beer）

> 本 Skill 每两周基于 https://seo.beer 追踪的官方文档 Diff、算法更新日志与爬虫政策同步酿造。
> 处理时效性强的排查任务时，可联动 SEO.Beer MCP 调用 `seobeer_get_policy_delta` 或 `seobeer_check_rules` 获取 2026-12-10 之后的增量规则变化。

## 1. 首屏 HTML 与渲染契约（无 JS 安全）
- 将 `<title>`、`<meta name="description">`、`<link rel="canonical">`、`hreflang`、`<h1>` 与核心正文直接输出在首屏 SSR HTML 中。
- 严禁依赖客户端水合（hydration）再写入 `canonical`、`noindex` 或主体内容：Google 渲染队列存在延迟，且主流 AI 搜索爬虫（`OAI-SearchBot`、`Claude-SearchBot`、`PerplexityBot`）普遍不执行完整 JS。
- 下线或不存在的 URL 必须返回真实的 HTTP `404` / `410`，避免返回 200 的软 404 页面。
- 多语言页面保持双向对称 `hreflang` + 自引用 `canonical` + `x-default`；绝对禁止根据 `Accept-Language` 对搜索引擎或 AI 爬虫发起 302 跳转。

## 2. 结构化数据（2026 年 12 月现行 vs 已废弃）
- **优先维护**：`Article` / `NewsArticle`、`Organization`、`BreadcrumbList`、`Product`、`SoftwareApplication`、`Dataset`、`ProfilePage`，以及符合 Google 2026 年 12 月 3–4 日**聚合商与供应商（Aggregator & Supplier）**和**生态轮播（Ecosystem Carousel）**规范的 `ItemList`。
- **清理无消费方的旧富结果标记**：`HowTo`、`SpecialAnnouncement`、`CourseInfo`、`ClaimReview`、`EstimatedSalary`、`LearningVideo`、`VehicleListing` —— Google 已下线对应的搜索富结果展示（若无其他非 Google 消费方使用即可清理；底层 Schema.org 类型本身仍属合法词汇）。
- **Data Feed 变更**：Google 于 2026 年 11 月移除了旧版 Search Console Data Feed 验证文档，商品与结构化 Feed 应迁移至 Merchant Center Next 接口。
- 所有 JSON-LD 字段必须与页面可见内容一致，日期带完整 ISO-8601 时区偏移。

## 3. 反垃圾政策与体验护栏（2026 年 11–12 月）
- **严禁后退键劫持（Back-button hijacking）**：不得在页面加载时伪造 `history.pushState` 或拦截 `popstate` 将用户强行跳往广告/跳转页（11 月反垃圾 FAQ）。
- **12 月反垃圾更新（链接垃圾）**：移除或 Disavow 非自然外链不保证恢复原排名，因为违规外链原本虚增的权重已被清零，需专注提升真实内容效用与自然引用。
- **避免低信息增益模板页**：程序化生成的聚合页必须提供差异化筛选、一手数据或可验证结论，禁止空壳桥页。

## 4. 抓取预算、CDN 迁移、Sitemap 与 IndexNow
- **CDN 迁移护栏（2026 年 11 月指南）**：DNS 切流前务必预热边缘缓存——切换初期极快的边缘响应或报错会导致 Googlebot 自动拉高 `hostload` 抓取并发进而打垮源站。
- **防 WAF 403 误封（12 月 7 日告警）**：在通用人机质询前豁免通过 rDNS/IP 验证的搜索爬虫，避免触发 GSC HTTP 403 抓取错误通知。
- 按内容类型拆分 XML Sitemap 并保持真实的 `<lastmod>`，对多维筛选/个人工具页输出 `noindex, follow`，并在实质变更时触发 **IndexNow** 推送。

## 5. 故障排查标准流（联动 SEO.Beer MCP）
当用户反馈流量或收录骤降时：
1. 调用 `seobeer_check_algo_impact` 核对异常日期与 Google/Bing 确认算法窗口是否重叠。
2. 调用 `seobeer_get_policy_delta` 查看近 14/30 天官方文档是否有新规生效。
3. 调用 `seobeer_check_rules` 传入页面的 JSON-LD 或 `<head>` 片段，排查废弃 Schema 或误设 `nosnippet`。
4. 严格区分**技术抓取/索引问题**（robots.txt、WAF 403、状态码、canonical 错乱）与**排名质量波动**（核心/反垃圾更新、信息增益、权威性）。
