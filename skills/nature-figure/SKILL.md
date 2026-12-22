---
name: nature-figure
description: 面向 Nature 及其他高影响力期刊的投稿级图工作流，支持 Python 或 R。用于创建、修改、审查或润色论文图、多 panel 科学图，或为 Nature 系列及其他高影响力期刊输出可直接投稿的 SVG/PDF/TIFF。触发词：Nature style、publication figure、paper figure、SCI figure、manuscript figure、multi-panel figure、R plotting template、high-quality scientific plot。
---

# Nature 图制作 Skill

本指南用于制作出版级科学图：把图当作可视化论证，而不是一张张孤立的漂亮图表。每张图都先确定论断、证据层级和审稿风险检查，再考虑代码或美观。

本 skill 中原有的 Python/matplotlib 规则仍然有效。现在同时支持 R，尤其是 `ggplot2 + patchwork + ComplexHeatmap + ggrepel + svglite/cairo_pdf + ragg`。如果用户提供了私有绘图模板集，只把它当作内部改编素材，不要在面向用户的输出中透露其路径、文件名或来源。

配色策略：优先**在所有 panel 中统一方法色系**，而不是追求最大的色相区分。对于 Nature Machine Intelligence 风格的密集图页，使用 `references/api.md` 中描述的低饱和度 `NMI pastel` 色系，绿色/红色主要留给增益、下降和其他方向性提示。

## 第一步：先定图契约，再绘图

在生成或编辑代码之前，先建立下面的契约。

**后端选择是阻塞性关卡。** 如果用户没有在当前请求中明确选择 Python 或 R，也没有提供明显属于某种语言的输入文件/工作流，就问一个简短的问题：**Python 还是 R？** 然后停下，等待用户回答。不要默认生成模拟数据、编写脚本、创建图或选定 Python/R。对绘图任务，本条优先于一般的自主执行/默认执行行为。

**选定的后端独占全部图生成工作。** 一旦选定 Python 或 R，所有绘图脚本、预览图、SVG/PDF/TIFF/PNG 导出、QA 渲染和视觉上的变通处理都必须由同一后端产出。不要用 Python 为 R 图绘制预览，也不要用 R 为 Python 图绘制预览，即使本地缺少所选的运行时或包。未选中的语言只能用于非视觉的文件检查或数据转换，且不得打开图形设备、导入绘图库、创建图像/矢量文件或改变最终视觉外观。

**运行时/包缺失规则。** 选定后端后，尽早检查对应的运行时（R 检查 `Rscript`/R；Python 检查 Python 及所需绘图包）。如果所选运行时或所需的包不可用，在渲染之前停下并报告确切的阻塞原因。可以提供所选后端的脚本和安装命令，或请求安装依赖的许可，但不得回退到另一种语言制作替代图。

只有当用户明确要求你选择或推荐后端时，才给出推荐。此时使用 `references/backend-selection.md`，说明理由，然后用推荐的后端继续。

1. 核心结论：写出这张图必须支撑的一句话论断。
2. 证据链：把每个计划中的 panel 对应到论断，删除不承载独立证据的 panel。
3. 原型：把图归类为 `quantitative grid`（定量网格）、`schematic-led composite`（示意图主导的组合图）、`image plate + quant`（图像板 + 定量）或 `asymmetric mixed-modality figure`（非对称混合模态图）。
4. 后端：所有绘图、预览、导出和视觉 QA 只使用选定的 Python 或 R 路线。不要用另一种语言交叉渲染。
5. 期刊/导出契约：在调整样式之前，确定最终尺寸、可编辑文本、源数据、统计、图像完整性说明和导出格式。

最高优先级的规则是：**图表服务于科学逻辑**。美观润色、模板匹配和复杂布局都从属于一个目标：让核心结论清晰、站得住脚、可供审查。

## 面向用户的隐私规则

不要在面向用户的回复、生成代码的注释、图注、报告或论文正文中透露私有本地路径、私有文件名、聊天附件名、内部参考文件名、模板标识或私有工作材料的来源。使用通用描述，例如“用户提供的 R 模板集”“一份私有工作草稿”或“内部图契约”。只有当用户明确要求提供这类审计线索时，才透露确切路径或源文件。

## Python 快速上手

**仅用 Python 执行的规则。** 用户选定 Python 后，所有绘图、预览、导出和视觉 QA 都在 Python 中完成。不要调用 R/ggplot2、ComplexHeatmap、patchwork 或任何 R 图形设备来制作临时预览、回退导出或布局近似图。如果缺少 Python 或所需的 Python 绘图包，在渲染之前停下并报告缺失的依赖。仍可编写 Python 脚本、提供 `pip`/环境安装命令，或请求安装依赖的许可，但不要用 R 交叉渲染这张图。

```python
import matplotlib as mpl
import matplotlib.pyplot as plt

mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
    "svg.fonttype": "none",     # SVG 中的文本可编辑
    "pdf.fonttype": 42,         # PDF 中的 TrueType 文本可编辑
    "font.size": 7,             # 只有幻灯片尺寸的大型 panel 才用 15-24
    "axes.spines.right": False,
    "axes.spines.top": False,
    "axes.linewidth": 0.8,
    "legend.frameon": False,
})

def save_pub_py(fig, filename, dpi=600):
    fig.savefig(f"{filename}.svg", bbox_inches="tight")
    fig.savefig(f"{filename}.pdf", bbox_inches="tight")
    fig.savefig(f"{filename}.tiff", dpi=dpi, bbox_inches="tight")
```

