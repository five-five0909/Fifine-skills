# 教程：端到端制作发表级图表

在你自己的代码中实现 [api.md](api.md) 描述的 API（常量、样式、绘图辅助函数、定稿）。本仓库目前没有附带受版本跟踪的共享 Python 模块来直接定义 `apply_publication_style`、`make_grouped_bar` 或其他辅助函数；它们的签名和行为在 [api.md](api.md) 中规定，应按项目实现或改写。遵循这一风格的真实脚本见 [demos.md](demos.md)（链接到 [figures4papers](https://github.com/ChenLiu-1996/figures4papers) 的 `figure_*` 文件夹）。

如果缺少投稿期刊/会议、大致尺寸或导出格式，且这些信息会影响布局或 DPI，先询问再确定选择。对于无人值守脚本，在导入 `pyplot` 之前设置非交互式 matplotlib 后端（例如 `matplotlib.use("Agg")`）。最后按 [api.md](api.md) 调用 `finalize_figure`。

---

## 教程 1：分组柱状图

**目标**：一张分组柱状图：在同一分类 x 轴（指标、条件、任务等）上比较若干系列，可选数值标注，并通过 `finalize_figure` 导出。

**检查清单：**

- [ ] 加载或定义数据：x 轴共用的类别列表；每个系列一个数值数组（均与这些类别对齐）；每个系列一个图例标签。
- [ ] 用某个样式调用 `apply_publication_style`（例如大型 panel 用 `FigureStyle(font_size=24, axes_linewidth=3)`）。
- [ ] 创建图和一个坐标轴；类别较多时加宽 `figsize`，保证刻度和标签可读。
- [ ] 调用 `make_grouped_bar(ax, categories, series, labels, ylabel="...", annotate=True)`（或设 `annotate=False`，按 [api.md](api.md) 单独使用 `annotate_bars`）。
- [ ] 把 y 轴范围设为适合数据的区间（数值落在窄区间时收紧）。
- [ ] 调用 `finalize_figure(fig, "output/comparison", formats=["png", "pdf"], dpi=300)`。

**示例流程**（数量仅作示意；辅助函数按 [api.md](api.md) 实现）：

```python
import matplotlib.pyplot as plt

# 假设你已实现：apply_publication_style, FigureStyle, make_grouped_bar, finalize_figure, PALETTE（见 api.md）
apply_publication_style(FigureStyle(font_size=24, axes_linewidth=3))
fig, ax = plt.subplots(figsize=(16, 5))

categories = ["Metric A", "Metric B", "Metric C", "Metric D"]  # 长度 K
series = [  # 每个系列一个列表，长度均为 K
    [0.92, 0.88, 0.85, 0.90],
    [0.85, 0.82, 0.88, 0.84],
    [0.78, 0.80, 0.82, 0.79],
]
labels = ["Ours", "Baseline X", "Baseline Y"]  # 长度与 series 相同
make_grouped_bar(
    ax, categories, series, labels,
    ylabel="Score", colors=[PALETTE["blue_main"], PALETTE["green_3"], PALETTE["red_strong"]],
    annotate=True,
)
ax.set_ylim(0.7, 1.0)
finalize_figure(fig, "output/method_comparison", formats=["png", "pdf"], dpi=300)
```

---

## 教程 2：共用图例的多 panel 趋势图

**目标**：两个趋势 panel（例如训练和验证曲线），外加第三个仅用于图例的 panel。

**检查清单：**

- [ ] 应用样式；创建 1×3 子图（或 2×2，最后一个坐标轴放图例）。
- [ ] 在前几个坐标轴上绘制趋势；从其中一个收集图例 handles/labels。
- [ ] 在最后一个坐标轴上调用 `ax.set_axis_off()`，并用收集到的 handles/labels 添加图例。
- [ ] 设置数据 panel 的 y 轴范围和标题。
- [ ] 调用 `finalize_figure`。

**示例流程**（辅助函数按 [api.md](api.md) 实现）：

```python
import numpy as np
import matplotlib.pyplot as plt

apply_publication_style(FigureStyle(font_size=14, axes_linewidth=2))
fig, axes = create_subplots(1, 3, figsize=(14, 4))

x = np.linspace(0, 10, 50)
y1 = 0.5 + 0.4 * (1 - np.exp(-x / 3))
y2 = 0.45 + 0.35 * (1 - np.exp(-x / 4))
make_trend(axes[0], x, [y1, y2], ["Model A", "Model B"], ylabel="Loss", xlabel="Step")
axes[0].set_title("Training")
make_trend(axes[1], x, [y1 * 1.1, y2 * 1.05], ["Model A", "Model B"], ylabel="Loss", xlabel="Step")
axes[1].set_title("Validation")

# 仅图例的 panel
handles, labels = axes[0].get_legend_handles_labels()
axes[2].set_axis_off()
axes[2].legend(handles, labels, loc="center")

finalize_figure(fig, "output/trends", formats=["png", "pdf"], dpi=300)
```

---

## 教程 3：带标签和 colorbar 的热图

**目标**：带行/列标签和 colorbar 的相关性矩阵或得分矩阵。

**检查清单：**

- [ ] 应用样式；创建一个坐标轴。
- [ ] 准备 2D 矩阵和可选的 x_labels、y_labels。
- [ ] 调用 `make_heatmap(ax, matrix, x_labels=..., y_labels=..., cmap="magma", cbar_label="...")`。
- [ ] 调用 `finalize_figure`。

**示例流程**（辅助函数按 [api.md](api.md) 实现）：

```python
import numpy as np
import matplotlib.pyplot as plt

apply_publication_style(FigureStyle(font_size=12, axes_linewidth=2))
fig, ax = plt.subplots(figsize=(8, 6))
np.random.seed(42)
matrix = np.random.rand(5, 5)
matrix = (matrix + matrix.T) / 2  # 对称
labels = [f"F{i+1}" for i in range(5)]
make_heatmap(ax, matrix, x_labels=labels, y_labels=labels, cmap="magma", cbar_label="Correlation")
finalize_figure(fig, "output/heatmap", formats=["png", "pdf"], dpi=300)
```

---

## 这些演练之外的图表类型

这些教程涵盖分组柱状图、带图例列的多 panel 趋势图和热图。其他本风格图表，先打开 [demos.md](demos.md) 中最接近的示例，再让常量和 `finalize_figure` 与 [api.md](api.md) 对齐，让字体排印或导出规则与 [design-theory.md](design-theory.md) 对齐。

- **雷达图或极坐标比较**：`figure_VIGIL`（例如 `plot_comparison_radar.py`）。
- **对比或 post-training 折线 panel**：`figure_VIGIL`、`figure_ophthal_review` 或 `figure_Cflows`，视布局而定。
- **以散点为主或示意性 panel**：`figure_Dispersion` 和 `figure_VIGIL` 的概念图是不错的起点。
- **柱状图式定量比较**：`figure_CellSpliceNet`、`figure_ImmunoStruct` 和 `figure_Brainteaser`。
- **以热图为主的示例**：`figure_RNAGenScape`。

更多布局思路（超宽 panel、仅图例的坐标轴、印刷可辨的柱状图）见 [common-patterns.md](common-patterns.md)。

## 相关文件

- [SKILL.md](../SKILL.md) — 何时加载本 skill
- [api.md](api.md) — 本教程假定的 API
- [demos.md](demos.md) — figures4papers 中的生产脚本
- [common-patterns.md](common-patterns.md) — 布局与印刷可辨的细节
- [design-theory.md](design-theory.md) — 这些风格选择的理由
