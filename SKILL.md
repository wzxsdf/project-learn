---
name: project-learn
description: |
  让 AI 系统性阅读一个陌生的代码项目，并生成「带图、能自学」的学习包：全景架构图、核心机制图、去掉源码标注的导读、分梯度的学习路线——而不是一份晦涩的分析报告。Use whenever the user wants to understand, learn, study, onboard to, or start contributing to a codebase or project: 「帮我看看这个项目」「看不懂这个项目」「这个项目是干嘛的」「画个架构图」「讲讲 XX 模块怎么实现」「我要快速上手 / 学习 / 贡献这个项目」 — even if they don't say "架构图" or "导读". Also matches English requests such as "help me understand this repo", "explain how this module works", "draw an architecture diagram", "onboard me to this codebase".
license: MIT
compatibility: Needs Python 3.8+ only for the SVG audit script (standard library only). A read-only explorer sub-agent is optional; the main agent can run the checklist itself.
---

# project-learn

读一个大项目，产出的是**学习包**，不是分析报告。报告罗列事实；学习包让读者按梯度建立理解——先有地图，再走一条链路，再认识模块，最后才进源码。

普通的 AI 项目报告读不懂，通常是四个原因。本 skill 的规则各对应其中一个：

| 症状 | 根因 | 对策 |
|---|---|---|
| 上来就列目录树 | 读者没有地图 | 先出全景图 |
| 术语不解释 | 第二段就读不下去 | 术语表 + 导读里先定义再使用 |
| 只有文字没有图 | 链路在脑子里拼不起来 | 每条主链路配一张带编号的图 |
| 读完不知道会不会 | 没有过关标准 | 每级梯度附过关自检 |

## 三种模式

从用户的话判断目的和关注点，再选模式。判断不了时按默认做，开工时用一句话说明所选模式和输出目录。只在答案会明显改变工作量时才问用户，例如「完整模式通常要半小时以上，确认吗」。

| 模式 | 用户的说法 | 覆盖梯度 | 产出 |
|---|---|---|---|
| 速览 overview | 「这个项目是干嘛的」「帮我看看」「画个架构图」 | L0–L1 | 全景架构图 + 导读 + 术语表 + 入口页（路线卡内置于入口页） |
| 深潜 deep-dive | 「讲讲 XX 模块怎么实现」「我要改 XX」 | L2–L3 | 2–4 张不同类型的图 + 导读 + 事实卡 |
| 完整 full | 「帮我完整学一下」「我要参与贡献」 | L0–L4 | 速览 + 自动选 2–3 个核心子系统深潜 + 贡献指南 + 学习路线图 |

梯度：L0 认识（这是什么）→ L1 链路（怎么跑起来）→ L2 地图（代码在哪）→ L3 机制（为什么这样设计）→ L4 贡献（我怎么改）。

输出目录默认放在被学习项目的**同级目录** `<项目名>-learn/`，不往被学习的仓库里写文件；用户指定了目录就用用户的。目录里已有学习包时，先读它的 `index.html` 和 `facts.md`，只更新变化的部分。

## 工作流

### ① 定目标

从用户的话里推断三件事：目的（学习 / 贡献 / 讲解面试）、关注点（整个项目还是某个模块）、深度（对应上表的模式）。确认项目根目录。用户用模式技能（`/project-learn-overview`、`/project-learn-deep-dive`、`/project-learn-full`）或在消息里明说了模式时，跳过判断直接采用该模式。

### ② 侦察

亲自读这几样，几分钟就够：README 首屏与功能概览、顶层目录、依赖与构建清单（`go.mod` / `package.json` / `pyproject.toml`…）、部署文件（`docker-compose` / `Dockerfile` / helm）、入口线索（main、路由注册、启动脚本）。

目的是判断项目类型，从而决定「主链路」是什么（Web 服务看一次请求，CLI 看一次调用，库看一次 API 调用），并圈出 2–4 个核心子系统候选。对照表在 [references/dimensions.md](references/dimensions.md) 的「按项目类型选主链路」。

这一步要亲自做：它决定后面探索代理问什么问题，问错了后面全偏。

### ③ 分层探索

- **全景事实**：环境提供只读探索子代理时（ZCode 的 Explore、Claude Code 的 Task/Explore、其他环境的等价能力），派 1 个，用 [references/exploration.md](references/exploration.md) 里的「侦察清单」，限 1500 字。
- **子系统事实**（深潜和完整模式）：每个核心子系统 1 个代理，在同一次请求里并行派出，用「深挖清单」，要求文件和行号级的事实，限 2000 字。
- **环境里没有子代理能力时**：主代理按同一份清单自查，同样限字数、同样落盘事实卡——清单里的字数上限正是为这种情况准备的，防止自查变成把代码抄进上下文。
- 把结果整理成**事实卡**，写入输出目录的 `facts.md`（格式见 exploration.md）。

先落盘再作图：图和导读只能引用事实卡，这样两者不会各说各话；完整模式的任务很长，上下文被压缩之后也有据可查。

### ④ 建模选图

- 按要回答的问题选图型，见 [references/diagram-types.md](references/diagram-types.md)。一条链路一套编号（①–⑨），图、底部面板、导读三处共用。
- 定下学习包的文件清单和阅读顺序，每份产出标注它服务的梯度。

### ⑤ 出图

