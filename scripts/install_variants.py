#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 variants/ 里的模式技能安装到技能目录（仅依赖标准库）。

主技能 `project-learn` 安装后，在 ZCode / Claude Code 里已经可以用
/project-learn 触发。本脚本把三个「模式入口」变体复制到主技能旁边，
让用户能用独立的名字直接指定模式：

  /project-learn-overview   速览模式（L0–L1）
  /project-learn-deep-dive  深潜模式（L2–L3）
  /project-learn-full       完整模式（L0–L4）

变体是薄入口：只含触发描述和指回 `../project-learn/SKILL.md` 的指针，
所以必须与主技能并排安装在同一个技能目录下（脚本会校验并提示）。

用法：
  python install_variants.py [--target <技能根目录>] [--remove]

  --target 默认 ~/.agents/skills；Claude Code 用户传 ~/.claude/skills。
  --remove 卸载三个模式技能（不动主技能）。

git pull 更新仓库后重跑一次即可刷新变体。
"""

import argparse
import shutil
import sys
from pathlib import Path

VARIANTS = [
    "project-learn-overview",
    "project-learn-deep-dive",
    "project-learn-full",
]

REPO = Path(__file__).resolve().parent.parent


def variants_source():
    src = REPO / "variants"
    missing = [v for v in VARIANTS if not (src / v / "SKILL.md").is_file()]
    if missing:
        print(f"[ERROR] 仓库 variants/ 缺少: {', '.join(missing)}（请在仓库内运行）")
        sys.exit(2)
    return src


def install(target):
    src = variants_source()
    main_skill = target / "project-learn" / "SKILL.md"
    if not main_skill.is_file():
        print(
            f"[WARN] {target} 下没找到主技能 project-learn/SKILL.md。\n"
            f"       变体通过 ../project-learn/ 找主技能，请先把仓库克隆/安装为\n"
            f"       {target / 'project-learn'}，再重跑本脚本。"
        )
    for name in VARIANTS:
        dest = target / name
        shutil.copytree(src / name, dest, dirs_exist_ok=True)
        print(f"[OK]   已安装 {dest}")
    print(
        "\n完成。重启或新开会话后可用："
        + "、".join(f"/{v}" for v in VARIANTS)
        + "\n（Codex 里用 $project-learn-overview 的提及写法；"
        "Cursor / Gemini CLI 按描述自动触发）"
    )


def remove(target):
    for name in VARIANTS:
        dest = target / name
        if dest.is_dir():
            shutil.rmtree(dest)
            print(f"[OK]   已卸载 {dest}")
        else:
            print(f"[SKIP] 不存在，跳过 {dest}")
    print("\n主技能 project-learn 未受影响。")


def main(argv=None):
    ap = argparse.ArgumentParser(description="安装 / 卸载 project-learn 的模式技能")
    ap.add_argument("--target", help="技能根目录，默认 ~/.agents/skills")
    ap.add_argument("--remove", action="store_true", help="卸载模式技能")
    args = ap.parse_args(argv)

    if args.target:
        target = Path(args.target).expanduser()
    else:
        target = Path.home() / ".agents" / "skills"

    if not REPO.joinpath("SKILL.md").is_file():
        print(f"[ERROR] 请在 project-learn 仓库内运行本脚本（当前仓库根: {REPO}）")
        return 2
    target.mkdir(parents=True, exist_ok=True)
    (remove if args.remove else install)(target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
