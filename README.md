# project-learn

[![Agent Skills](https://img.shields.io/badge/format-Agent%20Skills-5C2D91)](https://agentskills.io)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue.svg)](scripts/audit_svg.py)

**让 AI 把陌生的代码项目，读成一套「能自学」的学习包。**

给它一个项目路径，你的 AI 编程助手（coding agent）会按一套固定的方法论把代码读完，产出**带图、分梯度、可自查**的学习材料：全景架构图、核心机制图、通俗导读、分级学习路线——而不是一份读完还是不懂的分析报告。

这是一个遵循 [Agent Skills](https://agentskills.io) 开放标准的技能（`SKILL.md`），**在任意主流 AI 编程助手里都能用**：Claude Code、Codex、Cursor、Gemini CLI、ZCode……适合接手开源项目、入职熟悉陌生代码库、提 PR 前摸清架构，或者要把一个系统讲给别人听。

> **English** — An Agent Skill that turns any codebase into a self-study learning package: architecture diagrams, mechanism diagrams, a plain-language guide and an L0–L4 learning roadmap. Works with Claude Code, Codex, Cursor, Gemini CLI and other AI coding agents. → [English summary](#english)

## 它解决什么问题

想快速看懂一个开源项目，或者刚接手一个陌生的代码库，最常见的做法是让 AI「分析一下这个项目」。但直接问出来的往往是一份晦涩的报告：上来就列目录树，术语不解释，只有文字没有图，读完也不知道自己到底会不会。

project-learn 把「读懂一个项目」变成一套可复用的工作流，每条规则对应一种读不下去的原因：

| 症状 | 根因 | 对策 |
|---|---|---|
| 上来就列目录树 | 读者没有地图 | 先出全景架构图 |
| 术语不解释 | 第二段就读不下去 | 术语表 + 导读里先定义再使用 |
| 只有文字没有图 | 链路在脑子里拼不起来 | 每条主链路配一张带编号的图 |
| 读完不知道自己会不会 | 没有过关标准 | 每级梯度附过关自检 |

## 快速开始

以 Claude Code 为例：一条命令装好，然后用一句人话触发。

```bash
git clone https://github.com/wzxsdf/project-learn.git ~/.claude/skills/project-learn
```

```text
帮我看看 ./some-project 这个项目是干嘛的
```

用 Codex、Cursor、Gemini CLI 或 ZCode 的话，换成它们的通用技能目录：

```bash
git clone https://github.com/wzxsdf/project-learn.git ~/.agents/skills/project-learn
```

其他写法（项目级安装、Windows、没有技能机制的 agent）见 [安装](#安装)。

## 三种模式与五级学习梯度

从你的话里判断目的和关注点，自动选一种模式：

| 模式 | 你会说 | 覆盖梯度 | 产出 |
|---|---|---|---|
| 速览 overview | 「这个项目是干嘛的」「画个架构图」 | L0–L1 | 全景架构图 + 导读 + 术语表 + 入口页 |
| 深潜 deep-dive | 「讲讲 XX 模块怎么实现」「我要改 XX」 | L2–L3 | 2–4 张不同类型的图 + 导读 + 事实卡 |
| 完整 full | 「帮我完整学一下」「我要参与贡献」 | L0–L4 | 速览 + 2–3 个核心子系统深潜 + 贡献指南 + 学习路线图 |

理解一个项目分五步走，每一级只回答一个问题，且有过关标准：

| 级 | 问题 | 过关标准 |
|---|---|---|
| L0 认识 | 这是什么？ | 能向外行讲清项目用途 |
| L1 链路 | 怎么跑起来？ | 能复述一次请求经过的每一站 |
| L2 地图 | 代码在哪？ | 给一个功能名能指出模块 |
| L3 机制 | 为什么这样设计？ | 讲得清每步干什么、说得出一个权衡 |
| L4 贡献 | 我怎么改？ | 本地跑通、找到扩展点、完成第一个小改动 |

读者可从任意一级进入：贡献者走 L0 → L2 → L4，汇报 / 面试走 L0 → L1 → L3。

## 学习包长什么样

一个实际产出（对 [DeerFlow](https://github.com/bytedance/deer-flow) 的速览模式实测）：

```text
deer-flow-learn/
├── index.html            入口页：学习路线、链接、未覆盖项
├── facts.md              事实卡：带「文件:行号」出处的事实清单，兼作源码索引与术语表
├── 01-architecture.html  全景架构图（五层 + ①–⑨ 编号流转 + 时序面板 + 要点卡）
└── guide.html            导读：去掉源码标注，用普通话讲每步做什么、为什么
```

学习包是一组纯静态的 HTML 页面，双击就能在浏览器里看，不需要安装和构建。

**七种图型**，按「一张图只回答一个问题」选图：

| 图型 | 回答的问题 | 模板 |
|---|---|---|
| 分层架构图 | 项目分几层、层间怎么流转 | 有 |
| 模块地图 + 装配链 | 代码在哪、每个模块管什么、怎么被拼装 | 有 |
| 泳道时序图 | 一次调用跨模块的先后顺序 | 有 |
| 状态循环图 | 核心循环怎么转、何时退出 | 有 |
| 学习路线图 | 按什么顺序学、怎么算学会 | 有 |
| 数据流图 | 数据从哪来、在哪变形、存到哪 | 暂无，只有画法骨架 |
| 概念关系图 | 核心实体 / 概念之间什么关系 | 暂无，只有画法骨架 |

每张图固定三件套：图主体（编号箭头）+ 时序面板（逐条解释编号）+ 要点卡（三条必记结论）。

## 安装

前置要求：任意一款 AI 编程助手；Python 3.8+（仅审查脚本使用，标准库实现，无第三方依赖）。

技能本体只有四类通用文件：`SKILL.md`（入口）、`references/`（按需读的规范）、`assets/`（图模板）、`scripts/`（审查脚本），不绑定任何 agent 的私有机制。把仓库克隆进所用 agent 的技能目录，**目录名保持 `project-learn`**（Agent Skills 规范要求目录名与技能名一致）。

### 各 agent 的技能目录

| Agent | 用户级（全局可用） | 项目级（仅当前仓库） |
|---|---|---|
| Claude Code | `~/.claude/skills/project-learn` | `<项目>/.claude/skills/project-learn` |
| Codex | `~/.agents/skills/project-learn` | `<项目>/.agents/skills/project-learn` |
| Cursor | `~/.agents/skills/project-learn` 或 `~/.cursor/skills/project-learn` | `<项目>/.agents/skills/project-learn` 或 `<项目>/.cursor/skills/project-learn` |
| Gemini CLI | `~/.agents/skills/project-learn` 或 `~/.gemini/skills/project-learn` | `<项目>/.agents/skills/project-learn` 或 `<项目>/.gemini/skills/project-learn` |
| ZCode | `~/.agents/skills/project-learn` | `<项目>/.agents/skills/project-learn` |

除 Claude Code 外，上面四家都读取 `~/.agents/skills/`——这是 [Agent Skills 官方集成指南](https://agentskills.io/client-implementation/adding-skills-support)推荐的跨客户端通用目录，所以两条命令就能覆盖全部五家：

```bash
# Claude Code
git clone https://github.com/wzxsdf/project-learn.git ~/.claude/skills/project-learn

# Codex / Cursor / Gemini CLI / ZCode
git clone https://github.com/wzxsdf/project-learn.git ~/.agents/skills/project-learn
```

```powershell
# Windows PowerShell（~/.agents/skills/ 同理，换成 $env:USERPROFILE\.agents\skills\project-learn）
git clone https://github.com/wzxsdf/project-learn.git "$env:USERPROFILE\.claude\skills\project-learn"
```

Gemini CLI 也可以用自带的安装命令：

```bash
gemini skills install https://github.com/wzxsdf/project-learn.git --consent
```

重启或新开会话后，技能列表里出现 `project-learn` 即安装成功。其他支持 Agent Skills 的 agent 通常也扫描 `~/.agents/skills/`，以它的文档为准。

> 同名技能项目级优先于用户级。ZCode 还支持优先级更高的 `<项目>/.zcode/skills/`。

### 可选 · 安装模式技能（用独立名字直接指定模式）

主技能安装后，ZCode / Claude Code 里已经可以用 `/project-learn` 触发（技能会自动注册为同名斜杠命令）。如果你还想**用不同名字直接锁定模式**，运行安装脚本，把三个「模式入口」变体装到主技能旁边：

```bash
python <project-learn 所在路径>/scripts/install_variants.py                    # 默认装到 ~/.agents/skills
python <project-learn 所在路径>/scripts/install_variants.py --target ~/.claude/skills   # Claude Code
```

之后可用：`/project-learn-overview`（速览）、`/project-learn-deep-dive`（深潜）、`/project-learn-full`（完整）。变体是薄入口（各一个 SKILL.md），工作流仍读取主技能那份，不会重复维护；卸载用 `--remove`。Codex 里用 `$project-learn-full` 的提及写法，Cursor / Gemini CLI 按各变体的描述自动触发。

### 没有技能机制的 agent

任何能读文件的 AI 助手都能用。把仓库克隆到任意位置，对它说一句话，让它把技能文件当工作规范读：

```text
请完整阅读 <project-learn 克隆路径>/SKILL.md，把它作为严格执行的工作流；
其中引用的 references/*.md 按文件索引在对应步骤读取，相对路径以该目录为基准。
现在按这套流程分析 <目标项目路径>。
```

想长期生效，就在该 agent 的全局规则文件（`AGENTS.md` 等）里加一小节：

```markdown
## project-learn 工作流
当用户想理解 / 学习 / 上手一个代码项目时（如「帮我看看这个项目」「画个架构图」「讲讲 XX 模块怎么实现」），
读取 <project-learn 本地路径>/SKILL.md 并严格按其工作流执行；
引用的 references/*.md 按其中的文件索引在对应步骤读取。
```

### 开发模式

把仓库放在任意位置，在技能目录下建目录链接（Junction / symlink）指向它，改源码即时生效：

```powershell
# Windows PowerShell（Junction 不需要管理员权限）
New-Item -ItemType Junction -Path "$env:USERPROFILE\.agents\skills\project-learn" -Target "E:\path\to\project-learn"
```

## 使用

对 agent 说人话即可。支持技能自动触发的环境会自己加载；也可以用斜杠命令强制加载（如 Claude Code、ZCode 的 `/project-learn`，Codex 里输入 `$` 提及技能或用 `/skills` 查看）：

```text
/project-learn  帮我看看 E:\path\to\some-project        ← 自动选模式
```

装了模式技能（见[安装](#安装)）之后，还可以用独立名字直接锁定模式：

```text
/project-learn-overview  E:\path\to\some-project        ← 速览
/project-learn-deep-dive  some-project 的调度模块        ← 深潜
/project-learn-full  some-project，我想参与贡献          ← 完整
```

```text
帮我看看 E:\path\to\some-project 这个项目是干嘛的     ← 速览
讲讲 some-project 的调度模块是怎么实现的              ← 深潜
帮我完整学一下 some-project，我想参与贡献             ← 完整
```

学习包默认输出到**被学习项目的同级目录** `<项目名>-learn\`，不往被学习的仓库里写任何文件。

## 工作原理

1. **定目标**：从你的话里推断目的、关注点和深度，选定模式。
2. **侦察**：亲自读 README、顶层目录、依赖清单和入口，判断项目类型，确定「主链路」。
3. **分层探索**：派只读探索子代理（没有子代理时主代理自查）按清单收集事实，整理成**事实卡** `facts.md`。
4. **建模选图**：按要回答的问题选图型，给每条链路定一套编号（①–⑨）。
5. **出图**：基于模板生成 SVG 图，并用审查脚本检查几何缺陷，修到 PASS。
6. **写导读**：每张图配一章，去掉文件名和行号，用普通话讲每一步做什么、为什么。
7. **验收**：过事实、可读、视觉、交付四道门。
8. **交付**：生成入口页，按梯度排好阅读顺序。

先落盘事实卡再作图：图和导读只能引用事实卡，两者不会各说各话；任务很长、上下文被压缩之后也有据可查。

## 质量保障

- **事实卡先行**：探索代理先产出带出处的事实卡，图和导读只能引用它；查不到的写「未知」或「推测」，不编造。事实分四档记录，「读过代码」和「运行验证过」不混为一谈。
- **线型语义**：实线 = 调用 / 控制流，虚线 = 数据传递、回环或推测（看颜色细分），点线 = 静态装配；编号只表达阅读顺序，不是调用次数。图的含义不靠猜。
- **四道验收门**：事实门（抽查标注回源码逐字核对）、可读门（术语、编号贯通）、视觉门（几何审查）、交付门（链接与引用用脚本检查）。
- **几何审查脚本**：手写 SVG 坐标几乎必然出现文字溢出、箭头压字，脚本直接解析 SVG 计算：

```bash
python scripts/audit_svg.py <学习包目录>/*.html
```

检出文字溢出、文字重叠、线段穿字、超出画布、marker 未定义等六类缺陷，仅依赖标准库。

- **交付检查脚本**：交付门不再靠肉眼逐个点链接，脚本检查页面链接可达，并核对 `facts.md` 引用的「文件 : 行号」是否仍指向存在的文件、行号是否未漂移：

```bash
python scripts/check_package.py <学习包目录> --project <被学习项目根>
```

## 目录结构

```text
project-learn/
├── SKILL.md                    工作流 + 三种模式 + 文件索引（<500 行，渐进披露入口）
├── references/
│   ├── dimensions.md           六个分析维度、维度×梯度矩阵、按项目类型选主链路
│   ├── exploration.md          探索代理问题清单、事实卡格式、事实等级
│   ├── diagram-types.md        七种图型与选图决策
│   ├── diagram-style.md        视觉规范、尺寸换算公式、几何安全规则
│   ├── guide-writing.md        导读写法（脱源码、比喻、反模式）
│   └── acceptance.md           四道验收门清单
├── assets/
│   ├── layered-architecture.html   分层架构图模板
│   ├── module-map.html             模块地图 + 装配链模板
│   ├── swimlane-sequence.html      泳道时序图模板
│   ├── state-loop.html             状态循环图模板
│   ├── learning-roadmap.html       学习路线图模板
│   ├── guide.html                  导读模板
│   └── index.html                  学习包入口页模板
├── variants/                       模式技能（薄入口，指回主工作流）
│   ├── project-learn-overview/     速览模式 → /project-learn-overview
│   ├── project-learn-deep-dive/    深潜模式 → /project-learn-deep-dive
│   └── project-learn-full/         完整模式 → /project-learn-full
└── scripts/
    ├── audit_svg.py            SVG 几何审查（标准库实现）
    ├── check_package.py        交付检查：链接可达 + 引用行号未漂移（标准库实现）
    └── install_variants.py     把模式技能装到主技能旁边（标准库实现）
```

## 常见问题

**支持哪些 AI 编程助手？**
Claude Code、Codex、Cursor、Gemini CLI、ZCode 原生支持，装进各自的技能目录即可，见 [安装](#安装)。其他能读文件的 AI 助手也能用，让它把 `SKILL.md` 当工作规范读。环境没有子代理时，主代理会按同一份探索清单自查。

**支持哪些编程语言的项目？**
任何语言。方法论与语言无关——Web 服务看一次请求，CLI 看一次调用，库看一次 API 调用。

**会不会改动我的代码仓库？**
不会。学习包写到被学习项目的同级目录 `<项目名>-learn/`，被学习的仓库里不写任何文件。

**需要 Python 吗？**
只有 SVG 几何审查脚本需要 Python 3.8+，且只用标准库；其余步骤由 agent 直接读写文件完成。建议保留这一步：手写 SVG 坐标几乎必然出现文字溢出和箭头压字。

**和直接让 AI「分析一下这个项目」有什么区别？**
区别在流程是固定的，不靠运气：先事实卡后作图，每条主链路配一张带编号的图并且图、面板、导读共用同一套编号，内容按 L0–L4 分级并附过关自检，交付前过四道验收门。

**图里的内容靠谱吗？会不会是 AI 编的？**
每条事实进事实卡时都带出处（文件 : 行号）和等级，且「读过代码」和「运行验证过」分开记录：运行验证 > 已读源码 > 来自文档 > 推测。只有前两档能画成实线和确定的语气；推测项在图上用虚线或标注标出，并汇总到入口页的「未覆盖与推测」。交付前还会用脚本核对引用的行号是否仍在源码范围内，源码改动导致的行号漂移会被抓出来。

**完整模式要多久？**
完整模式要连续深潜 2–3 个子系统，通常要半小时以上；开工时会先用一句话说明所选模式和输出目录。

**输出是中文还是英文？**
规范和模板目前是中文写的。被分析的项目不限语言；英文会话下的产出效果还没有验证过，欢迎反馈。

**怎么分享给别人看？**
学习包是纯静态 HTML，可以直接部署到任意静态站点托管（如 GitHub Pages）。

## 参与贡献

欢迎提 issue 和 PR，尤其需要这几类：

- 数据流图、概念关系图目前只有画法骨架，缺模板；
- 深潜和完整模式的实测案例；
- 英文模板与多语言支持。

## 已验证范围

- ✅ 速览模式端到端（DeerFlow，独立上下文代理实测：侦察 → 出图 → 审查 → 导读 → 验收全流程）
- ✅ 审查脚本对 16 份真实图的回归（0 误报）+ 7 类植入缺陷的检出
- ✅ 交付检查脚本的链接与行号漂移检出（合成样例实测）
- ⏳ 深潜 / 完整模式、多代理并行探索路径待实测；模式技能变体与线型语义规范、事实四档在实际出图中的效果待回归

## English

**project-learn** is an open-source [Agent Skills](https://agentskills.io)-format skill. Point it at any codebase and your AI coding agent reads the code with a fixed methodology, then produces a **self-study learning package**: a layered architecture diagram, mechanism diagrams (swimlane sequence and state loop), a plain-language guide free of file-and-line noise, a fact sheet with source references, and a graded L0–L4 learning path.

- **Install** — clone into your agent's skills folder (the directory must be named `project-learn`):
  - Claude Code: `git clone https://github.com/wzxsdf/project-learn.git ~/.claude/skills/project-learn`
  - Codex / Cursor / Gemini CLI / ZCode: `git clone https://github.com/wzxsdf/project-learn.git ~/.agents/skills/project-learn`
- **Use** — just ask in plain words: "Help me understand this project", "Explain how the scheduling module works", "Draw an architecture diagram of this repo". Three modes: overview (L0–L1), deep-dive (L2–L3), full (L0–L4). In Claude Code / ZCode the skill is also available as `/project-learn`; run `scripts/install_variants.py` to additionally get `/project-learn-overview`, `/project-learn-deep-dive` and `/project-learn-full` (thin entry skills that reuse the same workflow).
- **Output** — static HTML pages written to a sibling folder `<project>-learn/`. Your repository is never modified.
- **Requirements** — any AI coding agent. Python 3.8+ is needed only by the SVG audit script (standard library only).
- **Language note** — the skill's instructions and templates are currently written in Chinese. It works on codebases in any programming language; output quality in English-language sessions has not been verified yet.

See [安装](#安装) for other agents and [常见问题](#常见问题) for details (both in Chinese).

## License

[MIT](LICENSE)
