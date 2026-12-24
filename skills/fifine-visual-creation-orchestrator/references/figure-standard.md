# 图的唯一标准

尺寸、字体、线宽、配色、后端和导出都以本文件为准。`modules/` 里的示例若有不同数值，按本文件改。目标期刊有自己的作者指南时，以期刊现行指南为准。

官方依据（2026-12 核对，投稿前再看一次）：

- [Nature：图的规格](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/)
- [Nature：制作与导出](https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/)
- [Nature：终稿提交](https://www.nature.com/nature/for-authors/final-submission)

## 1. 投稿图（默认）

| 项目 | 取值 | 依据 |
|---|---|---|
| 宽度 | 单栏 89 mm，双栏 183 mm；必要时 120–136 mm | 官方 |
| 最大高度 | 170 mm（给图注留位置；247 mm 是整页高度，不是图的上限） | 官方 |
| 正文字号 | 5–7 pt。默认轴标题 7，刻度和图例 6；7 pt 文字的上下标约 4.9 pt，可接受 | 官方范围 |
| Panel 标签 | 8 pt、粗体、正体、小写 a b c | 官方 |
| 字体 | Arial 或 Helvetica，全图统一；文字保持可编辑，不转轮廓 | 官方 |
| 线宽 | 0.25–1 pt。默认坐标轴 0.6，数据线 1 | 官方范围 |
| 颜色 | RGB；文字用黑色或白色，不用彩色文字 | 官方 |
| 坐标轴 | 有轴线和刻度，标题写成“量（单位）” | 官方 |
| 不使用 | 背景网格、阴影、斜线等填充纹理、装饰图标、彩虹色 | 官方 |
| 主文件 | PDF（首选）；同时给 SVG 便于修改。PNG、TIFF 只作预览，正文图不接受 | 官方 |
| 照片和显微图 | 最终尺寸下至少 300 dpi，建议 450；比例尺和文字是独立矢量层 | 官方 |

Extended Data 图是例外：用 JPEG、TIFF 或 EPS，最高 300 dpi，单个文件不超过 10 MB。

NeurIPS、ICML、ICLR、ACL、CVPR 等会议按各自模板的 `\linewidth` 定宽度，其余沿用上表。

## 2. 幻灯片和投影

宽度按页面（16:9 页面约 254–338 mm），正文 18–24 pt，线宽 1.5–3 pt，导出 SVG 或 PNG（≥200 dpi）。这组数值不得用于投稿图。

## 3. 数据诚实

- 柱状图和面积图的数值轴从 0 开始。需要放大差异时改用点图或配对差值图，不截断柱子。
- 折线图、散点图可以收紧坐标范围，但要在轴上看得出来。
- 误差棒写明是 SD、SEM 还是 95% CI，写明 `n` 是什么。`n` < 10 时画出每个数据点。
- 优先给精确 p 值；用星号时在图注写明阈值。
- 差异不显著、相关性接近 0 都是合法结果，照实画，不为让图好看改数据或换检验。
- 用全部数据，不抽样，不为好看删点。点太多时只栅格化点层，轴和文字保持矢量。
- 数据不支持的图不画。说明缺什么，并给出现有数据能支持的最接近方案。

## 4. 配色

默认用 Nature 推荐的 Wong 色盲友好配色。按顺序取色，最多 6 种，主角方法用第一个：

| 用途 | 色值 |
|---|---|
| 分类 | `#0072B2` `#D55E00` `#009E73` `#E69F00` `#CC79A7` `#56B4E9` |
| 基线、背景 | `#7F7F7F` `#BFBFBF` |
| 顺序型 | viridis，或白到 `#0072B2` |
| 发散型 | `#0072B2` – `#F7F7F7` – `#D55E00`，中点放在有意义的零点 |

- 同一颜色在所有 panel 中含义相同。
- 不能只靠颜色区分：再加直接标签、标记形状、线型或排序。
- 超过 6 类时分面，或只突出 1–2 类、其余用灰色。
- `modules/` 里的其他配色（如 `NMI_PASTEL`）只在用户点名要求时用。它们在红绿色盲模拟下有难以分辨的颜色对，使用时必须加直接标签。

## 5. 选后端

用户指定了就用指定的；用户给了某种语言的脚本或数据对象，就沿用那种语言。否则：

| 内容 | 后端 |
|---|---|
| 统计图、常规数据图 | R `ggplot2` + `patchwork`；没有 R 时用 `matplotlib` |
| 带聚类树或注释的热图 | R `ComplexHeatmap` |
| 张量、图像叠加、Grad-CAM、自定义几何 | `matplotlib` |
| 机制图、机理图、方法框架图、技术路线图 | `ezdxf`（CAD），见第 8 节和 `modules/cad-mechanism-figure/MODULE.md` |
| 系统架构图、流程图、时序图 | Graphviz，见 `modules/tech-diagrams/references/vector-diagrams.md` |

选好就继续，在交付说明里写一句理由，不为选语言停下来问。先检查运行环境：缺少用户指定的语言或包时，报告缺什么并给出安装命令，不擅自换语言；用户没指定时可以直接用另一种可用的后端。

一张图只用一种绘图后端。不要把数据图渲染成 PNG 再贴进另一种语言的画布，这样文字会丢失，也不符合投稿要求。确实要混用时，各自导出 PDF，再用矢量方式合并。

## 6. 代码基线

尺寸在创建图时定好。**不要用 `bbox_inches="tight"`**：它会裁掉边缘，89 mm 的图实际只剩约 80 mm。边距用 `layout="constrained"` 处理。

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

MM = 1 / 25.4
CAT = ["#0072B2", "#D55E00", "#009E73", "#E69F00", "#CC79A7", "#56B4E9"]
plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans"],
    "font.size": 7, "axes.titlesize": 7, "axes.labelsize": 7, "legend.fontsize": 6,
    "xtick.labelsize": 6, "ytick.labelsize": 6,
    "mathtext.fontset": "custom", "mathtext.rm": "Arial", "mathtext.it": "Arial:italic", "mathtext.bf": "Arial:bold",
    "axes.linewidth": 0.6, "xtick.major.width": 0.6, "ytick.major.width": 0.6,
    "lines.linewidth": 1.0, "lines.markersize": 3, "patch.linewidth": 0.5,
    "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
    "axes.prop_cycle": plt.cycler(color=CAT),
    "pdf.fonttype": 42, "svg.fonttype": "none", "savefig.bbox": None,
})

