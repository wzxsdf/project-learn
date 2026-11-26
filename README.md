# project-learn

> 让 AI 把一个陌生的代码项目读成「能自学」的学习包，而不是一份晦涩的分析报告。

一个 [ZCode](https://github.com/cline/zcode) skill。给它一个项目路径，它按固定的方法论阅读代码，产出**带图、分梯度、可自查**的学习包：全景架构图、核心机制图、去掉源码标注的导读、带行号索引的事实卡和入口页。

适合场景：接手开源项目、入职熟悉代码库、准备贡献 PR、要给别人讲清楚一个系统。

## 为什么需要它

直接让 AI「看项目写报告」，产出通常有四种毛病。本 skill 的规则逐条对应：

| 症状 | 根因 | 对策 |
|---|---|---|
| 上来就列目录树 | 读者没有地图 | 先出全景架构图 |
| 术语不解释 | 第二段就读不下去 | 术语表 + 导读里先定义再使用 |
| 只有文字没有图 | 链路在脑子里拼不起来 | 每条主链路配一张带编号的图 |
| 读完不知道自己会不会 | 没有过关标准 | 每级梯度附过关自检 |

## 三种模式

| 模式 | 你会说 | 覆盖梯度 | 产出 |
|---|---|---|---|
| 速览 overview | 「这个项目是干嘛的」「画个架构图」 | L0–L1 | 全景架构图 + 导读 + 术语表 + 入口页 |
| 深潜 deep-dive | 「讲讲 XX 模块怎么实现」「我要改 XX」 | L2–L3 | 2–4 张不同类型的图 + 导读 + 事实卡 |
| 完整 full | 「帮我完整学一下」「我要参与贡献」 | L0–L4 | 速览 + 2–3 个核心子系统深潜 + 贡献指南 + 学习路线图 |

## 五级学习梯度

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

图型库共七种（分层架构图、模块地图、泳道时序图、状态循环图、学习路线图、数据流图、概念关系图），按「一张图只回答一个问题」选图。每张图固定三件套：图主体（编号箭头）+ 时序面板（逐条解释编号）+ 要点卡（三条必记结论）。

## 安装

前置要求：[ZCode](https://github.com/cline/zcode)（CLI 或桌面版）；Python 3.8+（仅审查脚本使用，标准库实现，无第三方依赖）。

### 方式一 · 克隆到用户技能目录（推荐）

```bash
# Windows（PowerShell / Git Bash）
git clone https://github.com/wzxsdf/project-learn.git "$USERPROFILE/.agents/skills/project-learn"

# macOS / Linux
git clone https://github.com/wzxsdf/project-learn.git ~/.agents/skills/project-learn
```

重启 ZCode 后，技能列表里出现 `project-learn` 即安装成功。

### 方式二 · 项目级安装（只在某个仓库可用）

```bash
git clone https://github.com/wzxsdf/project-learn.git <项目>/.agents/skills/project-learn
```

### 方式三 · 开发模式（改源码即时生效）

把仓库放在任意位置，在 `~/.agents/skills/` 下建目录链接（Junction / symlink）指向它：

```powershell
# Windows PowerShell（管理员无需，Junction 不需要特权）
New-Item -ItemType Junction -Path "$env:USERPROFILE\.agents\skills\project-learn" -Target "E:\path\to\project-learn"
```

> 目录优先级：项目级 `.zcode/skills` > 项目级 `.agents/skills` > 用户级 `~/.agents/skills`。同名时高优先级覆盖。

## 使用

对 ZCode 说人话即可自动触发：

```text
帮我看看 E:\path\to\some-project 这个项目是干嘛的     ← 速览
讲讲 some-project 的调度模块是怎么实现的              ← 深潜
帮我完整学一下 some-project，我想参与贡献             ← 完整
```

也可以用 `/project-learn` 强制加载。

学习包默认输出到**被学习项目的同级目录** `<项目名>-learn\`，不往被学习的仓库里写任何文件。

## 质量保障

- **事实卡先行**：探索代理先产出带出处的事实卡，图和导读只能引用它；查不到的写「未知」或「推测」，不编造。
- **四道验收门**：事实门（抽查标注回源码逐字核对）、可读门（术语、编号贯通）、视觉门（几何审查）、交付门（链接可达）。
- **几何审查脚本**：手写 SVG 坐标几乎必然出现文字溢出、箭头压字，脚本直接解析 SVG 计算：

```bash
python scripts/audit_svg.py <学习包目录>/*.html
```

检出文字溢出、文字重叠、线段穿字、超出画布、marker 未定义等六类缺陷，仅依赖标准库。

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
└── scripts/
    └── audit_svg.py            SVG 几何审查（标准库实现）
```

## 已验证范围

- ✅ 速览模式端到端（DeerFlow，独立上下文代理实测：侦察 → 出图 → 审查 → 导读 → 验收全流程）
- ✅ 审查脚本对 16 份真实图的回归（0 误报）+ 7 类植入缺陷的检出
- ⏳ 深潜 / 完整模式、多代理并行探索路径待实测

## License

[MIT](LICENSE)
