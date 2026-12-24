# 审稿修改案例研究

整理的典型问题和改法。案例来自上游 skill，没有附出处，不要当作真实审稿记录引用。每个案例采用便于 LLM 检索的结构化格式：**问题 → 审稿意见 → 修复 → 教训**。审稿意见保留英文原文，后附中文释义。

---

## 案例 1：热图 — 默认红蓝 Colormap

**图型：** 基因表达热图（R/ComplexHeatmap）
**目标期刊：** Nature Genetics

**问题：** 使用了 ComplexHeatmap 默认的红-白-蓝色阶，过渡生硬。500 多个基因的行名使标签无法阅读。

**审稿意见：** "The heatmap color scale makes it difficult to discern subtle expression differences. The row labels are illegible. Please improve readability."（色阶难以分辨细微的表达差异，行标签无法辨认，请提高可读性。）

**修复：**
1. 换用带显式断点的 `colorRamp2`：`c(-2, 0, 2)` → `c("#0072B2", "#F7F7F7", "#D55E00")`，经由中性白形成更平滑的过渡
2. 把显示的基因减少到前 50 个（按方差），并用 `row_annotation` 标注关键通路
3. 为精简后的基因集设置 `row_names_gp = gpar(fontsize = 5)`，使标签在印刷尺寸下可读

**教训：** 审稿人看热图时首先检查的是能不能看清。过渡生硬的默认色阶会掩盖细微模式。行/列标签过密是热图被拒最常见的单一原因。

---

## 案例 2：箱线图 — 没有单个数据点

**图型：** 组间比较箱线图（Python/seaborn）
**目标期刊：** Cell Reports

**问题：** 箱线图只显示箱体和须线，没有单个数据点。样本量小（每组 n=4）。

**审稿意见：** "With n=4 per group, boxplots alone are insufficient. Please show individual data points to allow assessment of the underlying distribution."（每组 n=4 时，仅有箱线图不够，请显示单个数据点，以便评估底层分布。）

**修复：**
1. 在箱线图上叠加 `stripplot`（或 `swarmplot`），设置 `alpha=0.7`
2. 使用与箱体颜色匹配的 `palette`
3. 在坐标轴标签中加入确切的 n 值：`"Wild-type (n=4)"`、`"Mutant (n=4)"`

**教训：** 每组 n < 10 时，始终显示单个数据点。小样本量的箱线图可能掩盖双峰分布或离群值，从而改变统计解读。这已是 Cell Press 各期刊的标准要求。

---

## 案例 3：火山图 — 缺少显著性阈值

**图型：** 火山图（Python/matplotlib）
**目标期刊：** Nature Communications

**问题：** 火山图中所有点都是同一种颜色，没有标出显著性或倍数变化阈值。

**审稿意见：** "Please indicate the significance threshold (adjusted p-value < 0.05) and fold-change cutoff on the volcano plot. Key genes of interest should be labeled."（请在火山图上标出显著性阈值（校正 p 值 < 0.05）和倍数变化截断值，并标注重点关注的基因。）

**修复：**
1. 在 `-log10(0.05)` 处添加水平虚线，表示校正 p 值阈值
2. 在 `log2FC = ±1` 处添加垂直虚线，表示倍数变化截断值
3. 用颜色区分数据点：灰色（NS）、蓝色（显著 + 低 FC）、红色（显著 + 高 FC）
4. 用带引线的 `ax.annotate` 标注显著性排名前 10 的基因

**教训：** 没有阈值的火山图只是一张散点图。审稿人期望在图上直接看到筛选标准。基因标注应有选择性：只标注排名靠前的命中基因，以及有特定生物学意义的基因。

---

## 案例 4：多 Panel 图 — 样式不一致

**图型：** 4-panel 组合图（Python/matplotlib）
**目标期刊：** Science Advances

**问题：** 四个 panel 由不同脚本生成，字号、配色和坐标轴样式略有差异。即使在缩略图尺寸下也能看出不一致。

**审稿意见：** "The figure panels appear to have been generated separately with inconsistent formatting. Please ensure uniform styling across all panels."（各 panel 似乎是分别生成的，格式不一致，请确保所有 panel 样式统一。）

**修复：**
1. 创建共享的 `mpl.rcParams` 设置块，在生成任何 panel 之前应用
2. 定义全局颜色字典，用于所有 panel
3. 用 `gridspec` 强制 panel 尺寸相等
4. 在相同位置、以相同字体添加一致的 panel 标签（a, b, c, d）

**教训：** 多 panel 图必须看起来是一个统一的整体，而不是四张单独的图拼在一起。共享的样式块、颜色字典和布局网格不可或缺。

---

## 案例 5：柱状图 — 数据分布被隐藏

**图型：** 带误差棒的柱状图（R/ggplot2）
**目标期刊：** eLife

**问题：** 柱状图显示 RNA-seq 验证 qPCR 数据（n=3）的均值 ± SEM，看不到单个数据点。

**审稿意见：** "eLife policy requires showing individual data points for experiments with n < 10. Please revise."（eLife 政策要求 n < 10 的实验显示单个数据点，请修改。）

**修复：**
1. 从 `geom_bar(stat="summary")` 换成 `geom_col(data=means)` + `geom_point(data=raw, position=position_jitter(width=0.1))`
2. 用 `geom_errorbar` 表示 SEM
3. 数据点颜色与柱子匹配