从 `assets/` 复制对应模板到输出目录，替换内容。模板自带配色、marker 定义和三件套结构（图主体 + 时序面板 + 要点卡）。

只画 ④ 清单里的图：已有的图内容没变就直接复用不重画，回答不了问题的图不硬凑（一图一问）。

- 需要自己加卡片或改布局时，遵守 [references/diagram-style.md](references/diagram-style.md) 的几何规则；**viewBox 高度和卡片高度不是模板里的固定值**，要按实际内容行数重算，换算公式在同一文件里。
- 每张图完成后运行 `python <本 skill 目录>/scripts/audit_svg.py <文件>`，按报告修到 PASS。环境里有浏览器或看图能力的话，再打开看一眼整体观感。

每张图都要审：手写 SVG 坐标几乎必然出现文字溢出和箭头压字，而读者对图的第一印象就是「糊不糊」。

### ⑥ 写导读

每张图配一章，模板是 `assets/guide.html`，写法见 [references/guide-writing.md](references/guide-writing.md)。核心是用普通话讲每一步做什么、为什么要有它、没有它会怎样。正文不抄「文件 : 行号」定位串，但深潜章节可以点到图上出现过的关键函数名，帮读者把图和源码对上。

### ⑦ 验收

对照 [references/acceptance.md](references/acceptance.md) 过四道门：事实门（抽查 5 处标注回源码核对）、可读门（术语、编号、导读）、视觉门（审查脚本全部 PASS）、交付门（`python <本 skill 目录>/scripts/check_package.py <输出目录> --project <被学习项目根>` 全部 PASS）。

### ⑧ 交付

用 `assets/index.html` 生成入口页，按梯度排好阅读顺序。完整模式在入口页写明覆盖范围：深潜了哪几个核心子系统、为什么选它们（依据侦察报告的候选排序）、哪些子系统未覆盖。最终回复写清楚四件事——入口链接、模式与覆盖梯度、建议阅读顺序、未覆盖或属推测的内容。例如：

```text
学习包已生成：E:\xxx\demo-learn\index.html
模式：速览（覆盖 L0–L1）
建议顺序：先看全景图的层标题和三条要点（5 分钟）→ 跟着 ①–⑥ 编号走一遍 → 读导读第 1 章
未深入：调度模块只在全景图里出现；「重试上限」的数值来自文档，未在代码中确认
想继续的话，可以对调度模块做深潜。
```

用户想把学习包发布成公网链接时，用环境里可用的静态站点部署能力（如 ZCode 的 site-deploy、vercel / netlify CLI），按静态站点处理；没有就直接交付本地文件。

## 贯穿规则

1. **事实先行**。图和导读只引用 `facts.md`；查不到的写「未知」或「推测」，不编。
2. **一图一问**。一张图只回答一个问题，写不出这个问题就不该画这张图。
3. **编号贯通**。同一条链路在所有图、面板、导读里用同一套编号。
4. **源码标注分级**。L0–L1 的图标注到模块或目录级，L2 到文件级，L3 才到函数和行号级；导读正文不抄定位串，L0–L2 章节不带源码标识，L3 章节只点到图上出现过的关键函数名。读者在建立地图的阶段不需要行号，那只会增加负担。
5. **角色名统一**。给色带和泳道起的「角色」名（「海关」「发动机」「信箱」）在图和导读里保持一致。

## 文件索引

| 文件 | 何时读 |
|---|---|
| [references/dimensions.md](references/dimensions.md) | 侦察后：六个分析维度、维度与梯度的对应、按项目类型选主链路 |
| [references/exploration.md](references/exploration.md) | 派探索代理前：问题清单、派发模板、事实卡格式、事实等级 |
| [references/diagram-types.md](references/diagram-types.md) | 选图时：七种图型、选图表、各模式的图型组合 |
| [references/diagram-style.md](references/diagram-style.md) | 自己改布局时：配色语义、编号规则、几何安全规则 |
| [references/guide-writing.md](references/guide-writing.md) | 写导读前 |
| [references/acceptance.md](references/acceptance.md) | 交付前 |
| `assets/layered-architecture.html` | 分层架构图模板（速览的主图） |
| `assets/module-map.html` | 模块地图 + 装配链模板 |
| `assets/swimlane-sequence.html` | 泳道时序图模板 |
| `assets/state-loop.html` | 状态循环图模板 |
| `assets/learning-roadmap.html` | 学习路线图模板 |
| `assets/guide.html` | 导读模板 |
| `assets/index.html` | 学习包入口页模板 |
| `scripts/audit_svg.py` | 每张图完成后运行；只依赖 Python 标准库 |
| `scripts/check_package.py` | 交付前运行：链接可达、引用行号未漂移；只依赖 Python 标准库 |
| `variants/` + `scripts/install_variants.py` | 需要按模式分名的斜杠命令时：安装 `/project-learn-overview` 等模式技能 |

一个完整模式的学习包长这样（速览和深潜是它的子集）：

```text
demo-learn/
├── index.html            入口页：路线、链接、未覆盖项
├── facts.md              事实卡：事实来源，兼作源码索引与术语表
├── 01-architecture.html  全景架构图            L0–L1
├── 02-modules.html       模块地图与装配链       L2
├── 03-loop.html          状态循环图             L3
├── 04-sequence.html      泳道时序图             L3
├── 05-contribute.html    贡献指南（文字页）      L4
├── guide.html            导读
└── roadmap.html          学习路线图
```
