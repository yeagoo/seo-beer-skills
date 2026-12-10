---
name: seobeer-seo
description: "由 SEO.Beer 酿造的 2026 旗舰级全栈技术 SEO 技能（批次 v2026.W50）。涵盖新站/老域名与程序化 SEO（pSEO）防清退护栏（明确区分官方政策与可证伪初始假设）、18 爬虫与 WAF 治理、Agentic Browsing 就绪度及 Google 核心/反垃圾更新诊断。涉及 AI 搜索引用内容架构与跨平台证据分级时请配合 geocasa-geo。"
license: MIT
compatibility: Python 3.10+ 标准库（用于 scripts/seo_preflight.py 只读预检）；可选连接 SEO.Beer 远程 MCP 与 GSC 工具。
metadata:
  author: "SEO.Beer"
  version: "2026.W50"
  updated: "2026-12-10"
  homepage: "https://seo.beer/zh/skills"
  source: "https://seo.beer/zh/skills/seobeer-seo/SKILL.md"
---

# SEOBEER 旗舰技术与程序化 SEO 技能（`seobeer-seo` · Batch v2026.W50）

基于 **SEO.Beer** 持续追踪的官方搜索文档变更、算法发布记录（累计 863+ 条核验情报）与 2026 多站点清退复盘沉淀的技术 SEO 工程、上线前防清退护栏、爬虫/WAF 治理与算法排障技能。

