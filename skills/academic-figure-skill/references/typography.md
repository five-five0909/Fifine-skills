# 字体与排版规范

> **BASELINE — COPY VERBATIM（基线，逐字复制）：** 必须把下面的代码块复制到每个生成的脚本中，放在任何绘图代码之前。它最先执行。不要修改，不要遗漏行，也不要“写个类似的”。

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

---

## 字体族

始终使用无衬线字体。**首选：** Arial、Helvetica。**回退：** Liberation Sans。

## 字号下限

在最终印刷尺寸下，任何文本元素都不得小于 5 pt。坐标轴刻度：5-6 pt。标签：6-7 pt。Panel 标签：8-9 pt 加粗。

## R ggplot2 设置

```r
library(ggplot2)

theme_cns <- theme_bw(base_size = 7, base_family = "Arial") +
  theme(
    axis.title = element_text(size = 8),
    axis.text = element_text(size = 6),
    legend.title = element_text(size = 7, face = "bold"),
    legend.text = element_text(size = 6),
    strip.text = element_text(size = 8, face = "bold")
  )
```

## R ComplexHeatmap 设置

```r
library(ComplexHeatmap)
library(grid)

ht_opt(
  heatmap_column_names_gp = gpar(fontfamily = "Arial", fontsize = 6),
  heatmap_row_names_gp = gpar(fontfamily = "Arial", fontsize = 6),
  legend_title_gp = gpar(fontfamily = "Arial", fontsize = 7, fontface = "bold"),
  legend_labels_gp = gpar(fontfamily = "Arial", fontsize = 6)
)
```

## 跨平台字体说明

- Windows：默认安装 Arial
- macOS：默认安装 Helvetica，也可使用 Arial
- Linux：不保证有 Arial 或 Helvetica。使用 `Liberation Sans`，或安装 `fonts-liberation` / `msttcorefonts`
- Linux 上的 R：用 `showtext` 包注册并嵌入字体；用 `cairo_pdf()` 设备导出
- PDF 输出始终嵌入字体：`pdf.fonttype: 42`（matplotlib）、`cairo_pdf()`（R）
