# R 工作流

当用户选择 R、带来 R 数据/脚本，或要求复用本地 R 绘图模板时，使用本参考。R 路线仍应遵循同一份图契约：论断第一，证据层级第二，绘图代码第三。

## 仅用 R 执行的规则

用户选定 R 后，所有绘图、预览、导出和视觉 QA 都在 R 中完成。不要调用 Python/matplotlib/seaborn/plotly 来制作临时预览、回退导出或布局近似图。如果缺少 R、`Rscript` 或所需的 R 包，在渲染之前停下并报告缺失的依赖。仍可编写 R 脚本、提供 `install.packages()` 命令，或请求安装依赖的许可，但不要用另一种语言交叉渲染这张图。

允许使用的非 R 工具仅限于非视觉任务，例如 shell 文件检查、CSV 行数统计、校验和、归档解压或文本搜索。它们不得创建图像/矢量输出或改变视觉布局。

## 按任务划分的所需包

| 任务 | 首选包 |
|---|---|
| 柱状图、箱线图、小提琴图、点图、折线图、火山图 | `ggplot2`、`ggrepel`、`dplyr`、`tidyr` |
| 多 panel 组装 | `patchwork`；仅当嵌入图对齐需要时才用 `cowplot` |
| 信息丰富的组学热图 | `ComplexHeatmap`、`circlize`、`grid` |
| 生存图和临床亚组图 | `survival`、`survminer`、`forestplot`、`ggplot2` |
| 环形图/基因组图 | `circlize`、`ggtree`、`gggenes`、领域专用包 |
| 导出 | `svglite`、`grDevices::cairo_pdf`、`ragg` |

## 契约脚手架

```r
library(ggplot2)
library(patchwork)

palette_contract <- c(
  neutral_dark = "#272727",
  neutral_mid = "#767676",
  neutral_light = "#D8D8D8",
  signal_blue = "#3182BD",
  signal_teal = "#33B5A5",
  accent_red = "#D24B40",
  accent_orange = "#E28E2C"
)

theme_nature_contract <- function(base_size = 6.5, base_family = "Arial") {
  theme_classic(base_size = base_size, base_family = base_family) +
    theme(
      axis.line = element_line(linewidth = 0.35, colour = "black"),
      axis.ticks = element_line(linewidth = 0.35, colour = "black"),
      axis.title = element_text(size = base_size),
      axis.text = element_text(size = base_size - 0.5),
      legend.title = element_text(size = base_size - 0.3),
      legend.text = element_text(size = base_size - 0.7),
      strip.text = element_text(size = base_size - 0.3, face = "bold"),
      plot.title = element_text(size = base_size + 0.5, face = "bold"),
      panel.grid = element_blank()
    )
}

theme_set(theme_nature_contract())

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

## R 中的 panel 标签

大多数多 panel 图使用 patchwork 标签：

```r
fig <- (p_a | p_b) / (p_c | p_d) +
  plot_annotation(tag_levels = "a") &
  theme(plot.tag = element_text(size = 8, face = "bold"))
```

只有当暗色图像版或嵌入图的几何关系导致 patchwork 标签错位时，才手动添加标签。

## Patchwork 布局模式

### 定量网格

```r
fig <- (p_a | p_b | guide_area()) /
       (p_c | p_d | p_e) +
  plot_layout(guides = "collect", widths = c(1, 1, 0.45)) &
  theme(legend.position = "right")
```

### 示意图主导的组合图

```r
design <- "
AAAA
BBCD
"
fig <- p_schematic + p_b + p_c + p_d +
  plot_layout(design = design, heights = c(1.8, 1))
```

### 图像版加定量

黑色背景只留在图像 panel 内。把比例尺放在图像上，再把定量放在代表性图像的旁边或下方。

```r
p_img <- ggplot(img_df, aes(x, y, fill = intensity)) +
  geom_raster() +
  scale_fill_gradient(low = "black", high = "white") +
  coord_fixed(expand = FALSE) +
  annotate("segment", x = 10, xend = 40, y = 10, yend = 10,
           linewidth = 0.6, colour = "white") +
  theme_void() +
  theme(legend.position = "none", plot.background = element_rect(fill = "black", colour = NA))
```

## ComplexHeatmap 导出

`ComplexHeatmap` 对象是 grid 对象，不是 ggplot 对象。导出时先打开图形设备，绘制，再关闭设备。

```r
library(ComplexHeatmap)
library(circlize)

pdf("heatmap.pdf", width = 7.2, height = 4.8, family = "Arial")
draw(ht, heatmap_legend_side = "right", annotation_legend_side = "right")
dev.off()

svglite::svglite("heatmap.svg", width = 7.2, height = 4.8)
draw(ht, heatmap_legend_side = "right", annotation_legend_side = "right")
dev.off()
```

## 模板复用规则

本地 R 材料是示例，不是最终样式。复用时：

1. 只检查最接近的模板文件夹。
2. 保留有用的数据整理、统计和 geom。
3. 替换随意指定的颜色、过大的字体、拥挤的图例和仅 PNG 的导出。
4. 围绕 `theme_nature_contract()` 和 `save_pub_r()` 重建最终脚本。
5. 如果图用于论文，增加源数据输出。

打开 `references/r-template-index.md` 查看本地模板图谱。
