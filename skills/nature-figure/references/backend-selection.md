# 后端选择

开始绘图任务时，如果用户尚未指定后端，请用户选择 **Python 或 R**。这是阻塞性关卡：提问后停下，等待用户回答。不要仅因为任务涉及模拟、类 NumPy 数据或自定义布局就推断用 Python，也不要仅因为任务与生物学或组学相关就推断用 R。

只在以下任一情况下使用决策表：

- 用户明确要求你推荐或选择后端；
- 用户提供了明确属于某种语言的工作流或文件，例如 `.R` 脚本、RDS 对象、Python notebook 或已有的 Python 绘图代码。

## 快速决策表

| 推荐 R 的情况 | 推荐 Python 的情况 |
|---|---|
| 用户带来 R 脚本、RData/RDS、Seurat 对象、DESeq2/limma 输出、生存模型或 ggplot 模板 | 数据管线已经是 Python、NumPy/Pandas 数组、PyTorch/TensorFlow 输出、图像数组或模拟输出 |
| 目标图以 `ggplot2`、`patchwork`、`ComplexHeatmap`、`ggtree`、`circlize`、`survminer`、`maftools` 或 Seurat/UMAP 为主 | 目标图需要底层自定义布局、Matplotlib patches、图像版、子图 mosaic 或自定义绘图图元 |
| 用户提供了 R 模板集或已有的 R 绘图工作流 | 用户想要使用 matplotlib/seaborn/statsmodels 且不依赖 R 的自包含脚本 |
| 热图注释的生物学信息丰富且有多层 | 图像 panel 和定量 panel 需要精细的像素/坐标轴控制 |

如果两种后端都能胜任，尊重用户的偏好。不要只为美观而切换后端。

## 后端独占规则

后端选择不只是语法偏好，它决定了整个交付物的图形引擎。选定 Python 或 R 之后，以下所有工作都使用该后端：

- 绘图脚本；
- 包含绘图的模拟数据示例；
- PNG/TIFF 预览文件；
- SVG/PDF/TIFF 导出；
- 视觉 QA 渲染和最终布局检查。

不要用未选中的后端生成替代预览或导出。例如，用户选了 R 而缺少 `Rscript` 时，不要用 Python/matplotlib 近似这张图。用户选了 Python 而缺少 `matplotlib` 或其他必需的 Python 绘图包时，不要用 R/ggplot2/ComplexHeatmap 近似这张图。停下，报告所选后端的阻塞原因，并提供所选后端的脚本及安装/运行说明，或请求安装所选后端依赖的许可。

未选中的语言只允许用于非视觉的辅助工作，例如在所选后端绘图之前列出文件、检查 CSV 维度、解压归档或转换数据文件。它不得导入绘图库、打开图形设备、保存图像/矢量文件或决定视觉布局。

## 默认技术栈

### R

- 核心绘图：`ggplot2`
- 多 panel 组装：`patchwork`
- 热图：`ComplexHeatmap`、`circlize`
- 直接标注：`ggrepel`
- 生存/临床：`survival`、`survminer`、`forestplot`、`ggplot2`
- 单细胞/组学：`Seurat`、`SingleCellExperiment`、`ComplexHeatmap`、`ggtree`
- 导出：`svglite`、`grDevices::cairo_pdf`、`ragg`

### Python

- 核心绘图：`matplotlib`
- 统计图：`seaborn`
- 布局：`subplot_mosaic`、`GridSpec`
- 表格/模型输出：`pandas`、`numpy`、`statsmodels`
- 图像：`matplotlib.imshow`、`skimage`，需要时使用 `tifffile`
- 导出：`fig.savefig(... .svg/.pdf/.tiff)`、`svg.fonttype='none'`、`pdf.fonttype=42`

## 混合工作流规则

最终组装和所有视觉输出都使用选定的绘图后端。只有当未选中的语言负责非视觉的数据准备、由选定后端组装图时，混合工作流才是合理的。此时：

1. 把干净的源数据导出为列名稳定的 CSV/TSV。
2. 在选定后端中组装最终图。
3. 把源数据文件放在绘图脚本旁边。
4. 除非用户明确更改选定的后端，否则不要用未选中的后端拼接、预览、做 QA 渲染或导出最终图像/矢量输出。

## 推荐措辞

措辞要直接：

```text
这张图我推荐用 R，因为主要工作量在于 ComplexHeatmap 式的组学注释和
patchwork 组装。导出契约仍保持 SVG/PDF/TIFF，且文本可编辑。
```

```text
这张图我推荐用 Python，因为关键 panel 是带定量叠加层的自定义图像版，
并采用 subplot_mosaic 布局。Matplotlib 对栅格层和矢量层的控制更精细。
```
