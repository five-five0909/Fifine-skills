# 发表级图表设计理论（提炼自仓库脚本）

本理论从 [figures4papers](https://github.com/ChenLiu-1996/figures4papers) 仓库中的 Python 绘图脚本（`figure_*` 项目文件夹）归纳而来。这些演示的链接见 [demos.md](demos.md)。

## 1) 核心 Matplotlib 样式体系

主导风格是极简、高对比度、面向发表：

- 字体排印：
  - 主要：`font.family = 'helvetica'`（16 个脚本使用）。
  - 次要例外：`font.family = 'sans-serif'`（2 个脚本，主要是几何示意图）。
  - 可移植性实用建议：优先使用回退字体栈 `['Arial', 'Helvetica', 'DejaVu Sans', 'sans-serif']`。
- 字号层级：
  - 大型 panel 柱状图/对比图：`font.size = 24`、`axes.linewidth = 3`。
  - 论文子图/紧凑分析图：`font.size = 15-16`、`axes.linewidth = 2`。
- 坐标轴清理：
  - `axes.spines.right = False`
  - `axes.spines.top = False`
- LaTeX 用法：
  - `text.usetex = True` 出现在大量使用 TeX 的脚本中（6 个文件），尤其是需要大量数学标签时。
- 矢量文字：
  - 需要在矢量导出中保留可编辑文字时，使用 `svg.fonttype = 'none'`。

## 2) 导出与输出策略

- DPI 默认值：
  - 标准：`dpi=300`（占主导：23 次保存调用）。
  - 非常密集的柱状图 panel：`dpi=600`（用于 ImmunoStruct 柱状图）。
- 布局收尾：
  - `fig.tight_layout(pad=2)` 是默认的收尾步骤（出现 21 次）。
  - `pad=1` 用于紧凑的多 panel 图。
- 大多为不透明白底输出；边到边的复合图偶尔使用 `bbox_inches='tight'` 并显式设置 `pad_inches`。

## 3) 色彩理论与配色结构

仓库使用一致的语义配色家族：

- 锚定/品牌蓝：
  - `#0F4D92` 和 `#3775BA`（重点关注的方法 / 参考 baseline）。
- 绿色性能色阶（通常表示逐步增益）：
  - `#DDF3DE`、`#AADCA9`、`#8BCF8B`。
- 暖红/粉色对比色阶：
  - `#F6CFCB`、`#E9A6A1`、`#B64342`。
- 中性辅助灰：
  - `#CFCECE`、`#767676`、`#4D4D4D`、`#272727`。
- 偶尔使用的强调/高亮色：
  - 金色 `#FFD700`、近洋红 `#EA84DD`、青绿 `#42949E`、紫罗兰 `#9A4D8E`。

设计意图：

- 蓝色用于“所提”方法或关键方法。
- 绿色色阶用于相关的正向结果/提升。
- 粉/红色阶用于替代方案或对比。
- 中性色保留给 baseline 和背景类别。

## 4) 布局与构图逻辑

常见的几何/布局决策：

- **超宽画幅**：对于多指标比较（例如 3-4 个指标），仓库使用极宽的画布（例如 `figsize=(45, 12)` 或 `(28, 6)`）。这样可避免纵向拥挤，让各指标从左到右作为叙事来阅读。
- **专用图例 panel**：在复杂的多坐标轴图中，常有一个子图仅用于图例（`ax.set_axis_off()`）。这样数据 panel 保持干净，图例框也不会遮住关键数据区域。
- **分类抽象**：分类柱通常隐藏 x 刻度标签（`ax.set_xticks([])`），改为依靠图例/标题。在多个指标上比较许多方法时尤其有效。
- **动态 y 轴缩放**：手动把 y 轴范围收紧到相关区间（通常由 `data.min() - data.std()` 得出），强调相对差异而不是绝对数值。
- **一致性优先于修饰**：多 panel 的一致性优先于单个坐标轴的修饰。同一行的所有子图使用相同的字号、线宽和颜色语义映射。

## 5) 柱状图编码策略

用于发表级分组/消融柱状图：

- **就地标注**：科学数值通常以大字号（36pt）直接标在柱上方（`ax.text`），无需网格也能读出精确数字。
- **手动刻度定位**：使用 `FixedLocator` 精确控制 y 轴刻度粒度。
- **强边框处理**：柱使用黑色边框（`edgecolor='black'`），`linewidth=1.5-3`，得到清晰分隔。
- **基于 alpha 的消融**：消融研究通常使用同一主色（例如 `blue_secondary`）和不同的 `alpha`（0.2 到 1.0）来表示方法的“完整程度”。
- **Hatch 编码**：可选的 hatch 通道（斜线/反斜线/圆点）用于叠加子类型，使其在灰度印刷中仍可辨认。

## 6) 趋势/折线编码策略

- 限制每个坐标轴的线条数量（通常 2-4 条主曲线）。
- 使用一致的线宽，约 `2-3`，并控制 alpha。
- 需要时用 `fill_between` 表示不确定性。
- 网格保持最少或不画；依靠坐标轴刻度和直接读取图例。

**极坐标 / 雷达图**：系列数量要在发表尺寸下仍然可读；线宽和标签纪律与笛卡尔坐标趋势图相同。仓库示例位于 `figure_VIGIL`（见 [demos.md](demos.md)）。

## 7) 散点/示意图编码策略

- 密集的几何场景使用较低的 alpha 和柔和的填充。
- 重要的轨迹/关系使用饱和的暖色强调并配箭头。
- 概念图通常移除坐标轴刻度。

## 8) 推荐的可复用 rcParams 预设

```python
PUBLICATION_RCPARAMS = {
    "font.family": ["Arial", "Helvetica", "DejaVu Sans", "sans-serif"],
    "font.size": 16,            # 大型对比柱状图用 24
    "axes.spines.right": False,
    "axes.spines.top": False,
    "axes.linewidth": 2.5,      # 大型柱状图用 3，紧凑图用 2
    "legend.frameon": False,
    "svg.fonttype": "none",
}
```

## 9) 推荐的默认配色

```python
PALETTE = {
    "blue_main": "#0F4D92",
    "blue_secondary": "#3775BA",
    "green_1": "#DDF3DE",
    "green_2": "#AADCA9",
    "green_3": "#8BCF8B",
    "red_1": "#F6CFCB",
    "red_2": "#E9A6A1",
    "red_strong": "#B64342",
    "neutral": "#CFCECE",
    "highlight": "#FFD700",
}
```

## 10) 复现规则

为新图匹配仓库的视觉识别：

1. 使用极简 spine（关闭顶部/右侧）、无边框图例和显式的 y 轴范围。
2. 使用 Helvetica/Arial 类无衬线字体，柱状图用更大的字号。
3. 从上述蓝-绿-红-中性色家族中选色；避免无关配色。
4. 用 `tight_layout(pad=2)` 收尾，以 `dpi=300` 导出（密集柱状图 panel 用 `600`）。
5. 柱的色相重叠时，用 hatch/边框编码区分类别，保证印刷可辨。

## 相关文件

- [SKILL.md](../SKILL.md) — 何时加载本 skill
- [api.md](api.md) — 正式的 `PALETTE` 和函数契约
- [demos.md](demos.md) — 本理论所归纳的仓库脚本
- [common-patterns.md](common-patterns.md) — 由理论落地的操作模式
- [tutorials.md](tutorials.md) — 基于本理论的动手流程