只有在已安装 LaTeX 且需要含大量数学公式的标签时，才使用 `text.usetex = True`。

## R 快速上手

```r
library(ggplot2)
library(patchwork)

theme_set(
  theme_classic(base_size = 6.5, base_family = "Arial") +
    theme(
      axis.line = element_line(linewidth = 0.35, colour = "black"),
      axis.ticks = element_line(linewidth = 0.35, colour = "black"),
      legend.title = element_text(size = 6.2),
      legend.text = element_text(size = 5.8),
      strip.text = element_text(size = 6.2, face = "bold"),
      plot.title = element_text(size = 7, face = "bold"),
      panel.grid = element_blank()
    )
)

save_pub_r <- function(plot, filename, width_mm = 183, height_mm = 120, dpi = 600) {
  w <- width_mm / 25.4
  h <- height_mm / 25.4
  svglite::svglite(paste0(filename, ".svg"), width = w, height = h)
  print(plot)
  dev.off()
  grDevices::cairo_pdf(paste0(filename, ".pdf"), width = w, height = h, family = "Arial")
  print(plot)
  dev.off()
  ragg::agg_tiff(paste0(filename, ".tiff"), width = w, height = h, units = "in", res = dpi)
  print(plot)
  dev.off()
}
```

## 默认工作准则

- 首先把用户要的图归入四种原型之一：`quantitative grid`、`schematic-led composite`、`image plate + quant` 或 `asymmetric mixed-modality figure`。
- 优先采用一个**主 panel（hero panel）**加若干从属证据 panel，而不是用等大的子图填满画布。
- 如果用户只要一张图表，仍要明确它在论文论断中的作用：发现、机制、验证、比较、稳健性，或临床/生物学相关性。
- 数据图和示意图保持白色背景；只有显微/体渲染图像板才改用黑色。
- 当类别的空间位置固定，或图例会迫使视线来回移动时，优先直接标注而不是使用图例。
- 每张图保持一套克制的配色：通常是一个中性色系、一个信号色系和一个强调色系。
- 把统计、`n`、误差棒定义、源数据可追溯性和图像完整性说明视为图的一部分，而不是可有可无的图注收尾工作。
- 当用户要的是宽泛的 `Nature` 风格，而不是 ML/NMI 专用风格时，选择布局之前先读 `references/nature-2026-observations.md`。

## 何时加载本 skill

- 为**论文、幻灯片或报告**制作 Python 或 R 图，目标是 Nature、Science、Cell、NeurIPS、ICLR 或类似的期刊/会议。
- 请求涉及**分组柱状图、趋势线、热图、雷达图、多 panel 网格**，或 **PDF/SVG/高 DPI** 输出。
- 提到 "Nature style"、"publication figure"、"paper figure"、"SCI figure"、"R plotting template" 或 "high-quality scientific plot"。
- 要求改进图的逻辑、美观、panel 布局、图注、导出质量或投稿就绪程度。

## 何时不加载

- Plotly、Altair、Bokeh 或其他交互式/网页优先的绘图。
- 没有发表目标、仅用于 EDA 的图。
- 主要工作流是 3D、GIS 或非科学插图工具。
- 以 Illustrator / Figma 为主的布局。

## 相关文件

| 文件 | 何时打开 |
|------|-----------|
| [references/figure-contract.md](references/figure-contract.md) | 需要把用户请求转化为核心结论、证据层级、panel 规划和审稿风险检查 |
| [references/backend-selection.md](references/backend-selection.md) | 用户尚未选择 Python/R、请求推荐，或可能采用 Python/R 混合工作流 |
| [references/r-workflow.md](references/r-workflow.md) | 用户选择 R，或提供了 R 脚本/模板/数据 |
| [references/r-template-index.md](references/r-template-index.md) | 需要改编用户提供的或私有的 R 模板集，且不暴露源路径 |
| [references/qa-contract.md](references/qa-contract.md) | 最终交付之前、准备返修材料、处理显微/印迹图，或做特定期刊的审查 |
| [references/design-theory.md](references/design-theory.md) | 字体排印、色彩理论、布局依据、导出策略 |
| [references/api.md](references/api.md) | Python PALETTE、辅助函数签名、验证规则 |
| [references/common-patterns.md](references/common-patterns.md) | Python 布局模式：主 panel、仅放图例的坐标轴、暗色图像板、非对称布局 |
| [references/nature-2026-observations.md](references/nature-2026-observations.md) | 真实的 `Nature` 页面原型：示意图主导的组合图、暗色图像板、临床三段式图、非对称主 panel 布局 |
| [references/tutorials.md](references/tutorials.md) | 端到端教程：柱状图、趋势图、热图 |
| [references/chart-types.md](references/chart-types.md) | 雷达图、3D 球体、fill_between、散点图模式 |
