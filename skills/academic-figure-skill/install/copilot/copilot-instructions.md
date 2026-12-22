# Academic Figure Skill — 面向 GitHub Copilot 的科研图指令
# 把此文件放在：<your-repo>/.github/copilot-instructions.md
# 生成时间：2026-07-05 13:39 UTC

# Academic Figure Skill 可移植核心规则
# 由 academic-figure-skill/SKILL.md 自动生成 — 2026-07-05 13:39 UTC
# 这些规则适用于 Claude Code、Codex、Cursor 和 Copilot。

## 设计原则
1. 一张图，一个核心信息。删除网格线、边框和多余的图例。
2. 克制用色胜过大量用色。使用 2-4 种语义色 + 1 种强调色。绝不使用默认调色板。
3. 为印刷设计，而不是为屏幕设计。单栏 89mm，双栏 183mm。
4. 矢量优先，栅格兜底。线条图用 PDF/SVG/EPS；栅格内容用 TIFF/PNG（≥300dpi）。

## 调色板 — 逐字复制（COPY VERBATIM）

```python
# Academic Figure Skill Nature/Cell/Science Color Palette -- COPY VERBATIM
CATEGORICAL = ["#2166AC", "#B2182B", "#1B7837", "#F1A340", "#762A83", "#666666"]
CATEGORICAL_EXTENDED = [
    "#2166AC", "#B2182B", "#1B7837", "#F1A340", "#762A83", "#666666",
    "#4393C3", "#D6604D", "#5AAE61", "#B35806", "#9970AB", "#999999",
]
DIVERGING   = ["#2166AC", "#F7F7F7", "#B2182B"]
SEQUENTIAL  = ["#F7FBFF", "#6BAED6", "#08306B"]
ACCENT_RED  = "#B2182B"
GREY        = "#999999"
BLACK       = "#222222"
```

```r
# Academic Figure Skill Nature/Cell/Science Color Palette -- COPY VERBATIM
categorical <- c("#2166AC", "#B2182B", "#1B7837", "#F1A340", "#762A83", "#666666")
categorical_extended <- c(
  "#2166AC", "#B2182B", "#1B7837", "#F1A340", "#762A83", "#666666",
  "#4393C3", "#D6604D", "#5AAE61", "#B35806", "#9970AB", "#999999"
)
diverging  <- c("#2166AC", "#F7F7F7", "#B2182B")
sequential <- c("#F7FBFF", "#6BAED6", "#08306B")
accent_red <- "#B2182B"
grey       <- "#999999"
black      <- "#222222"
```

颜色角色：蓝色（#2166AC）= 对照/基线。红色（#B2182B）= 强调/上调。绿色（#1B7837）= 处理/恢复。灰色（#999999/#666666）= 背景/不显著。绝不使用 jet/rainbow 或 matplotlib/seaborn 默认调色板。

## 排版 — 逐字复制（COPY VERBATIM）

```python
# Academic Figure Skill Typography Baseline — COPY VERBATIM, place at TOP of script
import matplotlib as mpl
mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans"],
    "font.size": 8,
    "axes.titlesize": 8,
    "axes.labelsize": 8,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 8,
    "figure.titlesize": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.linewidth": 0.6,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "legend.frameon": False,
})
```

```r
# Academic Figure Skill Typography Baseline — COPY VERBATIM, place at TOP of script
library(ggplot2)
theme_cns <- theme_bw(base_size = 8, base_family = "Arial") +
  theme(
    axis.title = element_text(size = 8),
    axis.text = element_text(size = 7, color = "#333333"),
    legend.title = element_text(size = 8, face = "bold"),
    legend.text = element_text(size = 7),
    strip.text = element_text(size = 8, face = "bold"),
    panel.grid = element_blank(),
    legend.background = element_blank(),
    legend.key = element_blank()
  )
```

字体：Arial/Helvetica。在最终印刷尺寸下，文字不得小于 5pt。Panel 标签：小写加粗的 a,b,c...，位置保持一致。

## 导出 — 逐字复制（COPY VERBATIM）

```python
# Academic Figure Skill Export Baseline — COPY VERBATIM
mpl.rcParams.update({
    "pdf.fonttype": 42,         # TrueType font embedding
    "svg.fonttype": "none",     # editable text in SVG
    "savefig.bbox": "tight",    # trim whitespace
    "savefig.dpi": 300,
})

def save_cns_figure(fig, filename):
    """Standard Academic Figure Skill export: vector PDF + 300dpi PNG preview."""
    fig.savefig(f"{filename}.pdf", bbox_inches="tight", dpi=300)
    fig.savefig(f"{filename}.png", bbox_inches="tight", dpi=300)
```

## 布局规则
- 单栏：宽 89mm。双栏：宽 183mm。最大高度：247mm。
- 删除上、右轴线（spine）。刻度朝外。默认关闭网格线。
- 图例：放在绘图区外或直接标注。绝不放在绘图区内遮挡数据。
- Panel 宽度绝不小于 35mm。小于 45mm = 警告。
- 多 panel：各行高度符合正确的宽高比（heatmap=1.0、ridge=0.65）。

## 生产脚本
- 先检查 `assets/figures/<type>/` 中是否有匹配的生产脚本。
- 如果找到，复制-修改-运行，只改数据路径和标签。
- 如果没找到，从相近图型跨类型继承（cross-type inherit）。
- R 脚本：导出前使用 png(type="cairo")、showtext_auto(FALSE)。

## QA 检查清单
- [ ] 使用了自定义 hex 颜色（没有默认色）
- [ ] 已删除上/右轴线（spine）
- [ ] 已设置 Arial/Helvetica 字体
- [ ] 已保存 PDF 矢量文件 + 300dpi PNG 预览
- [ ] 尺寸与期刊栏宽匹配
- [ ] Panel 标签一致（a,b,c...）
- [ ] 图例在绘图区外或直接标注
- [ ] 对色盲友好（没有仅靠红绿区分的配色）

