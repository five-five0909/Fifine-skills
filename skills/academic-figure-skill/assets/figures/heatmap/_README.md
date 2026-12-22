# 热图资产

在此放置热图的生产脚本及其 300dpi PNG 预览图。

## 预期变体

- `expression_clustered.R` — 带行/列树状图的表达热图（ComplexHeatmap）
- `correlation_lower.py` / `.R` — 带下三角掩码的相关矩阵
- `multi_annotation.R` — 多注释热图（通路、p 值、条件注释条）
- `split_heatmap.R` — 使用 row_split 和 column_split 的热图
- `snp_effects.R` — 使用发散色阶的 SNP 效应矩阵

## 需要保留的模式级参数

- 树状图宽度（6-8mm）和线宽（0.5pt）
- colorRamp2 断点和颜色值
- 行/列名字号（5-6pt）和可见标签上限（约 50）
- 注释条宽度（每条 2-3mm）
- 图例合并（merge_legend = TRUE）
- 分割间隙宽度（2mm）