def new_figure(width_mm=89, height_mm=65, **kw):
    return plt.subplots(figsize=(width_mm * MM, height_mm * MM), layout="constrained", **kw)

def panel_label(ax, s):
    ax.annotate(s, (0, 1), xycoords="axes fraction", xytext=(-22, 4), textcoords="offset points",
                fontsize=8, fontweight="bold", va="bottom", ha="left")

def save_figure(fig, stem):
    for ext in ("pdf", "svg"):
        fig.savefig(f"{stem}.{ext}")
    fig.savefig(f"{stem}.png", dpi=300)
```

```r
library(ggplot2); library(patchwork)
CAT <- c("#0072B2", "#D55E00", "#009E73", "#E69F00", "#CC79A7", "#56B4E9")
pt <- function(x) x / ggplot2::.pt / (72.27 / 96)   # 把 pt 线宽换成 ggplot 的 linewidth
theme_pub <- theme_classic(base_size = 7, base_family = "Arial") + theme(
  text = element_text(colour = "black"), axis.text = element_text(size = 6, colour = "black"),
  legend.text = element_text(size = 6), legend.title = element_text(size = 6),
  strip.text = element_text(size = 7), strip.background = element_blank(),
  plot.title = element_text(size = 7), plot.tag = element_text(size = 8, face = "bold"),
  axis.line = element_line(linewidth = pt(0.6)), axis.ticks = element_line(linewidth = pt(0.6)))
theme_set(theme_pub)
grDevices::pdfFonts(Arial = grDevices::pdfFonts()$Helvetica)   # 避免 grid 测量文字时反复报找不到 Arial

save_figure <- function(draw, stem, width_mm = 89, height_mm = 65) {   # draw：ggplot 对象，或画图的函数
  p <- if (is.function(draw)) draw else function() print(draw)
  w <- width_mm / 25.4; h <- height_mm / 25.4
  grDevices::cairo_pdf(paste0(stem, ".pdf"), width = w, height = h, family = "Arial"); p(); dev.off()
  svglite::svglite(paste0(stem, ".svg"), width = w, height = h, fix_text_size = FALSE); p(); dev.off()
  ragg::agg_png(paste0(stem, ".png"), width = w, height = h, units = "in", res = 300); p(); dev.off()
}
# ComplexHeatmap：save_figure(function() ComplexHeatmap::draw(ht), "fig2", 183, 120)
# geom_text 的字号：size = 6 / .pt；多 panel 标签：plot_annotation(tag_levels = "a")
```

系统没有 Arial 时用 Liberation Sans（字宽相同），并告诉用户实际嵌入的是哪种字体。

## 7. 交付前检查

```bash
python3 "{SKILL_DIR}/scripts/check_export.py" fig1.pdf fig1.svg --width 89
```

幻灯片图加 `--slides`。检查宽高、字号范围、字体嵌入、文字是否可编辑，以及是否整张图都是位图。然后必须打开 PNG 看一遍：标签有没有重叠、截断，图例有没有挡住数据。脚本查不出这些问题，也不能证明数值正确；数值要和源数据核对。

## 8. 例外：机理图

`modules/cad-mechanism-figure` 画的机制图、机理图、方法框架图和技术路线图默认用另一套风格，与上文不同之处如下。用户没指定期刊时照这套画，不必改成上文的数值。

| 项目 | 上文标准 | 机理图默认（`thesis`） | 指定 Nature 时（`CADFIG_PROFILE=nature`） |
|---|---|---|---|
| 宽度 | 89、120–136、183 mm | 180 mm | 89、120–136、183 mm |
| 字体 | Arial、Helvetica | 宋体、标题黑体、西文 Times | Arial，中文黑体 |
| 正文字号 | 5–7 pt | 8–8.5 pt，标题 9.5 pt | 6.7–7 pt |
| Panel 标签 | 8 pt 粗体小写 | 11 pt 粗体小写 | 8 pt 粗体小写 |
| 线宽 | 0.25–1 pt | 0.34–3.5 pt | 0.25–1 pt |
| 文字颜色 | 黑或白 | 可以彩色，与对象同色 | 黑或白，由引擎强制 |
| 配色 | Wong 6 色 | 橙、蓝、紫、青、红，各有固定含义 | 同左；颜色只用在图形上 |
| 交付格式 | PDF、SVG、PNG | PDF、DXF、PNG | PDF、DXF、PNG |
| 检查脚本 | `scripts/check_export.py` | `modules/cad-mechanism-figure/code/check_fig.py` | 两个都要通过 |

用户指定期刊时，以该期刊现行的官方要求为准，按它的宽度、字号和文字颜色重新排版，不能缩放默认风格的图。同一篇论文里机理图与数据图并排时，字体和颜色含义要统一，用投稿的那一档规范画。
