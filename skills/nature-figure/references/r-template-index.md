# 私有 R 模板改编

当用户选择 R，并提供或提到已有的 R 绘图模板集时，使用本参考。把这类材料视为私有工作上下文。不要在面向用户的输出中透露源模板集的绝对路径、文件夹名、文件名、截图、来源或任何可识别的标签。

## 隐私规则

- 绝不在生成的代码、报告、注释或最终回复中包含本地绝对路径。
- 绝不提及原始源文件、文件夹、模板编号、课程名、下载位置、聊天附件或私有文档名。
- 模板有用时，按图表家族做通用描述：“一个分组柱状图模板”“一个 ComplexHeatmap 工作流”“一个生存绘图工作流”。
- 如果从私有模板中借用了可复用的思路，把最终代码重写为干净、自包含的脚本，使用中性的函数名和中性的注释。
- 如果用户问某种样式从何而来，说明它改编自所提供的工作材料，但不指明路径或源文件。

## 通用搜索策略

按图表家族和包名搜索私有材料，不要通过暴露路径来搜索：

```bash
find <private-template-root> -type f \( -name '*.R' -o -name '*.Rmd' -o -name '*.r' \)
rg -n "ggplot|patchwork|ComplexHeatmap|ggrepel|svglite|cairo_pdf|survminer|circlize" <private-template-root>
```

这些命令只保留在内部工作笔记中。不要把用户的私有根路径粘贴到最终回答里。

## 图表家族对照表

用下列通用家族决定要检查什么：

| 需求 | 搜索目标 |
|---|---|
| 柱状图与分组比较 | `geom_col`、`geom_bar`、`position_dodge`、`stat_compare_means` |
| 误差棒与点区间图 | `geom_errorbar`、`geom_pointrange`、`mean_se`、`stat_summary` |
| 堆叠或双向柱状图 | `position_stack`、`coord_flip`、带符号的值、成对的正/负柱 |
| 箱线图、小提琴图、配对图和云雨图式分布 | `geom_boxplot`、`geom_violin`、`geom_jitter`、配对样本标识 |
| 热图与带注释的热图 | `ComplexHeatmap`、`HeatmapAnnotation`、`pheatmap`、`geom_tile` |
| 相关性图、散点图、气泡图和火山图 | `geom_point`、`geom_smooth`、`ggrepel`、`logFC`、`pvalue`、气泡大小标度 |
| PCA、PCoA、NMDS、tSNE、UMAP | `prcomp`、`cmdscale`、`vegan`、`Rtsne`、`Seurat`、嵌入坐标 |
| 生存、Cox、亚组、ROC、森林图 | `survival`、`survminer`、`coxph`、`forestplot`、`timeROC`、风险比 |
| 富集与通路汇总 | `clusterProfiler`、`GSEA`、`enrichGO`、`enrichKEGG`、点图、山脊图 |
| 环形图、基因组、系统发育、染色体 | `circlize`、`ggtree`、`karyoploteR`、基因组区间轨道 |
| 单细胞与组学工作流 | `Seurat`、标志基因、差异表达、细胞类型注释 |
| 地图、解剖图与空间汇总 | `sf`、`maps`、`gganatogram`、空间坐标 |
| 雷达图、棒棒糖图、哑铃图、UpSet、Venn、Sankey | `ggradar`、`geom_segment`、`UpSetR`、`ggalluvial`、集合运算 |

## 改编清单

改编私有模板时：

- 保留有用的数据整理、统计和 geom。
- 把模板专用的颜色替换为图级语义调色板。
- 把字体统一为最终尺寸下 5-7 pt 的文本和 8 pt 粗体小写 panel 标签。
- 把只输出 PNG/PDF 的脚本改为导出 SVG/PDF/TIFF。
- 移除不支持核心结论的装饰元素。
- 确保每项统计比较都在图注或源数据说明中给出 `n`、中心、离散程度、检验和校正信息。
- 对图像 panel，在私有 QA 说明中记录原始文件、裁剪、对比度、比例尺校准，以及任何拼接或伪彩处理。
- 最终代码应自包含；除非用户明确要求保留该工作流，否则不应依赖原来的私有文件夹结构。
