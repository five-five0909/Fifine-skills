#!/usr/bin/env python3
"""把 Graphviz 源文件渲染成指定宽度的 PDF、SVG 和 PNG，字号不随宽度缩放。

用法：render_dot.py fig.dot --width 183 [--out fig]
图的自然宽度超过目标宽度时报错，不会缩小文字。退出码：0 成功，1 放不下，2 环境或语法错误。
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

PT_PER_MM = 72 / 25.4


def dot(source: str, *args: str) -> str:
    return subprocess.run(["dot", "-Gmargin=0", "-Gpad=0", *args], input=source, capture_output=True, text=True, check=True).stdout


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("source", type=Path)
    ap.add_argument("--width", type=float, required=True, help="目标宽度，毫米（89、183 等）")
    ap.add_argument("--max-height", type=float, default=170)
    ap.add_argument("--out", type=Path, help="输出文件名前缀，默认与源文件同名")
    a = ap.parse_args()
    if not shutil.which("dot"):
        print("找不到 dot，请先安装 Graphviz", file=sys.stderr)
        return 2
    stem = a.out or a.source.with_suffix("")
    source = a.source.read_text(encoding="utf-8")
    if re.search(r"\b(size|ratio|viewport)\s*=", re.sub(r'"[^"]*"', '""', source)):
        print("请删掉源文件里的 size、ratio、viewport：它们会缩放文字，宽度由 --width 控制", file=sys.stderr)
        return 2
    # 页边距要置 0，但不能让分组框也继承到 0
    source = re.sub(r'(subgraph\s+"?cluster[^{"]*"?\s*\{)', r"\1 margin=8;", source)
    try:
        svg = dot(source, "-Tsvg")
        w, h = map(float, re.search(r'<svg width="([\d.]+)pt" height="([\d.]+)pt"', svg).groups())
        w_mm, h_mm = w / PT_PER_MM, h / PT_PER_MM
        if w_mm > a.width or h_mm > a.max_height:
            print(f"放不下：图的自然尺寸 {w_mm:.0f} × {h_mm:.0f} mm，目标 {a.width:g} × ≤{a.max_height:g} mm。"
                  "让标签换行、减小 nodesep/ranksep、改 rankdir，或拆成两张图；不要缩小字号。", file=sys.stderr)
            return 1
        view = f"-Gviewport={a.width * PT_PER_MM:.2f},{h + 2:.2f}"
        stem.parent.mkdir(parents=True, exist_ok=True)
        for fmt, extra in (("svg", []), ("pdf", []), ("png", ["-Gdpi=300"])):
            dot(source, view, *extra, f"-T{fmt}", "-o", f"{stem}.{fmt}")
    except subprocess.CalledProcessError as exc:
        print(f"Graphviz 报错：{exc.stderr or exc}", file=sys.stderr)
        return 2
    print(f"{stem}.pdf / .svg / .png：{a.width:g} × {h_mm:.0f} mm（图形自然宽度 {w_mm:.0f} mm）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
