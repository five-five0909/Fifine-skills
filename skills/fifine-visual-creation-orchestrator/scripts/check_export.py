#!/usr/bin/env python3
"""检查导出的 SVG/PDF 是否符合 references/figure-standard.md 的投稿图标准。

用法：check_export.py fig.pdf [fig.svg ...] [--width 89|120|183|...] [--max-height 170] [--slides] [--json]
幻灯片图加 --slides：不查栏宽和高度，字号按 ≥18 pt 查。
SVG 检查只用标准库；PDF 检查需要 poppler（pdfinfo、pdffonts、pdftotext）。
退出码：0 通过，1 有不合格项，2 文件或工具不可用。
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

MM_PER_PT = 25.4 / 72
UNIT_PT = {"": 0.75, "px": 0.75, "pt": 1.0, "in": 72.0, "mm": 72 / 25.4, "cm": 720 / 25.4}
STANDARD_WIDTHS = "89、120–136 或 183 mm"
FONT_MAX, LABEL_PT = 7.0, 8.0
SCRIPT_MIN = 4.85  # 7 pt 文字的上下标约 4.9 pt
SLIDE_MIN = 18.0


def length_pt(value: str) -> float | None:
    m = re.fullmatch(r"\s*([\d.]+)\s*([a-z]*)\s*", value or "")
    return float(m[1]) * UNIT_PT[m[2]] if m and m[2] in UNIT_PT else None


SLIDES = False


def font_ok(size: float, text: str) -> bool:
    if SLIDES:
        return size >= SLIDE_MIN - .05
    return SCRIPT_MIN <= size <= FONT_MAX + .05 or abs(size - LABEL_PT) < .05 and bool(re.fullmatch(r"[a-z]{1,2}", text))


def width_ok(mm: float, expected: float | None) -> bool:
    if expected is not None:
        return abs(mm - expected) <= 1
    return abs(mm - 89) <= 1 or 119 <= mm <= 137 or abs(mm - 183) <= 1


def size_findings(w_mm: float, h_mm: float, expected: float | None, max_h: float) -> list[tuple[str, bool, str]]:
    if SLIDES:
        return [("尺寸", True, f"{w_mm:.0f} × {h_mm:.0f} mm")]
    target = f"{expected:g} mm" if expected is not None else STANDARD_WIDTHS
    return [("宽度", width_ok(w_mm, expected), f"{w_mm:.1f} mm，应为 {target}"),
            ("高度", h_mm <= max_h + 0.5, f"{h_mm:.1f} mm，上限 {max_h:g} mm")]


def scale_of(transform: str) -> float:
    scale = 1.0
    for name, args in re.findall(r"(\w+)\(([^)]*)\)", transform or ""):
        v = [float(x) for x in re.findall(r"-?[\d.]+(?:e-?\d+)?", args)]
        if name == "scale" and v:
            scale *= abs(v[-1])
        elif name == "matrix" and len(v) == 6:
            scale *= (v[2] ** 2 + v[3] ** 2) ** 0.5
    return scale


def css_rules(root: ET.Element) -> str:
    """svglite 把默认字号写在 <style> 里的 text 规则中。"""
    css = " ".join(e.text or "" for e in root.iter() if e.tag.endswith("}style") or e.tag == "style")
    m = re.search(r"(?:^|[\s,{}>])text[^{}]*\{([^}]*)\}", css)
    return m[1] if m else ""


def font_size(el: ET.Element) -> float | None:
    style = el.get("style", "")
    m = re.search(r"font-size:\s*([\d.]+)", style) or re.search(r"font:[^;]*?([\d.]+)px", style)
    if m:
        return float(m[1])
    m = re.match(r"\s*([\d.]+)", el.get("font-size", ""))
    return float(m[1]) if m else None


def check_svg(path: Path, expected: float | None, max_h: float):
    root = ET.parse(path).getroot()
    w, h = length_pt(root.get("width", "")), length_pt(root.get("height", ""))
    box = [float(x) for x in re.split(r"[\s,]+", root.get("viewBox", "").strip()) if x]
    if w is None or h is None:
        return [("尺寸", False, "缺少带单位的 width/height，无法确定物理尺寸")]
    unit = w / box[2] if len(box) == 4 and box[2] else 1.0
    out = size_findings(w * MM_PER_PT, h * MM_PER_PT, expected, max_h)
    m = re.search(r"font-size:\s*([\d.]+)", css_rules(root))
    default = float(m[1]) if m else None
    sizes: dict[float, str] = {}
    unknown = images = paths = 0

    def walk(el: ET.Element, scale: float, inherited: float | None):
        nonlocal unknown, images, paths
        tag = el.tag.rsplit("}", 1)[-1]
        if tag in ("defs", "clipPath", "style", "metadata"):
            return
        scale *= scale_of(el.get("transform", ""))
        size = font_size(el) or inherited
        images += tag == "image"
        paths += tag in ("path", "rect", "circle", "line", "polygon", "polyline", "use", "ellipse")
        # 上下标是 tspan，按自己的字号计
        own = (el.text or "").strip()
        if tag in ("text", "tspan") and own:
            effective = size or default
            if effective is None:
                unknown += 1
            else:
                sizes.setdefault(round(effective * scale * unit, 1), own[:30])
        for child in el:
            walk(child, scale, size)

    walk(root, 1.0, None)
    if not sizes:
        out.append(("可编辑文字", False, "没有文字节点；文字被转成轮廓，或整张图是位图"))
    else:
        bad = {k: v for k, v in sizes.items() if not font_ok(k, v)}
        rule = "小于 18 pt" if SLIDES else "超出 5–7 pt（panel 标签 8 pt）"
        out.append(("可编辑文字", True, "文字是可编辑节点"))
        out.append(("字号", not bad, f"{min(sizes):g}–{max(sizes):g} pt" + (f"；{rule}：{bad}" if bad else "")))
    if unknown:
        out.append(("字号", False, f"{unknown} 处文字无法确定字号"))
    if images and not paths:
        out.append(("矢量", False, "只有位图，没有矢量图形"))
    return out


def tool(*cmd: str) -> str:
    return subprocess.run(cmd, capture_output=True, text=True, check=True).stdout


def check_pdf(path: Path, expected: float | None, max_h: float):
    missing = [t for t in ("pdfinfo", "pdffonts", "pdftotext") if not shutil.which(t)]
    if missing:
        raise RuntimeError(f"缺少 {'、'.join(missing)}，请安装 poppler（poppler-utils），或改查 SVG")
    m = re.search(r"Page size:\s*([\d.]+) x ([\d.]+)", tool("pdfinfo", str(path)))
    out = size_findings(float(m[1]) * MM_PER_PT, float(m[2]) * MM_PER_PT, expected, max_h)
    rows = [r for r in tool("pdffonts", str(path)).splitlines()[2:] if r.strip()]
    text = tool("pdftotext", str(path), "-").strip()
    out.append(("可编辑文字", bool(rows and text), "文字可提取" if rows and text else "提取不到文字；文字被转成轮廓，或整张图是位图"))
    if rows:
        type3 = [r.split()[0] for r in rows if "Type 3" in r]
        flags = [re.search(r"\s(yes|no)\s+(yes|no)\s+(yes|no)\s+\d+\s+\d+\s*$", r) for r in rows]
        loose = [r.split()[0] for r, f in zip(rows, flags) if f and f[1] == "no"]
        names = sorted({r.split()[0].split("+")[-1] for r in rows})
        out.append(("字体嵌入", not type3 and not loose, "、".join(names) + (f"；未嵌入：{loose}" if loose else "") + (f"；Type 3：{type3}" if type3 else "")))
        odd = [n for n in names if not re.search(r"arial|helvetica|liberation ?sans|symbol|courier", n, re.I)]
        out.append(("标准字体", not odd, "Arial/Helvetica 系列" if not odd else f"非标准字体：{odd}"))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--width", type=float, help="预期宽度（mm）；不写则接受期刊标准栏宽")
    ap.add_argument("--max-height", type=float, default=170)
    ap.add_argument("--slides", action="store_true", help="按幻灯片标准检查")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    global SLIDES
    SLIDES = a.slides
    report, failed, error = {}, False, False
    for f in a.files:
        try:
            if f.suffix.lower() == ".svg":
                rows = check_svg(f, a.width, a.max_height)
            elif f.suffix.lower() == ".pdf":
                rows = check_pdf(f, a.width, a.max_height)
            else:
                rows = [("格式", False, "投稿主文件应为 PDF 或 SVG；PNG、TIFF 只作预览")]
        except (OSError, ET.ParseError, RuntimeError, subprocess.CalledProcessError, TypeError) as exc:
            report[str(f)] = [{"check": "读取", "ok": False, "detail": str(exc)}]
            error = True
            continue
        failed |= any(not ok for _, ok, _ in rows)
        report[str(f)] = [{"check": c, "ok": ok, "detail": d} for c, ok, d in rows]
    if a.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for f, rows in report.items():
            print(f)
            for r in rows:
                print(f"  [{'通过' if r['ok'] else '不合格'}] {r['check']}：{r['detail']}")
    return 2 if error else int(failed)


if __name__ == "__main__":
    sys.exit(main())
