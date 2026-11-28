---
name: project-learn-overview
description: |
  让 AI 快速搞懂一个陌生项目「是什么」：project-learn 的速览模式入口，产出全景架构图 + 通俗导读 + 术语表 + 入口页（L0–L1），不深潜源码细节。Use when the user wants a quick understanding of a codebase: 「这个项目是干嘛的」「帮我看看这个项目」「这是个什么项目」「画个架构图」「快速了解一下这个 repo」— and wants it fast, without deep source diving.
---

这是 project-learn 的**速览模式**固定入口。执行方式：

1. 读取本文件同级目录下 `../project-learn/SKILL.md`（即与本技能并排安装的主技能），把它作为严格执行的工作流。
2. 跳过该工作流 ① 里的模式判断，**固定为速览 overview 模式**：覆盖 L0–L1，产出全景架构图 + 导读 + 术语表 + 入口页；不深潜子系统、不画机制图。
3. 其余全部遵循主技能：侦察、事实卡先行、出图与几何审查、验收四道门、交付格式。工作流里引用的 `references/*.md` 和 `assets/*.html`、`scripts/*.py` 的相对路径以 `../project-learn/` 为基准。
4. 目标项目路径取用户消息里给出的路径；没有时先问一句再开工。
