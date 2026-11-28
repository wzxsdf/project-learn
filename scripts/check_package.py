#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""学习包交付检查：链接可达 + 引用行号未漂移（仅依赖标准库）。

验收的「交付门」工具。几何问题由 audit_svg.py 负责，本脚本负责剩下两类
无法靠肉眼保证的问题：
  links      每个 HTML / Markdown 里的本地 href / src 指向的文件是否存在，
             页内锚点（#id）在目标页面里是否存在
  citations  facts.md 里「路径:行号」引用的源码文件是否存在、行号是否还在
             文件范围内——源码改动导致的行号漂移靠它抓出来

用法：
  python check_package.py <学习包目录> [--project <被学习项目根>] [--quiet]

  --project 给出时校验引用（文件存在 + 行号范围）；不给时跳过引用校验并提示。
  学习包目录下所有 .html 和 .md 都会被检查（assets/ 子目录也包含）。

退出码：0 全部通过（WARNING 不影响）；1 存在缺陷；2 用法或读取错误。

只检查本地路径；http(s)、data、mailto、javascript 一律跳过。引用校验只看
源码后缀（.py/.go/.js/.ts/.java/...），不含 .md/.html，避免把学习包自身
文件误当源码。绝对路径的引用若文件不存在降为 WARNING（可能来自另一台机器）。
"""

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

# 视为源码的扩展名（引用校验用；刻意不含 .md / .html）
SOURCE_EXT = {
    ".py", ".go", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs",
    ".java", ".kt", ".scala", ".rs", ".rb", ".php", ".c", ".h",
    ".cpp", ".hpp", ".cc", ".cs", ".swift", ".m", ".mm", ".sh",
    ".sql", ".yaml", ".yml", ".json", ".toml", ".ini", ".cfg",
}

ATTR_RE = re.compile(r"\b(href|src)\s*=\s*[\"']([^\"']+)[\"']", re.I)
ID_RE = re.compile(r"\b(?:id|name)\s*=\s*[\"']([^\"']+)[\"']", re.I)
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
# 「路径 : 行号」，容许冒号前后有空格；路径须带源码扩展名
CITE_RE = re.compile(
    r"([A-Za-z0-9_.\-][A-Za-z0-9_.\-/ \\]*?\.[A-Za-z]{1,4})\s*:\s*(\d+)"
)

SKIP_SCHEMES = ("http://", "https://", "data:", "mailto:", "javascript:")


def is_skip(url):
    low = url.lower().strip()
    return any(low.startswith(s) for s in SKIP_SCHEMES)


def collect_files(root):
    paths = sorted(root.rglob("*"))
    return [p for p in paths if p.is_file() and p.suffix.lower() in (".html", ".md")]


def read_text(path):
    return path.read_text(encoding="utf-8", errors="replace")


def check_links(path, text, ids_by_file, failures, warnings):
    """检查单个文件里的本地链接。ids_by_file: 相对路径字符串 -> id 集合"""
    base = path.parent
    urls = [m.group(2) for m in ATTR_RE.finditer(text)]
    if path.suffix.lower() == ".md":
        urls += [m.group(1) for m in MD_LINK_RE.finditer(text)]
    for url in urls:
        url = url.strip()
        if not url or is_skip(url):
            continue
        if url.startswith("#"):
            target_ids = ids_by_file.get(str(path.relative_to(base)), None)
            anchor = unquote(url[1:])
            if anchor and target_ids is not None and anchor not in target_ids:
                failures.append(f"{path.name}: 页内锚点 #{anchor} 不存在")
            continue
        parsed = urlparse(url)
        if parsed.scheme:
            continue
        frag = unquote(parsed.fragment) if parsed.fragment else None
        rel = unquote(parsed.path).lstrip("/")
        if not rel:
            continue
        target = base / rel.replace("\\", "/")
        if not target.exists():
            failures.append(f"{path.name}: 链接目标不存在 -> {url}")
            continue
        if frag:
            key = str(target.relative_to(base))
            target_ids = ids_by_file.get(key)
            if target_ids is not None and frag not in target_ids:
                failures.append(f"{path.name}: 锚点 #{frag} 在 {rel} 里不存在")


def check_citations(md_files, project, failures, warnings):
    """检查 facts.md 等文件里「路径:行号」引用的源码文件与行号范围"""
    checked = 0
    for path in md_files:
        text = read_text(path)
        for m in CITE_RE.finditer(text):
            raw, line_no = m.group(1).strip(), int(m.group(2))
            if Path(raw).suffix.lower() not in SOURCE_EXT:
                continue
            candidate = Path(raw.replace("\\", "/"))
            if candidate.is_absolute() or (len(raw) > 1 and raw[1] == ":"):
                src = candidate
                abs_fail_as = warnings
            else:
                src = project / candidate
                abs_fail_as = failures
            checked += 1
            if not src.exists():
                abs_fail_as.append(f"{path.name}: 引用文件不存在 -> {raw}:{line_no}")
                continue
            try:
                n_lines = sum(1 for _ in src.open(encoding="utf-8", errors="replace"))
            except OSError as e:
                warnings.append(f"{path.name}: 无法读取 {raw}（{e.__class__.__name__}）")
                continue
            if line_no < 1 or line_no > n_lines:
                failures.append(
                    f"{path.name}: 行号漂移 -> {raw}:{line_no}"
                    f"（该文件只有 {n_lines} 行，源码可能已变更）"
                )
    return checked


def main(argv=None):
    ap = argparse.ArgumentParser(description="学习包交付检查（链接 + 引用行号）")
    ap.add_argument("package", help="学习包输出目录")
    ap.add_argument("--project", help="被学习项目的根目录（开启引用校验）")
    ap.add_argument("--quiet", action="store_true", help="只输出问题和结果")
    args = ap.parse_args(argv)

    root = Path(args.package)
    if not root.is_dir():
        print(f"[ERROR] 目录不存在: {root}")
        return 2
    if args.project and not Path(args.project).is_dir():
        print(f"[ERROR] 项目根不存在: {args.project}")
        return 2

    files = collect_files(root)
    if not files:
        print(f"[WARN] {root} 里没有 .html / .md 文件")
        return 0

    base = root
    ids_by_file = {}
    for p in files:
        key = str(p.relative_to(base))
        ids_by_file[key] = set(m.group(1) for m in ID_RE.finditer(read_text(p)))

    failures, warnings = [], []
    for p in files:
        check_links(p, read_text(p), ids_by_file, failures, warnings)

    md_files = [p for p in files if p.suffix.lower() == ".md"]
    if args.project:
        n = check_citations(md_files, Path(args.project), failures, warnings)
        if not args.quiet:
            print(f"[INFO] 引用校验：{n} 处「路径:行号」")
    else:
        if not args.quiet:
            print("[INFO] 未给 --project，跳过引用校验（只查链接）")

    for f in failures:
        print(f"[FAIL] {f}")
    for w in warnings:
        print(f"[WARN] {w}")

    n_html = sum(1 for p in files if p.suffix.lower() == ".html")
    status = "FAIL" if failures else "PASS"
    print(f"[{status}] {len(files)} 个文件（HTML {n_html}），"
          f"缺陷 {len(failures)}，警告 {len(warnings)}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
