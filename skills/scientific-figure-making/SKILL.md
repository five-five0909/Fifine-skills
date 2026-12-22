---
name: scientific-figure-making
description: 为学术论文、幻灯片和报告制作发表级 matplotlib 图表，包括柱状图、趋势图、散点图、热图和多 panel 布局。触发词：scientific figure、publication-ready figure、matplotlib、bar、trend、scatter plot、heatmap、multi-panel、科研绘图、论文图表、柱状图、趋势图、散点图、热图。
---


# 科学图表制作

仅在需要时打开 `references/`；不要预先加载所有文件。从下表开始，再沿已打开文档中的链接继续（并通过 [references/demos.md](references/demos.md) 进入 `figure_*` 代码），而不是一开始就加载整套参考资料。

## 何时加载本 skill

- 用于**论文、幻灯片或报告**、且必须符合**本仓库发表级外观**（字体、配色、spine、图例、导出）的 Matplotlib 图表。
- 在科学图表场景中涉及**分组柱状图、趋势线、热图、多 panel 网格**或 **PDF/SVG/高 DPI** 输出的请求。
- 提到 **figures4papers** 的 `figure_*` 项目，或要求“与仓库图表同样的风格”。

## 何时不要加载

- **Plotly、Altair、Bokeh** 或其他交互式 / 以 Web 为先的绘图。
- **仅用于 EDA** 的图：在有发表目标之前，seaborn 或 pandas 已经够用。
- 主要工作流是 **3D、GIS** 或**非 matplotlib** 工具。
- **以 Illustrator / Figma 为先**的排版或信息图（不是 matplotlib 数据图）。

## 相关文件

| 文件 | 何时打开 |
|------|-----------|
| [references/tutorials.md](references/tutorials.md) | 端到端演练（柱状图、趋势图、热图） |
| [references/api.md](references/api.md) | 函数签名、`PALETTE`、校验规则 |
| [references/common-patterns.md](references/common-patterns.md) | 布局模式、图例 panel、印刷可辨的柱状图 |
| [references/design-theory.md](references/design-theory.md) | 字体排印、导出策略、配色理由 |
| [references/demos.md](references/demos.md) | figures4papers 中规范的 `figure_*` 演示链接 |
