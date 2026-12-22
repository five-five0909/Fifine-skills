# 基础图资产

在此放置箱线图、散点图、柱状图和折线图的生产脚本，每个脚本附一张 300dpi PNG 预览图。

## 预期变体

- `box_n5_stripplot.py` — 带单个数据点的箱线图，每组 n<10
- `box_multi_group.R` — 带显著性括号的多组箱线图
- `scatter_regression.py` — 带线性回归和置信带的散点图
- `scatter_correlation.R` — 带边缘分布的相关性散点图
- `bar_with_points.py` — 叠加单个数据点的柱状图
- `bar_grouped.R` — 带误差线的分组柱状图
- `line_time_series.py` — 带 SEM 阴影带的多线时间序列
- `line_dose_response.R` — 带直接标注的剂量-反应折线图

## 需要保留的模式级参数

- 按样本量设定的点大小和抖动宽度
- 柱宽（0.6-0.7）和间距
- 误差线类型（SEM、SD 或 CI）和线宽
- 统计括号的高度和字号
- 线条数量上限（每图 ≤4）和直接标注的位置
