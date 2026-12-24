# 幻灯片、海报和报告用的 matplotlib 图

大字号、远距离可读的图。投稿图不用本模块，也不要把这里的图缩小后投稿。

## 规则

- 先问清或按常规取画布：16:9 整页约 13.3 × 7.5 英寸，半页约 6 × 5 英寸。
- 正文 18–24 pt，线宽 1.5–3 pt；一张图只讲一个结论，标题直接写结论。
- 配色用 `../../references/figure-standard.md` 第 4 节的 6 色，强调主角，其余用灰色。
- 柱状图从 0 开始。多次运行的结果叠加数据点或误差棒，并注明含义。
- 不用斜线等填充纹理，用直接标签区分。
- 导出 PNG（≥200 dpi）放进 PPT；需要可缩放时给 SVG。用 `check_export.py --slides` 检查 SVG，再打开 PNG 看一遍。

本模块示例里的 `apply_publication_style`、`finalize_figure` 等是约定的写法，仓库里没有现成实现，按 [references/api.md](references/api.md) 写进脚本。

## 参考文件

| 文件 | 何时打开 |
|---|---|
| [references/api.md](references/api.md) | 辅助函数签名和参数 |
| [references/tutorials.md](references/tutorials.md) | 柱状图、趋势图、热图的完整示例 |
| [references/common-patterns.md](references/common-patterns.md) | 宽画布、图例 panel 等布局 |
| [references/demos.md](references/demos.md) | figures4papers 的线上示例链接 |
