---
name: project-learn-deep-dive
description: |
  让 AI 讲透一个项目的某个模块或机制：project-learn 的深潜模式入口，产出模块地图 + 状态循环图 / 泳道时序图等 2–4 张图 + 导读 + 事实卡（L2–L3）。Use when the user asks how a specific part of a codebase works or plans to modify it: 「讲讲 XX 模块怎么实现」「XX 是怎么跑起来的」「这个状态的流转逻辑是什么」「我要改 XX」。不是要快速了解整个项目时用这个。
---

这是 project-learn 的**深潜模式**固定入口。执行方式：

1. 读取本文件同级目录下 `../project-learn/SKILL.md`（即与本技能并排安装的主技能），把它作为严格执行的工作流。
2. 跳过该工作流 ① 里的模式判断，**固定为深潜 deep-dive 模式**：覆盖 L2–L3，产出 2–4 张不同类型的图 + 导读 + 事实卡。深潜对象是用户消息里点名的模块或子系统；没有点名时先问一句再开工。
3. 深潜前先确认目标项目的全景事实（读主技能 ② 侦察或已有学习包的 `facts.md`），避免子系统选错或主链路判断偏差。
4. 其余全部遵循主技能：事实卡先行、出图与几何审查、验收四道门、交付格式。工作流里引用的 `references/*.md` 和 `assets/*.html`、`scripts/*.py` 的相对路径以 `../project-learn/` 为基准。
