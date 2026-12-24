# R 工作流

当用户选择 R、带来 R 数据/脚本，或要求复用本地 R 绘图模板时，使用本参考。R 路线仍应遵循同一份图契约：论断第一，证据层级第二，绘图代码第三。

缺少 R 或所需的包时，报告缺什么并给出 `install.packages()` 命令。用户指定了 R 就不要擅自换成 Python；用户没指定时可以改用 matplotlib。

## 按任务划分的所需包

| 任务 | 首选包 |
|---|---|
| 柱状图、箱线图、小提琴图、点图、折线图、火山图 | `ggplot2`、`ggrepel`、`dplyr`、`tidyr` |
| 多 panel 组装 | `patchwork`；仅当嵌入图对齐需要时才用 `cowplot` |
| 信息丰富的组学热图 | `ComplexHeatmap`、`circlize`、`grid` |
| 生存图和临床亚组图 | `survival`、`survminer`、`forestplot`、`ggplot2` |
| 环形图/基因组图 | `circlize`、`ggtree`、`gggenes`、领域专用包 |
| 导出 | `svglite`、`grDevices::cairo_pdf`、`ragg` |

## 主题和导出

复制[图的唯一标准](../../../references/figure-standard.md)第 6 节的 R 代码基线：`theme_pub`、`CAT`、`pt()` 和 `save_figure()`。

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

`ComplexHeatmap` 对象是 grid 对象，不是 ggplot 对象，用函数形式导出。字号要逐项设，默认是 12–14 pt：

```r
library(ComplexHeatmap); library(circlize)

fs <- function(x, face = "plain") gpar(fontsize = x, fontface = face, fontfamily = "Arial")
lgd <- list(title_gp = fs(6), labels_gp = fs(6), grid_width = unit(2.5, "mm"), grid_height = unit(2.5, "mm"))
col_fun <- colorRamp2(c(-2, 0, 2), c("#0072B2", "#F7F7F7", "#D55E00"))
ha <- HeatmapAnnotation(Group = group, col = list(Group = c(Ctrl = "#BFBFBF", Treat = "#E69F00")),
                        annotation_name_gp = fs(6), annotation_legend_param = lgd,
                        simple_anno_size = unit(2.5, "mm"))
ht <- Heatmap(z, name = "z-score", col = col_fun, top_annotation = ha,
              row_names_gp = fs(5), column_names_gp = fs(6),
              row_dend_gp = gpar(lwd = 0.7), column_dend_gp = gpar(lwd = 0.7),
              heatmap_legend_param = lgd)
save_figure(function() draw(ht, merge_legends = TRUE), "heatmap", 183, 160)
```

每行标签约需 2 mm 高度。高度上限 170 mm，放不下 5 pt 行名时，只标注关键基因（`anno_mark`），不要缩小字号。

## 模板复用规则

本地 R 材料是示例，不是最终样式。复用时：

1. 只检查最接近的模板文件夹。
2. 保留有用的数据整理、统计和 geom。
3. 替换随意指定的颜色、过大的字体、拥挤的图例和仅 PNG 的导出。
4. 围绕 `theme_pub` 和 `save_figure()` 重建最终脚本。
5. 如果图用于论文，增加源数据输出。

打开 `references/r-template-index.md` 查看本地模板图谱。
