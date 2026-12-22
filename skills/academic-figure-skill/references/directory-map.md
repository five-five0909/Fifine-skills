# 图型目录映射

把用户用语（中文 + 英文）映射到确切的 `assets/figures/<dir>/` 路径。
Step 4 先读取此表，图型未匹配时再回退到 `ls figures/`。

**用法：** 在 "Keywords" 列中找到用户的描述 → 使用对应的确切目录路径。
一个用户请求可能匹配多个目录，由引擎选择语义最接近的一个。

| Directory（目录） | Keywords（用户用语） | 产出内容 |
|-----------|--------------------------|-----------------|
| **GroupedBarChart** | 分组柱状图, grouped bar, 分组条图, bar chart with error bars, 横向柱状图 | 分组柱，带单个数据点 + 误差线 + 显著性标注 |
| **BarAblation** | 消融实验, ablation, 模块拆除, 组件移除对比, remove-one-at-a-time | 消融实验柱状图 — 每根柱显示移除一个组件后的性能 |
| **BarComparison** | 模型对比, method comparison, 算法对比, benchmark, 性能对比, model vs model | 并排的方法对比柱状图 |
| **BarCategorical** | 分类柱状图, category bar, 类别统计, correctness by category, 子类别, subcategory | 按类别 / 子类别分组的柱状图，显示计数或得分 |
| **BarComposition** | 组成柱状图, composition bar, 堆叠构成, brute force, rewriting, 重写比例 | 组成/拆分柱状图 — 每个组成部分贡献的比例 |
| **BarDistribution** | 分布柱状图, distribution bar, 自校正, self-correction, 前后对比 | 分布风格柱状图 — 前后对比、自校正 panel |
| **StackedBarScatter** | 堆叠柱状散点, stacked bar scatter, 堆叠柱+散点, jitter bar scatter | 叠加散点/抖动点的堆叠柱状图 |
| **GroupedViolin** | 分组小提琴, grouped violin, 小提琴+散点, violin with points | 带单个数据点和显著性括号的小提琴图 |
| **Violin** | 小提琴图, violin plot, 小提琴 | 标准小提琴图 |
| **3DHeatmap** | 3D热图, 3D heatmap, 三维热图, Heatmap3D, 3D热图 | 通过 ComplexHeatmap::Heatmap3D() 绘制的 3D 热图 |
| **heatmap** | 热图, heatmap, 表达热图, 聚类热图, expression heatmap | 通用热图，带聚类、行/列树状图、z-score 配色 |
| **DensityHeatmap** | 密度热图, density heatmap, 分布热图, distribution as heatmap | densityHeatmap()，带注释 + 附加的 Heatmap |
| **Frequency_3DHeatmap** | 3D频率热图, frequency heatmap, 频率统计热图, Sturges | 3D 频率热图，use_3d=TRUE，采用 Sturges 分箱 |
| **CorrelationMatrix** | 相关矩阵, correlation matrix, 相关性热图, correlation heatmap, ggpairs, pair plot | 通过 ggpairs 绘制的相关矩阵，含上/下/对角 panel |
| **GroupedCorrelationMatrix** | 分组相关矩阵, grouped correlation, 组间相关矩阵, group relation, 分组相关热图 | 带组级注释的相关矩阵 |
| **PCA** | PCA, 主成分分析, 主成分, principal component | 通过 FactoMineR/ggplot2 绘制的 PCA，带 95% 置信椭圆 |
| **RDA** (via cross-type from PCA) | RDA, 冗余分析, 冗余, redundancy analysis | RDA 三序图（样本 + 物种 + 环境因子箭头） |
| **AUROC** | AUROC, ROC, ROC曲线, AUC, receiver operating | 多模型 AUROC 曲线 |
| **ConfusionMatrix** | 混淆矩阵, confusion matrix, 分类评估, sector confusion | 带 Precision/Recall/F1 的扇形混淆矩阵 |
| **Radar** | 雷达图, radar, 极坐标, polar, 蜘蛛图, spider chart | 多轴雷达/极坐标对比 |
| **SankeyDiagram** | 桑基图, Sankey, 流图, 流量图, flow diagram | 多层级 Sankey 流向图 |
| **RidgePlot** | 山脊图, ridge plot, ridgeline, 密度山脊, 分布山脊 | 山脊密度图（ggridges 风格） |
| **KernelDensity** | 核密度, kernel density, KDE, 密度估计, 2D密度 | 带等高线的 2D 核密度估计 |
| **MarginalDensity** | 边际密度, marginal density, 边际散点密度, scatter+marginal | 带边际密度分布的散点图 |
| **PairedBoxScatter** | 配对箱线, paired box, 配对箱散点, before-after box | 带连接线的配对箱线-散点图 |
| **MantelCorrelation** | Mantel相关, Mantel test, 环境因子相关, microbial correlation | 用 linkET 绘制的 Mantel 相关图 — 热图 + 连接曲线 |
| **Manifold** | 流形, manifold, 流形可视化, Swiss roll, diffusion | 流形可视化 / Swiss roll / 扩散图 |
| **LineTrend** | 趋势线, trend, 时间序列, time series, 折线图, 参数扫描, sweep | 折线/趋势图 — 时间序列、参数扫描、训练后趋势 |
| **MarkerGeneDotPlot** | 标记基因点图, marker gene, dot plot, 基因表达点图 | 标记基因表达点图 |
| **volcano** (via `volcano/`) | 火山图, volcano, 差异表达, differential expression | 带显著性阈值的火山图 |
| **UpSet** (via cross-type from ConfusionMatrix) | UpSet, upset plot, 交集图, 集合交集 | UpSet 交集图 |
| **Forest** (via cross-type from Bar) | 森林图, forest plot, CI, 置信区间, 效应量 | 带置信区间的森林图 |
| **Single-cell** (via cross-type from PCA) | 单细胞轨迹, pseudotime, trajectory, 单细胞动力 | 单细胞轨迹 / 拟时序图 |
| **Bubble Scatter** (via cross-type from Scatter) | 气泡散点, bubble, 气泡图, bubble scatter | 以气泡大小表示第三个变量的散点图 |
