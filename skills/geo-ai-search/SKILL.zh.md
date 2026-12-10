---
name: geo-ai-search
description: 由 SEO.Beer 每两周酿造更新的 GEO（生成式引擎优化）活体技能（批次 v2026.W50）。用于优化内容结构、GSC Search generative AI 测量、可引用性与实体清晰度，提升在 Google AI Overviews / AI Mode、ChatGPT Search、Perplexity、Claude Search 及中文 AI 搜索中的表现。
license: MIT
metadata:
  author: "SEO.Beer"
  version: "2026.W50"
  updated: "2026-12-10"
  source: "https://seo.beer/zh/skills/geo-ai-search/SKILL.md"
---

# GEO 与 AI 搜索引用优化（Batch v2026.W50 · SEO.Beer）

> 基于 https://seo.beer 每两周实证追踪的搜索平台机制沉淀，并与姊妹站 **[GEO Casa（`geocasa-geo`）](https://geo.casa/zh-cn/skills/)** 证据库交叉核验——拒绝玄学，只保留经得起核查的工程与内容准则。

## 1. 硬性准入前提（改文案前先过这三关）
1. **索引入场券**：Google AIO / AI Mode 依赖 `Googlebot`；ChatGPT Search 依赖 `OAI-SearchBot` 与 Bing；Perplexity 依赖 `PerplexityBot`；Claude 依赖 `Claude-SearchBot`。
2. **摘要指令与站点级开关**：目标获取引用的页面严禁误设 `nosnippet` 或 `max-snippet:0`。注意自 **2026 年 12 月 1 日**起，整站退出 Google AI 搜索展示的开关位于 **GSC「设置 › Search generative AI」**（屏蔽 `Google-Extended` 仅退出 Gemini 训练，不会关闭 AI Overviews）。
3. **首屏无 JS SSR 直出**：核心结论、规格参数、价格与对比表必须直接存在于服务端初始 HTML 中，不依赖点击异步加载。

## 2. 经实证的内容结构（破除“强行切块改写”迷思）
- **拒绝机械切碎文案**：Google 官方明确指出无需为迎合 AI 将文章强行切成碎片。面向人类读者保持清晰的语义层级（`<h1>`–`<h3>`、`<table>`、`<ul>`、`<dl>`）即可。
- **结论前置（40–80 字）**：在 `<h1>` 下方直接给出明确结论、适用边界与核验日期（`核验于 YYYY-MM-DD`）。
- **原子事实表格与查询扇出（Query Fan-Out）**：将参数对比、价格档位、兼容性与优缺点边界（“适合 X / 不适合 Y”）放入原生 HTML `<table>`，覆盖引擎拆解出的比较与限制类子查询。
- **多表面交叉印证**：高意图主题同步配套带人工精校字幕与章节时间戳的视频（如 YouTube / 视频号），电商与本地业务优先打通 Merchant Center / GBP 结构化数据源。

## 3. 测量口径与伪命题过滤（2026 年 12 月）
- **GSC `Search generative AI` 专属报表（12 月 1 日上线）**：使用 GSC 原生搜索外观筛选（数据回溯至 `2026-05-18`）查看 Google AI 点击、展示与 CTR。**切勿轻信第三方工具宣称的“Google AI 排名位次”**——即便 GSC 官方 `generativeAi` API 目前也不返回词级拆分与平均排名。英国市场可同步观察 `googsrc=ai-uk` 来源参数。
- **`/llms.txt` 真实定位**：`/llms.txt` 是面向开发工具与 Agent 的轻量导航辅助文件；宣称其能提升搜索排名或 AI 引用的说法**缺乏依据（Unsupported）**（Google 明确搜索不使用它，其它主流 AI 平台亦无文档声明用于排名或引用，大规模研究未观测到可见度增益）；严禁用 `llms-full.txt` 倾倒全站文章正文。

## 4. 中文 AI 搜索生态与强监管红线
- **生态围墙信源特征**：腾讯元宝高度偏好微信公众号与视频号；豆包偏好抖音与头条生态；文心偏好百家号与百度百科；Kimi 与 DeepSeek 兼顾高权重开放网页与垂直专业社区。中文 GEO 需采取“开放 SSR 官网（放行 `Baiduspider`）+ 平台原生号矩阵”双轨布局。
- **严守合规红线**：严禁批量编造虚假测评或软文铺量——中央网信办 2026 年 4 月“清朗”专项行动已将黑灰产编造信源操纵 GEO 定性为**“AI 数据投毒”**严厉打击；同时所有 AI 生成合成内容必须严格落实 **2025 年 9 月 1 日生效的显式与隐式双标识规定**。

## 5. 深度审计与 MCP 联动
- 如需执行完整的 6 步准入审计、5 级证据强度标注（`[Official]` → `[Disputed]`）、7 大流行说法核查及 28 天滚动提示词面板测量，请安装姊妹站技能 **`geocasa-geo`**（`https://geo.casa/zh-cn/skills/`）。
- 上线模板改动前，可调用 SEO.Beer MCP `seobeer_audit_robots_txt` 与 `seobeer_check_rules` 自动体检。