> **清晰边界分工**：`seobeer-seo` 负责**抓取准入、干净收录、新站/pSEO 风控、渲染与 CWV、结构化数据/商品 Feed 卫生、WAF/Agentic 就绪度及排名下跌归因**。当任务转向**获取 AI 答案引用（Google AI Overviews/AI Mode、ChatGPT、Perplexity、豆包/元宝/DeepSeek/百度 AI）、Query Fan-Out 或 28 天抗波动引用测量**时，请加载姊妹站技能 **[`geocasa-geo`](https://geo.casa/zh-cn/skills/)**。

---

## 1. 优先级门禁模型（`P0 → P1 → P2`，严禁倒置）

当实测的 **P0** 硬性准入项失败时，严禁跳去建议低优先级的细枝末节优化；对于第三方站点无法匿名测量的项目（如私有 GSC 开关或 WAF 日志），必须如实标注为 **`Not Tested（待核验）`**，严禁臆测。

| 层级 | 覆盖范围 | 验收准则（`[Official]` 官方规则 vs `[Hypothesis · n=11]` 可证伪初始假设） |
|---|---|---|
| **P0 · 一票否决与准入门** | 域名历史、爬虫/WAF 连通性、HTTP 200 与延迟、SSR 原始正文、canonical/noindex 完整性 | **`[Official]` + 实测**：无跨界违规老域名滥用历史；`robots.txt` 与边缘 WAF 放行 `Googlebot`（零 403/验证码）；HTML 快速响应（目标 TTFB `< 500ms`，`> 1s` 告警，`> 5s` 阻断）；无 JS 原始 HTML 直出主体正文；自引用 canonical；无误设 `noindex`/`none`/`nosnippet`。 |
| **P1 · 架构控速与规模化** | 分批节奏、多语言克制、模板差异度、Sitemap 健康、CWV、现行富结果与商品 Feed | **`[Official]`**：每个子 Sitemap 返回 HTTP 200 且含有效 URL；`LCP <= 2.5s`、`INP <= 200ms`、`CLS <= 0.1`；清理仅针对 Google 已下线富结果特性维护的冗余标记。**`[Hypothesis · 2026 复盘样本, n=11]`** *（可证伪初始测试区间，非官方硬门槛）*：未验证域名先上小批次样本（如 `~30–150` 页，全新零权重域名建议 `<= 50` 页），观察 14–28 天 GSC 收录趋势（以 `~70%` 收录率+真实曝光作为诊断参考点）再扩容；初期先跑通 `1–2` 个精校语种；若 5-gram Jaccard `>= 0.35` 且伴随 `已抓取 - 尚未编入索引` 攀升，优先排查模板同质化。 |
| **P2 · 增强体验与 Agentic** | Lighthouse Agentic Browsing `X/N`、`Content-Signal` / AIPREF、Markdown 接口、基线快照 | 浏览器 Agent 无障碍语义树清晰；`robots.txt` 显式拆分搜索引用、训练控制与用户实时抓取三类 Token；按需发布 `/.well-known/agent-skills/index.json`；重大改版前记录 SEO 基线快照。 |

---

## 2. 确定性只读预检 CLI（先测后断）

在审计线上站点、评估待购域名、发布 pSEO 批次或排查 `"已抓取 - 尚未编入索引"` 前，先运行内置零依赖只读体检脚本（将 `<SKILL_DIR>` 替换为当前 `SKILL.md` 所在的目录，如 `.agents/skills/seobeer-seo`、`.claude/skills/seobeer-seo` 或 `~/.agents/skills/seobeer-seo`）：

```bash
# 1. 仅做选域名历史门禁检查（高风险后缀 + Wayback CDX 历史快照跨年断档检查）：
python3 <SKILL_DIR>/scripts/seo_preflight.py example.com --domain-only --json

# 2. 完整技术与防膨胀预检（Wayback + 响应延迟 + SSR 正文 + robots/meta + canonical/hreflang + Sitemap + 模板 Jaccard 告警 + 已下线 Google 富结果特性体检）：
python3 <SKILL_DIR>/scripts/seo_preflight.py https://example.com --samples 5 --json
```

- 退出码 `0`：未触发任何 `FAIL` 硬性技术阻断（对 `WARN` 项如 Jaccard 偏高或已下线 Google 富结果标记结合 GSC 数据复核）。
- 退出码 `1`：触发至少 1 项 `FAIL` 硬性技术故障（HTTP/canonical/Sitemap 损坏、`noindex`/`none`、`Googlebot` 被拦、非 JS HTML 空壳）——提交 GSC 或扩容前必须先清零 `FAIL`。
- 退出码 `2`：目标地址被 SSRF / 非公网 IP 安全检查拒绝。

---

## 3. 新站与程序化 SEO（pSEO）8 项风控护栏（`[Official]` 政策 vs `[Hypothesis · n=11]` 初始区间）

提炼自 Google 官方反垃圾政策与 2026 年 11 个清退/停滞站点对比复盘（详见 `references/launch-and-pseo-guardrails.md`）。**认识论边界说明**：Google 从未公布固定的首批页数、收录率百分比或 Jaccard 硬阈值；下文数值均属**可证伪的初始测试假设（`[Hypothesis · 2026 Postmortems, n=11]`）**，实践中应根据本站在 GSC `网页索引编制` 中的真实收录曲线动态校准，切勿教条化为一刀切死门槛：

1. **过期域名跨界否决（`[Official]` 政策 + `[Observed · 2026, n=11]`）**：严禁复用曾承载成人、博彩、钓鱼、盗版影视或跨界主题的过期域名。在 Google **Expired Domain Abuse（过期域名滥用）**政策下，跨界改版老域名极易遭遇整站降权或长期停滞在个位数收录。仅在同主体同主题延续、GSC 手动处置/安全问题为空且彻底清理历史残留 Sitemap 后方可复用。主靠搜索获客的站点慎用高垃圾率廉价后缀（`.xyz`、`.top`、`.wang`、`.icu`）。
2. **分批队列控速（`[Hypothesis · 2026 Postmortems, n=11]`）**：避免在未验证域名首日一次性倾倒 500–5,000 个模板页；建议先发布有界测试队列（如 `~30–150` 页，全新域名建议 `<= 50` 页），以 **14–28 天 GSC 收录率 `~70%` 且产生真实搜索曝光**作为扩容参考检查点。若高信任细分领域收录迅速且排除率低可加快节奏；若排除率走高则暂停铺量并升级单页效用。
3. **初期语种聚焦（`[Hypothesis · 2026 Postmortems, n=11]`）**：避免低权重域名首日同步铺开 5–28 种未经审校的机翻 `hreflang` 目录。建议先用 `1–2` 个精校语种跑通需求再逐步扩语种；根路径 `/` 必须直出完整主语种内容并配自引用 canonical 或干净 `301`（`[Official]`——严禁做成仅 20 字的语言切换跳板页）。
4. **实质信息增益（`[Official]` 规模化内容政策 + `[Hypothesis · Jaccard < 0.35]`）**：动手建站前先写出榜首竞品并明确本站新增的一手数据、基准实测或交互工具价值。将 `5-gram Jaccard < 0.35`（约 `70%+` 页面独有正文）作为初始体检告警信号（`WARN` 而非硬阻断），结合 GSC `已抓取 - 尚未编入索引` 比例综合判断；严禁将同一套目录模板克隆到多个域名。
5. **禁建自有站群互链环**：严禁靠自有域名矩阵的页脚、`/links` 或挂件交叉互链充当主外链策略；优先获取 5–10 个真实第三方生态引用（GitHub、开发文档、垂直社区、行业媒体）。谨记 Google 2026 年 12 月反垃圾更新提示：**违规外链权重被清零后，即便删链或 Disavow 也不保证排名恢复**。
6. **边缘加速与真实收录观测**：通过 SSG 或 Cloudflare 边缘缓存保持 HTML `TTFB < 500ms`。切勿把 Cloudflare 高请求量（常为各类 AI 抓取器）误当成 Google 收录健康——一律以 GSC 网址检查为准。
7. **单跳规范化与干净 Sitemap**：统一协议、主机名与末尾斜杠（单跳 `301`）。GSC 仅提交根 `sitemap.xml` / `sitemap-index.xml`，立即删除废弃旧 Sitemap，确保每个子 Sitemap 在 `< 3s` 内返回 HTTP 200。
8. **高审视赛道过滤**：无过硬第一方工程背书时，规避恶意软件高发或重度垃圾化的薄内容赛道（如 DLL/驱动下载站、纯采集 AI 工具导航站）。

---

## 4. 四大场景路由与渐进式参考手册

仅按需加载与当前任务匹配的参考手册：

- **场景 A · 选域名、新站上线、改版、pSEO 扩容或 `"已抓取 - 尚未编入索引"`**：先跑 `scripts/seo_preflight.py <url> --samples 5 --json`，阅读 **`references/launch-and-pseo-guardrails.md`**，按 **通道 1（纯技术/超时/canonical 故障 → 2–6 周修复）**、**通道 2（干净域名算法判定薄内容 → `410`/`noindex` 裁剪 60–80% 低质页 + 1 个核心更新周期）** 或 **通道 3（跨界黑历史老域名/克隆站群 → 果断弃域且严禁盲目 301）** 处置。
- **场景 B · `robots.txt`、CDN/WAF 403 误封、AI 爬虫治理或 Agentic Browsing**：阅读 **`references/crawlers-waf-and-agentic.md`**。严格区分搜索引用爬虫、训练控制 Token（`Google-Extended` 与 `Applebot-Extended` **仅限 `robots.txt` 使用，绝不出现在 HTTP `User-Agent` 头中**）与用户触发抓取器（`Google-Agent` 支持官方 IP 列表与 Web Bot Auth）；Lighthouse `AGENTIC_BROWSING` 必须原样汇报 `X/N` 分数（严禁折算百分比）。
- **场景 C · 技术 SEO、SSR/JS、Hreflang、富结果标记清理或电商 Feed**：阅读 **`references/technical-schema-and-feeds.md`**。清理仅针对 Google 已下线富结果特性（`HowTo`、`SpecialAnnouncement`、`CourseInfo`、`ClaimReview`、`EstimatedSalary`、`LearningVideo`、`VehicleListing`）维护的冗余标记（注：底层 Schema.org 类型本身仍属合法词汇，若有非 Google 消费方使用可保留）；电商站点迁移至 **Merchant Center Next** 并核对 2026 年 12 月 **聚合商/供应商（Aggregator/Supplier）** 与 **生态轮播（Ecosystem Carousel）** 资格；严禁 `history.pushState` 返回键劫持（11 月反垃圾 FAQ）。
- **场景 D · 算法波动归因、GSC 新报表解读或近期政策增量**：阅读 **`references/algo-updates-and-gsc-telemetry.md`**。先按**子目录/子域名**切片定位下跌（11 月核心更新大量精准打击低质模板子目录并同步拖累 AI 引用）；准确使用 GSC 12 月 1 日 `Search generative AI` 报表、`brandedClassification` 品牌词过滤、英国专属 `googsrc=ai-uk` 参数及 `设置 › Search generative AI` 站点级排除检查；已连接 `https://seo.beer/api/mcp` 时可直接调用 `seobeer_get_policy_delta`、`seobeer_check_algo_impact` 与 `seobeer_audit_robots_txt`。

---

## 5. 标准审计交付契约

每次输出技术 SEO 审计或排障结论时固定按以下顺序呈现：
1. **核心结论（Executive Verdict）**：2–3 句话说明通过/阻断状态、首要瓶颈及 `P0` 失败项数量。
2. **实测证据 vs 待核验项（Measured vs Not Tested）**：严格区分已通过 HTTP/HTML/Wayback/GSC 验证的事实与需站长权限补充核验的项目。
3. **按 `P0 → P1 → P2` 排序的可执行修复清单**：每项均须包含 **问题与证据**（具体 URL、状态码/响应头、`robots.txt` 行号或 Jaccard 值）、**具体修复方案**（可直接落地的配置/代码改动）以及 **上线后验证命令**。