**教训：** eLife 等多家期刊现已明确要求小样本量实验显示单个数据点，这正在成为业界普遍标准。默认显示数据点，除非有具体理由不这样做。

---

## 案例 6：折线图 — 对比度不足

**图型：** 多线时间序列（Python/matplotlib）
**目标期刊：** Cell

**问题：** 六个处理组用彩色线条绘制，但其中三种颜色过于相似（三种深浅的蓝色）。审稿人无法区分各组。

**审稿意见：** "The color choices for the different treatment groups are difficult to distinguish in print. Please use more distinctive colors or add line style differentiation."（不同处理组的颜色在印刷品中难以区分，请使用区分度更高的颜色，或增加线型区分。）

**修复：**
1. 把配色从 6 种颜色减少到 3 种有语义的颜色 + 2 种线型（用实线与虚线做成对比较）
2. 用直接注释（在每条线上标注）代替图例
3. 添加低调的纵向底纹，区分实验阶段

**教训：** 一张图上超过 4 种颜色就难以追踪。用线型、直接标注或分面减少颜色数量。必须用不同颜色时，确认它们在灰度印刷中也能区分。

---

## 案例 7：UMAP — 聚类未标注

**图型：** UMAP/t-SNE 可视化（R/ggplot2 或 Python/scanpy）
**目标期刊：** Cell Systems

**问题：** UMAP 图用 scanpy 默认颜色显示了 12 个聚类，但图上没有聚类标签或生物学解读。

**审稿意见：** "The UMAP clusters need to be labeled with their cell type identities. A legend alone is insufficient — please add direct labels or at minimum annotate major populations."（UMAP 聚类需要标注细胞类型身份。仅有图例不够，请添加直接标签，或至少标注主要细胞群。）

**修复：**
1. 用 `geom_text` / `ax.annotate` 在质心位置添加聚类身份标签
2. 使用自定义定性配色（不是 scanpy 默认配色）
3. 添加小插图，显示关键细胞群的标记基因表达
4. 减小点的尺寸，使重叠的细胞群更易看清

**教训：** 单细胞论文中的聚类图需要在图上给出生物学解读，而不能只写在图注里。直接标注主要细胞群。细胞数 >50K 时减小点的尺寸，并考虑栅格化或等高线图。

---

## 案例 8：相关性热图 — 缺失值

**图型：** 相关性矩阵（Python/seaborn）
**目标期刊：** Nature Methods

**问题：** 相关性热图只显示下三角。上三角为空（未做遮罩），留下的空白看起来像是出错了。

**审稿意见：** "The upper triangle of the correlation matrix appears to contain missing data. Please either mask it properly or show the full matrix."（相关性矩阵的上三角似乎有缺失数据，请正确遮罩，或显示完整矩阵。）

**修复：**
1. 上三角使用 `np.triu` 遮罩，并填充中性灰（`#F0F0F0`）
2. 在每个单元格中以文本注释添加相关系数（fontsize=5）
3. 应用自定义发散型 colormap，并显式把中心设为 0

**教训：** 遮罩对称矩阵的一部分时，要让遮罩在视觉上与“无数据”区分开。中性灰填充表明这是有意遮罩，空白则会被读成缺失数据。

---

## 案例 9：系统发育树 — 末端标签难以辨认

**图型：** 系统发育树（R/ggtree）
**目标期刊：** Nature Ecology & Evolution

**问题：** 树有 200 多个末端，所有末端标签都以默认字号显示。在印刷尺寸下标签完全无法辨认。

**审稿意见：** "Tip labels are unreadable. Please increase font size or show only taxonomically informative labels."（末端标签无法阅读，请增大字号，或只显示有分类学信息的标签。）

**修复：**
1. 只保留主要分支的科/属级标签
2. 为重点关注的分类群添加彩色分支高亮
3. 把完整的末端标签移到补充表格
4. 把保留标签的字号增大到 6pt

**教训：** 末端数 >50 的系统发育树不应在正文图中标注每个末端。选择能支持生物学叙事的标签，并在补充材料中提供完整标签。

---

## 案例 10：示意图/模型图 — 视觉语言不一致

**图型：** 生物学模型示意图（BioRender/Illustrator）
**目标期刊：** Nature Cell Biology

**问题：** 示意图混用手绘元素、BioRender 图标和不同字体族的文本框，视觉上支离破碎。

**审稿意见：** "The model figure would benefit from a more unified visual style. Different graphical elements appear to come from different sources."（模型图应采用更统一的视觉风格，不同的图形元素似乎来自不同来源。）

**修复：**
1. 用单一工具（BioRender）重建整张示意图，保证视觉一致
2. 使用统一配色：所有蛋白用一组颜色，所有细胞结构用另一组
3. 统一箭头样式（激活 = 实心箭头，抑制 = T 形线），线宽保持一致
4. 所有文本标签使用统一字号的 Arial 字体

**教训：** 与数据图一样，示意图也会按视觉连贯性来评判。混用不同工具的视觉风格会立刻被看出来。用一种工具、一套明确的视觉系统来制作示意图。

---

## 如何使用本文件

生成与上述案例类似的图时，在决策中参考相关案例。遇到值得记录的新修改场景时，用相同的结构化格式追加。每增加一个案例，本文件的价值就增加一分。
