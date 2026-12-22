# 多 panel 图资产

在此放置多 panel 组合图的生产脚本及其 300dpi PNG 预览图。

## 预期变体

- `fig1_2x2_gridspec.py` — 带共享图例和 panel 标签的 2×2 网格
- `fig1_3x2_patchwork.R` — 混合 panel 类型的 3×2 布局（R/patchwork）
- `irregular_1large_2small.py` — 不规则布局：1 大 + 2 小 panel
- `cns_figure1_discovery.py` — 完整的 Figure 1：火山图 + 热图 + 箱线图 + 模型图

## 需要保留的模式级参数

- gridspec 的 width_ratios 和 height_ratios
- wspace 和 hspace 的值
- panel 标签的位置（左上角偏移）和字体（粗体 8-9pt）
- 共享或独立 colorbar 的位置
- 整图尺寸的计算（panel 宽度 + 间隙必须符合期刊限制）
- 图例统一策略（单个外置图例，或每行共享）
