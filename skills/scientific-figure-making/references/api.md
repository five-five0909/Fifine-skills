# API 参考

本文档规定发表级图表的实现应遵循的约定、常量和函数签名。在你自己的代码中实现，或改写自 [figure_* 演示](demos.md)。

---

## 常量

### PALETTE

发表级图表的语义颜色映射。

```python
PALETTE = {
    "blue_main": "#0F4D92",
    "blue_secondary": "#3775BA",
    "green_1": "#DDF3DE", "green_2": "#AADCA9", "green_3": "#8BCF8B",
    "red_1": "#F6CFCB", "red_2": "#E9A6A1", "red_strong": "#B64342",
    "neutral": "#CFCECE", "highlight": "#FFD700",
    "teal": "#42949E", "violet": "#9A4D8E",
}
```

蓝色用于关键/所提方法，绿色用于提升，红色用于 baseline/对比，中性色用于背景。

### DEFAULT_COLORS

未向绘图辅助函数传入 `colors` 时使用的有序颜色列表：`[blue_main, green_3, red_strong, teal, violet, neutral]`。

---

## FigureStyle

```python
@dataclass(frozen=True)
class FigureStyle:
    font_size: int = 16
    axes_linewidth: float = 2.5
    use_tex: bool = False
    font_family: tuple[str, ...] = ("DejaVu Sans", "Helvetica", "Arial", "sans-serif")
```

- **font_size**：基础字号（大型柱状图 panel 用 24，紧凑图用 15-16）。
- **axes_linewidth**：spine 宽度（大型柱状图用 3，紧凑图用 2）。
- **use_tex**：仅在已安装 LaTeX 且需要数学标签时设为 `True`。
- **font_family**：无衬线字体的回退列表。

---

## 样式与布局

### apply_publication_style(style=None)

配置 matplotlib rcParams：spine（关闭顶部/右侧）、无边框图例、字体家族/字号、矢量导出选项。创建图之前调用一次。

```python
apply_publication_style(FigureStyle(font_size=24, axes_linewidth=3))
```

### create_subplots(nrows=1, ncols=1, figsize=None, **kwargs)

返回 `(fig, axes)`，其中 `axes` 是展平的 Axes 一维数组。以英寸为单位传入 `figsize=(width, height)`。

```python
fig, axes = create_subplots(2, 2, figsize=(12, 8))
```

### finalize_figure(fig, out_path, formats=None, dpi=300, close=True, pad=0.05, **kwargs)

把图保存为一种或多种格式（例如 `['png', 'pdf']`）。`formats` 为 None 时，使用 `out_path` 的扩展名，或默认使用 pdf/svg/eps。会创建父目录。返回已保存的 `Path` 列表。

```python
finalize_figure(fig, "output/result", formats=["png", "pdf"], dpi=300, pad=0.06)
```

---

## 绘图辅助函数

### make_grouped_bar(ax, categories, series, labels, ylabel='Value', colors=None, annotate=False)

绘制分组柱状图。`categories`：x 标签列表；`series`：数组列表（每组一个），长度与 categories 相同；`labels`：图例标签。返回最后一个 `BarContainer`（供 `annotate_bars` 使用）。

```python
make_grouped_bar(ax, ["A", "B", "C"], [[1,2,3], [2,1,2]], ["X", "Y"], ylabel="Score", annotate=True)
```

### annotate_bars(ax, bars, fmt='{:.2f}', fontsize=10, padding=3)

在 `BarContainer` 的每根柱上方添加文字。

```python
bars = make_grouped_bar(ax, cats, series, labels, annotate=False)
annotate_bars(ax, bars, fmt="{:.1f}", fontsize=12)
```

### make_trend(ax, x, y_series, labels, colors=None, ylabel=None, xlabel=None, show_shadow=True)

绘制多条线，可选不确定性带。`y_series`：1D 数组列表（长度与 `x` 相同）。

```python
make_trend(ax, epochs, [acc_a, acc_b], ["Model A", "Model B"], ylabel="Accuracy", show_shadow=True)
```

### make_heatmap(ax, matrix, x_labels=None, y_labels=None, cmap='magma', cbar_label=None, annotate=False)

绘制 2D 热图。可选添加 colorbar 标签和单元格标注。

```python
make_heatmap(ax, corr_matrix, x_labels=names, y_labels=names, cbar_label="Correlation")
```

### make_scatter(ax, x, y, label=None, color=None, size=50, alpha=0.7)

单系列散点图。`x`、`y` 必须是长度相同的 1D 数组。

```python
make_scatter(ax, x_vals, y_vals, label="Samples", color=PALETTE["blue_main"])
```

### make_sphere_illustration(ax, light_dir=(-0.5, 0.5, 0.8), resolution=128, alpha=0.6)

绘制模拟 3D 球体的 2D 着色圆盘。用于概念图。

```python
make_sphere_illustration(ax, light_dir=(-0.55, 0.65, 0.55), resolution=280)
```

---

## 校验规则

- 所有数值序列都转换为 numpy 数组；强制检查 1D/2D 和长度。
- `make_grouped_bar`：`len(categories)` 必须等于 `series` 的列数。
- `make_trend`：每个系列的长度必须与 `x` 相同。
- `finalize_figure`：支持的格式为 pdf、svg、eps、png、jpg、jpeg、tif、tiff。

视觉与导出约定见 [design-theory.md](design-theory.md)。

## 约定

- 脚本输出保存到项目的 `figures/` 目录（或用户给定的路径），使用稳定的基本文件名；`finalize_figure` 会按需创建父目录。
- 在批处理或 headless 运行中，在 `import matplotlib.pyplot` 之前设置非交互式后端（例如 `matplotlib.use("Agg")`）。
- 对比内容、panel 数量、颜色角色、分辨率或数据布局说明不足且会影响图的结果时，先与用户确认再定稿。

## 相关文件

- [SKILL.md](../SKILL.md) — 何时加载本 skill
- [demos.md](demos.md) — 规范的 `figure_*` 仓库链接
- [common-patterns.md](common-patterns.md) — 布局、图例 panel、印刷可辨的编码
- [design-theory.md](design-theory.md) — 设计理由和 rcParams 风格预设
- [tutorials.md](tutorials.md) — 端到端示例，以及三个核心教程之外的指引
