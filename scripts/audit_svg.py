#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""手写 SVG 架构图的几何审查（仅依赖标准库）。

手写坐标几乎必然出现四类问题：文字溢出卡片、文字互相重叠、箭头压字、元素超出画布。
这些缺陷靠肉眼和模型读图都不可靠，本脚本直接解析 SVG 做计算。

检查项：
  parse    SVG 是否为合法 XML
  marker   url(#id) 引用的 marker 是否都在 <defs> 里定义；id 是否重复
  overflow 文字是否超出它所在的矩形（卡片 / 色带 / 标签衬底）
  overlap  两个文字的墨迹框是否相交
  through  线段（箭头 / 生命线 / 绕行折线）是否穿过文字，且没有被后画的不透明矩形盖住
  outside  元素是否超出 viewBox
  提示     空的 <text>、字号小于 9、文字贴着容器边缘、位于不支持的变换之下的元素

支持的写法：
  <text> 与 <tspan>（带 x / y / dy 的 tspan 视为单独一行）
  transform="translate(...) rotate(...)"（scale / matrix / skew 之下的元素跳过并提示）
  font-size / text-anchor / font-weight 的继承与 style="font-size:12px"
  <line> <polyline> <polygon> <path>（曲线按弦近似）

用法：
  python audit_svg.py FILE.html [FILE.html ...] [--quiet]

退出码：0 全部通过（纯文字页面也算通过）；1 存在缺陷；2 文件或解析错误。

文字宽度是估算值（中日韩字符约等于字号，拉丁字符约 0.55 倍字号），偏保守，
所以脚本报 PASS 基本可以放心；报缺陷时请回到源码确认。
"""

import argparse
import html
import math
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

XML_ENTITIES = {"amp", "lt", "gt", "quot", "apos"}

# 拉丁标点的实际宽度（相对字号），比统一按 0.55 估算更准。
NARROW = {
    " ": 0.28, ".": 0.3, ",": 0.3, ":": 0.3, ";": 0.3, "!": 0.35, "?": 0.5,
    "'": 0.3, "`": 0.3, "|": 0.3, "(": 0.4, ")": 0.4, "[": 0.35, "]": 0.35,
    "{": 0.4, "}": 0.4, "/": 0.4, "\\": 0.4, "-": 0.4, "_": 0.5,
    "*": 0.5, "=": 0.6, "+": 0.6, "<": 0.6, ">": 0.6, '"': 0.4,
    # 中日韩字体里宽度为「不定」的常用符号
    "·": 0.35, "•": 0.45, "–": 0.6,
}

NUM = r"-?\d*\.?\d+(?:[eE]-?\d+)?"


def char_width(ch, fs):
    if ch in NARROW:
        return NARROW[ch] * fs
    if unicodedata.combining(ch):
        return 0.0
    # W/F/A（全角、宽、不定）在微软雅黑等中文字体里都占一个字宽
    if unicodedata.east_asian_width(ch) in ("W", "F", "A"):
        return fs
    if ch.isupper():
        return 0.66 * fs
    return 0.55 * fs


def text_width(s, fs, bold=False):
    w = sum(char_width(c, fs) for c in s)
    return w * 1.05 if bold else w


def fix_entities(svg):
    """HTML 里允许 &nbsp; 之类的命名实体，XML 不允许，先换成字符。"""

    def repl(m):
        return m.group(0) if m.group(1) in XML_ENTITIES else html.unescape(m.group(0))

    return re.sub(r"&([a-zA-Z][a-zA-Z0-9]*);", repl, svg)


def first_num(s, default=0.0):
    m = re.search(NUM, s or "")
    return float(m.group(0)) if m else default


def parse_font_size(s, inherited):
    return first_num(s, inherited) if s else inherited


def style_prop(el, name):
    m = re.search(r"(?:^|;)\s*%s\s*:\s*([^;]+)" % re.escape(name), el.get("style", ""))
    return m.group(1).strip() if m else None


def own(el, name):
    """属性优先，其次 style 行内样式。"""
    return el.get(name, style_prop(el, name))


def is_bold(v):
    return v is not None and v.strip() in ("bold", "bolder", "600", "700", "800", "900")


def parse_points(attr):
    nums = [float(v) for v in re.findall(NUM, attr or "")]
    return list(zip(nums[0::2], nums[1::2]))


def parse_transform(attr):
    """返回 (dx, dy, rotate, 完全支持)。rotate 为 (角度, cx, cy) 或 None。"""
    if not attr:
        return 0.0, 0.0, None, True
    dx = dy = 0.0
    rot = None
    ok = True
    for name, args in re.findall(r"([A-Za-z]+)\s*\(([^)]*)\)", attr):
        nums = [float(v) for v in re.findall(NUM, args)]
        if name == "translate" and nums:
            dx += nums[0]
            dy += nums[1] if len(nums) > 1 else 0.0
        elif name == "rotate" and nums and rot is None:
            rot = (nums[0], nums[1] if len(nums) > 1 else 0.0, nums[2] if len(nums) > 2 else 0.0)
        else:
            ok = False
    return dx, dy, rot, ok


def parse_path(d):
    """把 path 的 d 解析成折线段，曲线按弦近似。"""
    tokens = re.findall(r"[A-Za-z]|" + NUM, d or "")
    segs, cur, start, cmd, i = [], None, None, None, 0

    def put(x, y, relative):
        if relative and cur:
            x, y = cur[0] + x, cur[1] + y
        if cur:
            segs.append((cur, (x, y)))
        return (x, y)

    while i < len(tokens):
        tok = tokens[i]
        if tok.isalpha():
            cmd = tok
            i += 1
            if cmd in "Zz" and cur and start:
                segs.append((cur, start))
                cur = start
            continue
        relative = cmd.islower() if cmd else False
        try:
            if cmd in "Mm":
                x, y = float(tokens[i]), float(tokens[i + 1])
                i += 2
                if relative and cur:
                    x, y = cur[0] + x, cur[1] + y
                cur = start = (x, y)  # M 开启新子路径，不连线
                cmd = "L" if cmd == "M" else "l"
            elif cmd in "Ll":
                x, y = float(tokens[i]), float(tokens[i + 1])
                i += 2
                cur = put(x, y, relative)
            elif cmd in "Hh":
                x = float(tokens[i])
                i += 1
                cur = put(x, cur[1] if cur else 0.0, relative)
            elif cmd in "Vv":
                y = float(tokens[i])
                i += 1
                cur = put(cur[0] if cur else 0.0, y, relative)
            elif cmd in "CcSsQqTtAa":
                n = 7 if cmd in "Aa" else (6 if cmd in "CcSs" else 4)
                nums = [float(v) for v in tokens[i:i + n]]
                if len(nums) < n:
                    break
                i += n
                cur = put(nums[-2], nums[-1], relative)
            else:
                break
        except (ValueError, IndexError):
            break
    return segs


def rotate_box(box, ang, cx, cy):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    x0, y0, x1, y1 = box
    pts = [(x, y) for x in (x0, x1) for y in (y0, y1)]
    rot = [((x - cx) * ca - (y - cy) * sa + cx, (x - cx) * sa + (y - cy) * ca + cy) for x, y in pts]
    xs, ys = [p[0] for p in rot], [p[1] for p in rot]
    return [min(xs), min(ys), max(xs), max(ys)]


def is_opaque(el):
    fill = el.get("fill")
    if fill is None or fill == "none":
        return False
    if first_num(el.get("opacity"), 1.0) < 0.9:
        return False
    m = re.match(r"#[0-9a-fA-F]{6}([0-9a-fA-F]{2})$", fill)
    if m and int(m.group(1), 16) < 230:
        return False
    if fill.startswith("rgba"):
        if first_num(fill.rstrip(")").split(",")[-1], 1.0) < 0.9:
            return False
    return True


def text_runs(el, dx, dy, fs, anchor, weight):
    """把 <text> 拆成若干行：带定位的 <tspan> 各算一行，其余接到上一行。"""
    a = el.attrib
    cx = first_num(a.get("x")) + dx
    cy = first_num(a.get("y")) + first_num(a.get("dy")) + dy
    runs = []
    if (el.text or "").strip():
        runs.append([cx, cy, el.text.strip(), fs, anchor, weight])
    for child in el:
        if child.tag.split("}")[-1] != "tspan":
            continue
        ca = child.attrib
        cfs = parse_font_size(own(child, "font-size"), fs)
        canchor = own(child, "text-anchor") or anchor
        cweight = own(child, "font-weight") or weight
        content = "".join(child.itertext()).strip()
        if "x" in ca or "y" in ca or "dy" in ca:
            cx = first_num(ca.get("x"), cx - dx) + dx
            cy = cy + first_num(ca.get("dy"))
            if "y" in ca:
                cy = first_num(ca.get("y")) + dy
            runs.append([cx, cy, content, cfs, canchor, cweight])
        elif runs:
            runs[-1][2] += content
        else:
            runs.append([cx, cy, content, cfs, canchor, cweight])
    if not any(r[2] for r in runs):
        return [[cx, cy, "", fs, anchor, weight]]
    return [r for r in runs if r[2]]


def collect(root):
    """按文档顺序（即绘制顺序）收集元素，返回 (元素列表, 跳过的元素数)。"""
    items = []
    state = {"idx": 0, "skipped": 0}

    def walk(el, dx, dy, rot, ok, hidden, fs, anchor, weight):
        tag = el.tag.split("}")[-1]
        a = el.attrib
        if tag == "defs":
            return
        idx = state["idx"]
        state["idx"] += 1

        def emit(item):
            if hidden or not ok:
                state["skipped"] += 1
                return
            item["idx"] = idx
            items.append(item)

        if a.get("display") == "none" or a.get("visibility") == "hidden":
            hidden = True
        tdx, tdy, trot, tok = parse_transform(a.get("transform"))
        if not tok:
            ok = False
        dx, dy = dx + tdx, dy + tdy
        if trot is not None:
            if rot is None:
                rot = (trot[0], trot[1] + dx, trot[2] + dy)
            else:
                ok = False  # 嵌套旋转
        elif rot is not None and (tdx or tdy):
            ok = False  # 旋转组内再平移，位置不准
        fs = parse_font_size(own(el, "font-size"), fs)
        anchor = own(el, "text-anchor") or anchor
        weight = own(el, "font-weight") or weight

        if tag == "rect" and a.get("width") and a.get("height"):
            emit({"kind": "rect", "x": first_num(a.get("x")) + dx, "y": first_num(a.get("y")) + dy,
                  "w": first_num(a.get("width")), "h": first_num(a.get("height")), "el": el})
        elif tag == "text":
            for x, y, content, tfs, tanchor, tweight in text_runs(el, dx, dy, fs, anchor, weight):
                emit({"kind": "text", "x": x, "y": y, "fs": tfs, "anchor": tanchor, "rot": rot,
                      "content": content, "w": text_width(content, tfs, is_bold(tweight))})
        elif tag == "line":
            emit({"kind": "seg", "p": [(first_num(a.get("x1")) + dx, first_num(a.get("y1")) + dy),
                                       (first_num(a.get("x2")) + dx, first_num(a.get("y2")) + dy)]})
        elif tag in ("polyline", "polygon"):
            pts = parse_points(a.get("points"))
            if tag == "polygon" and len(pts) > 2:
                pts = pts + [pts[0]]
            for p, q in zip(pts, pts[1:]):
                emit({"kind": "seg", "p": [(p[0] + dx, p[1] + dy), (q[0] + dx, q[1] + dy)]})
        elif tag == "path":
            for p, q in parse_path(a.get("d")):
                emit({"kind": "seg", "p": [(p[0] + dx, p[1] + dy), (q[0] + dx, q[1] + dy)]})
        elif tag in ("circle", "ellipse"):
            rx = first_num(a.get("r"), first_num(a.get("rx")))
            ry = first_num(a.get("r"), first_num(a.get("ry")))
            cx, cy = first_num(a.get("cx")) + dx, first_num(a.get("cy")) + dy
            emit({"kind": "shape", "box": [cx - rx, cy - ry, cx + rx, cy + ry]})
        for child in el:
            walk(child, dx, dy, rot, ok, hidden, fs, anchor, weight)

    walk(root, 0.0, 0.0, None, True, False, 16.0, "start", None)
    return items, state["skipped"]


def text_box(t):
    x0 = t["x"] - t["w"] / 2 if t["anchor"] == "middle" else (t["x"] - t["w"] if t["anchor"] == "end" else t["x"])
    box = [x0, t["y"] - 0.9 * t["fs"], x0 + t["w"], t["y"] + 0.22 * t["fs"]]
    if t["rot"]:
        box = rotate_box(box, *t["rot"])
    return box


def container_of(t, box, rects):
    """文字锚点所在的最小矩形，视为它的容器（卡片 / 色带 / 衬底）。"""
    ax = (box[0] + box[2]) / 2 if t["rot"] else t["x"]
    ay = (box[1] + box[3]) / 2 if t["rot"] else t["y"]
    best = None
    for r in rects:
        if r["x"] <= ax <= r["x"] + r["w"] and r["y"] <= ay <= r["y"] + r["h"]:
            if best is None or r["w"] * r["h"] < best["w"] * best["h"]:
                best = r
    return best


def seg_hits_box(seg, box, tol):
    x0, y0, x1, y1 = box[0] + tol, box[1] + tol, box[2] - tol, box[3] - tol
    if x0 > x1 or y0 > y1:
        return False
    (ax, ay), (bx, by) = seg["p"]

    def inside(x, y):
        return x0 <= x <= x1 and y0 <= y <= y1

    if inside(ax, ay) or inside(bx, by):
        return True

    def cross(px, py, qx, qy):
        d1 = (bx - ax) * (py - ay) - (by - ay) * (px - ax)
        d2 = (bx - ax) * (qy - ay) - (by - ay) * (qx - ax)
        d3 = (qx - px) * (ay - py) - (qy - py) * (ax - px)
        d4 = (qx - px) * (by - py) - (qy - py) * (bx - px)
        return (d1 > 0) != (d2 > 0) and (d3 > 0) != (d4 > 0)

    return any(cross(px, py, qx, qy) for px, py, qx, qy in
               ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)))


def overlap(a, b):
    return min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])


def where(text, x, y):
    return '"%s" (x=%s, y=%s)' % (text[:22] + ("…" if len(text) > 22 else ""), x, y)


def audit_svg(root, viewbox):
    defects, nits = [], []
    items, skipped = collect(root)
    if skipped:
        nits.append("%d 个元素位于不支持的变换之下（scale / matrix / skew、嵌套旋转、旋转组内平移），未做几何检查" % skipped)
    rects = [i for i in items if i["kind"] == "rect"]
    texts = [i for i in items if i["kind"] == "text"]
    segs = [i for i in items if i["kind"] == "seg"]
    shapes = [i for i in items if i["kind"] == "shape"]
    vx, vy, vw, vh = viewbox
    vb = [vx, vy, vx + vw, vy + vh]

    ids = {}
    refs = set()
    for el in root.iter():
        for value in el.attrib.values():
            refs.update(re.findall(r"url\(#([^)]+)\)", value))
        if el.get("id"):
            ids[el.get("id")] = ids.get(el.get("id"), 0) + 1
    for ref in sorted(refs - set(ids)):
        defects.append("marker  url(#%s) 没有对应的 <marker> 定义" % ref)
    for name, count in ids.items():
        if count > 1:
            defects.append("marker  id \"%s\" 重复定义 %d 次" % (name, count))

    boxes = []
    for t in texts:
        if not t["content"]:
            nits.append("空的 <text>（x=%s, y=%s）" % (t["x"], t["y"]))
            continue
        if t["fs"] < 9:
            nits.append("字号 %.1f 偏小 %s" % (t["fs"], where(t["content"], t["x"], t["y"])))
        boxes.append((t, text_box(t)))

    for t, box in boxes:
        c = container_of(t, box, rects)
        t["container"] = c
        limits = [c["x"], c["y"], c["x"] + c["w"], c["y"] + c["h"]] if c else vb
        over = [limits[0] - box[0], limits[1] - box[1], box[2] - limits[2], box[3] - limits[3]]
        if c and min(-v for v in over) < 5:
            nits.append("贴边（与容器边缘不到 5px）%s" % where(t["content"], t["x"], t["y"]))
        for amount, side in zip(over, ("左", "上", "右", "下")):
            if amount > 0:
                defects.append("overflow %s 超出%s %s 侧 %.0fpx  (x=%s, y=%s)" %
                               (where(t["content"], t["x"], t["y"]), "容器" if c else "画布", side, amount, t["x"], t["y"]))
                break

    for i, (ta, ba) in enumerate(boxes):
        for tb, bb in boxes[i + 1:]:
            ow, oh = overlap(ba, bb)
            if ow > 0 and oh > 0:
                defects.append("overlap %s 与 (x=%s, y=%s) 的文字重叠 %.0f×%.0fpx" %
                               (where(ta["content"], ta["x"], ta["y"]), tb["x"], tb["y"], ow, oh))

    for seg in segs:
        for t, box in boxes:
            if not seg_hits_box(seg, box, 0.5):
                continue
            c = t.get("container")
            # 文字所在的容器如果是不透明矩形且画在这条线之后，线就被盖住了，不算穿字
            if c is not None and c["idx"] > seg["idx"] and is_opaque(c["el"]):
                continue
            (ax, ay), (bx, by) = seg["p"]
            defects.append("through  线段 (%.0f,%.0f)-(%.0f,%.0f) 穿过 %s" %
                           (ax, ay, bx, by, where(t["content"], t["x"], t["y"])))

    for t, box in boxes:
        if box[0] < vb[0] or box[1] < vb[1] or box[2] > vb[2] or box[3] > vb[3]:
            defects.append("outside  %s 超出 viewBox" % where(t["content"], t["x"], t["y"]))
    for r in rects:
        if r["x"] < vb[0] or r["y"] < vb[1] or r["x"] + r["w"] > vb[2] or r["y"] + r["h"] > vb[3]:
            defects.append("outside  rect (x=%s, y=%s, w=%s, h=%s) 超出 viewBox" % (r["x"], r["y"], r["w"], r["h"]))
    for s in shapes:
        if s["box"][0] < vb[0] or s["box"][1] < vb[1] or s["box"][2] > vb[2] or s["box"][3] > vb[3]:
            defects.append("outside  圆形 (box=%s) 超出 viewBox" % [round(v) for v in s["box"]])
    return defects, nits


def audit_file(path):
    with open(path, encoding="utf-8") as fh:
        src = fh.read()
    blocks = []
    for m in re.finditer(r"<svg\b[^>]*>.*?</svg>", src, re.S):
        head = m.group(0)[: m.group(0).find(">") + 1]
        vb = re.search(r'viewBox="([^"]+)"', head)
        if not vb:
            continue
        nums = [float(v) for v in re.findall(NUM, vb.group(1))]
        blocks.append((fix_entities(m.group(0)), nums[:4]))
    if not blocks:
        return ["parse  没有找到带 viewBox 的 <svg>（纯文字页面可忽略）"], []
    defects, nits = [], []
    for svg, viewbox in blocks:
        try:
            root = ET.fromstring(svg)
        except ET.ParseError as exc:
            defects.append("parse  SVG 不是合法 XML：%s" % exc)
            continue
        d, n = audit_svg(root, viewbox)
        defects += d
        nits += n
    return defects, nits


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="手写 SVG 架构图的几何审查")
    ap.add_argument("files", nargs="+", help="含 <svg viewBox=...> 的 HTML 文件")
    ap.add_argument("--quiet", action="store_true", help="只输出汇总行")
    args = ap.parse_args()

    failed = 0
    for path in args.files:
        try:
            defects, nits = audit_file(path)
        except (OSError, UnicodeDecodeError) as exc:
            print("[ERROR] %s：无法读取（%s）" % (path, exc))
            failed += 1
            continue
        no_svg = bool(defects) and all(d.startswith("parse") and "没有找到" in d for d in defects)
        if no_svg:
            print("[INFO] %s  —— 纯文字页面，没有 <svg>，无需审查" % path)
            continue
        status = "PASS" if not defects else "FAIL"
        if defects:
            failed += 1
        print("[%s] %s  —— %d 个缺陷，%d 条提示" % (status, path, len(defects), len(nits)))
        if args.quiet:
            continue
        for d in defects:
            print("   " + d)
        for n in nits:
            print("   提示：" + n)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
