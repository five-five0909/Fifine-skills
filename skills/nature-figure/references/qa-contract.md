# QA 契约

在最终交付之前、提交返修材料之前，以及图中包含显微图像、印迹、凝胶、临床亚组分析或统计论断时，使用本参考。期刊规则会变化，因此最终投稿时要核实目标期刊最新的作者指南。以下数值是面向 Nature 系列风格工作的保守默认值。

## 需要核实的现行官方参考

- Nature 研究图指南：`https://research-figure-guide.nature.com/`
- Nature 制作/导出 panel：`https://research-figure-guide.nature.com/figures/building-and-exporting-figure-panels/`
- Nature 图的准备/规格：`https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/`
- Nature 首次投稿与统计指南：`https://www.nature.com/nature/for-authors/initial-submission`
- Nature 格式指南：`https://www.nature.com/nature/for-authors/formatting-guide`
- Journal of Cell Biology 图/视频指南，用于以显微为主的图像 QA：`https://rupress.org/jcb/pages/fig-vid-guidelines`
- Elsevier/Cell 系列图像处理基准：`https://www.sciencedirect.com/journal/the-cell-surface/publish/guide-for-authors`

## 投稿前清单

| 检查项 | 通过条件 |
|---|---|
| 核心结论 | 有一句话论断，且每个 panel 都与之对应 |
| 原型 | 图已声明原型和 panel 层级 |
| 后端独占 | 所有绘图、预览、导出和视觉 QA 渲染都由选定的后端产出 |
| 最终尺寸 | 单栏约 89 mm 或双栏约 183 mm，高度不超过目标期刊的上限 |
| 文本大小 | 正文/刻度/图例文本在最终尺寸下可读，密集的期刊图通常为 5-7 pt |
| Panel 标签 | 小写、粗体、靠近左上角，最终尺寸下通常为 8 pt |
| 可编辑文本 | SVG/PDF 文本保持可编辑；除非特殊符号无法避免，否则不把文本转为轮廓 |
| 字体 | 一致使用 Arial/Helvetica/sans-serif 回退 |
| 颜色 | 不用彩虹色图；红/绿不是唯一的编码方式；灰度打印仍可解读 |
| 图例策略 | 尽可能共享图例或直接标注；没有重复冗余的图例 |
| 统计 | 已记录 `n`、生物学/技术重复的定义、中心、离散程度、检验、校正和确切的比较 |
| 源数据 | 定量 panel 可追溯到干净的 CSV/TSV/XLSX 或脚本输出 |
| 栅格分辨率 | 照片/显微图像的分辨率足以满足最终尺寸；线条图尽可能使用矢量 |
| 显微比例 | 有经过校准的比例尺，而不只是放大倍数 |
| 图像完整性 | 已记录裁剪、对比度、伪彩、拼接、重复使用和原始文件来源 |
| 导出包 | 按要求一并交付脚本、源数据、SVG、PDF、TIFF/PNG 预览和 QA 说明 |

## 统计图注的最低要求

对每个定量 panel，记录：

```text
n 的定义：
生物学重复：
技术重复：
中心统计量：
离散程度/区间：
检验：
多重比较校正：
p 值显示方式：
源数据文件：
```

对机器学习/模型图，还要记录：

```text
训练/验证/测试划分：
随机种子数或折数：
指标定义：
置信区间或变异性定义：
基线定义：
```

## 图像完整性的最低要求

对每个图像 panel，记录：

```text
原始文件：
处理后文件：
裁剪：
亮度/对比度/gamma：
伪彩：
比例校准：
拼接：
在其他图中的重复使用：
对应的定量：
```

全局调整通常比局部选择性编辑更稳妥。如果某项调整改变了相关背景或条带的可见性，要明确标出，而不是悄悄把它归一化掉。

## 导出检查

只运行选定后端对应的导出代码块。如果该后端不可用，停下并报告缺失的运行时/包，而不是用另一种语言生成替代导出。

### Python

```python
import matplotlib as mpl
mpl.rcParams["svg.fonttype"] = "none"
mpl.rcParams["pdf.fonttype"] = 42
fig.savefig("figure.svg", bbox_inches="tight")
fig.savefig("figure.pdf", bbox_inches="tight")
fig.savefig("figure.tiff", dpi=600, bbox_inches="tight")
```

### R

```r
svglite::svglite("figure.svg", width = width_mm / 25.4, height = height_mm / 25.4)
print(plot)
dev.off()

grDevices::cairo_pdf("figure.pdf", width = width_mm / 25.4, height = height_mm / 25.4, family = "Arial")
print(plot)
dev.off()

ragg::agg_tiff("figure.tiff", width = width_mm / 25.4, height = height_mm / 25.4, units = "in", res = 600)
print(plot)
dev.off()
```

导出后打开 SVG/PDF，确认文本可以选中、标签不重叠，且图在最终印刷尺寸下仍可读。
