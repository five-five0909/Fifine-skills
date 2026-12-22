# nature-figure skill

为 Nature 级期刊和高影响力学术期刊/会议制作投稿级科学图，提供 Python 和 R 两条绘图路线。

本 skill 从图契约开始：核心结论、证据层级、原型、后端选择、期刊/导出约束、统计和源数据可追溯性。只有在科学逻辑清楚之后，才使用绘图模板。

Python 通过 `matplotlib`、`seaborn`、`subplot_mosaic` 和 `statsmodels`，仍是支持最完善的底层布局路线。R 通过 `ggplot2`、`patchwork`、`ComplexHeatmap`、`ggrepel`、`svglite`、`cairo_pdf` 和 `ragg` 提供支持。如果使用了私有模板集，其路径、文件名和来源不得出现在面向用户的输出中。

源自 [figures4papers](https://github.com/ChenLiu-1996/figures4papers) 中的生产脚本（相关图已发表于 *Nature Machine Intelligence* 及顶级 ML/生物信息学期刊/会议）。

---

## 示例输出图库

下面的图片是按本 skill 的规则、用模拟数据生成的样图：以可编辑 SVG 为首要导出格式、克制的语义配色、小写 panel 标签，以及非对称的多 panel 信息架构。它们是供 README 展示的 PNG 预览；正式使用时仍应从绘图脚本导出 SVG/PDF。

| 图 | 预览 | 展示的 skill 能力 |
|--------|---------|-----------------------------|
| 材料设计与物理验证 | <a href="assets/gallery/fig1-material-mechanism-rich.png"><img src="assets/gallery/fig1-material-mechanism-rich.png" width="260" alt="Material design and physical validation"></a> | 示意图主导的组合图、类 SEM 图像 panel、流变学、释放动力学、滞留分布图、相关性和终点定量 |
| 空间滞留与摄取 | <a href="assets/gallery/fig2-spatial-imaging-rich.png"><img src="assets/gallery/fig2-spatial-imaging-rich.png" width="260" alt="Spatial retention and uptake"></a> | 暗色显微图像版、按通道分行、放大裁剪图、深度剖面、摄取直方图、3D 穿透热图和由图像得出的相关性 |
| 体内疗效与耐受性 | <a href="assets/gallery/fig3-in-vivo-efficacy-rich.png"><img src="assets/gallery/fig3-in-vivo-efficacy-rich.png" width="260" alt="In vivo efficacy and tolerability"></a> | 实验时间线、纵向肿瘤曲线、个体生长轨迹、瀑布图式响应、森林图、组织学、免疫组成和毒性 panel |
| 单细胞系统图 | <a href="assets/gallery/fig4-single-cell-systems-rich.png"><img src="assets/gallery/fig4-single-cell-systems-rich.png" width="260" alt="Single-cell systems figure"></a> | UMAP 式嵌入、组成、标志物热图、拟时序、火山图、富集分析、配体-受体气泡矩阵和空间生态位邻接 |
| 扰动验证 | <a href="assets/gallery/fig5-validation-perturbation-rich.png"><img src="assets/gallery/fig5-validation-perturbation-rich.png" width="260" alt="Perturbation validation"></a> | 机制扰动时间线、复发终点、极坐标汇总、剂量响应、协同矩阵、生物分布、细胞因子、类流式散点图和安全性评分 |

**图库文件策略**  
`assets/gallery/` 中只保留轻量 PNG 预览。除非教程需要，不要提交生成的大型 SVG/PDF 输出，因为实际用户应当从源数据和脚本重新生成可编辑的输出。

---

## 图表类型图谱

下面的图库按图表家族对本 skill 分类。每张预览都是由小 panel 组成的密集 4 x 4 图谱，用来展示可以在更大的 *Nature* 风格结果图中组合使用的各种视觉语法。

| 类型 | 预览 | 常见用途 |
|------|---------|------------|
| 柱状图 | <a href="assets/chart-atlas/atlas-01-bar-charts.png"><img src="assets/chart-atlas/atlas-01-bar-charts.png" width="240" alt="Bar chart atlas"></a> | 组间比较、带符号的差值、组内再分组设计、堆叠组成 |
| 折线与纵向趋势 | <a href="assets/chart-atlas/atlas-02-line-trends.png"><img src="assets/chart-atlas/atlas-02-line-trends.png" width="240" alt="Line chart atlas"></a> | 时间进程、不确定性条带、干预标记、个体轨迹 |
| 热图 | <a href="assets/chart-atlas/atlas-03-heatmaps.png"><img src="assets/chart-atlas/atlas-03-heatmaps.png" width="240" alt="Heatmap atlas"></a> | Z-score 矩阵、连续型丰度图、带注释的表格、聚类区块 |
| 散点图与气泡图 | <a href="assets/chart-atlas/atlas-04-scatter-bubble.png"><img src="assets/chart-atlas/atlas-04-scatter-bubble.png" width="240" alt="Scatter and bubble atlas"></a> | 相关性、聚类、火山图式检验、象限汇总、第三变量气泡 |
| 雷达图与极坐标图 | <a href="assets/chart-atlas/atlas-05-radar-polar.png"><img src="assets/chart-atlas/atlas-05-radar-polar.png" width="240" alt="Radar and polar atlas"></a> | 多轴基准比较、环形汇总、极坐标直方图、方向密度 |
| 分布图 | <a href="assets/chart-atlas/atlas-06-distributions.png"><img src="assets/chart-atlas/atlas-06-distributions.png" width="240" alt="Distribution plot atlas"></a> | 直方图、小提琴图、箱线图、山脊图和样本层面的离散程度 |
| 森林图与区间图 | <a href="assets/chart-atlas/atlas-07-forest-interval.png"><img src="assets/chart-atlas/atlas-07-forest-interval.png" width="240" alt="Forest and interval atlas"></a> | 效应量、置信区间、点区间、配对斜率比较 |
| 面积图与堆叠趋势 | <a href="assets/chart-atlas/atlas-08-area-stacked.png"><img src="assets/chart-atlas/atlas-08-area-stacked.png" width="240" alt="Area and stacked trend atlas"></a> | 填充轨迹、堆叠占比、累积曲线、河流图式组成 |
| 图像版 | <a href="assets/chart-atlas/atlas-09-image-plates.png"><img src="assets/chart-atlas/atlas-09-image-plates.png" width="240" alt="Image plate atlas"></a> | 显微通道、叠加图、裁剪图、比例尺和暗色 panel 布局 |
| 网络图与矩阵图 | <a href="assets/chart-atlas/atlas-10-network-matrix.png"><img src="assets/chart-atlas/atlas-10-network-matrix.png" width="240" alt="Network and matrix atlas"></a> | 气泡矩阵、邻接图、节点-连线图和二分交互 panel |

---

## 文件结构

```
nature-figure/
├── SKILL.md                     ← skill 触发条件与概览（由 Claude 自动加载）
├── README.md                    ← 本文件
├── assets/
│   ├── gallery/                 ← 结果图预览 PNG
│   └── chart-atlas/             ← 图表类型分类预览 PNG
└── references/
    ├── figure-contract.md       ← 核心结论、证据层级、panel 规划
    ├── backend-selection.md     ← Python 与 R 的选择规则
    ├── r-workflow.md            ← R 脚手架、patchwork、ComplexHeatmap、导出
    ├── r-template-index.md      ← 本地 R 模板图谱
    ├── qa-contract.md           ← 投稿/返修 QA 清单
    ├── api.md                   ← PALETTE 常量、辅助函数签名
    ├── design-theory.md         ← 字体排印、色彩理论、布局、导出策略
    ├── common-patterns.md       ← 可复用代码模式（柱状图、图例、热图）
    ├── tutorials.md             ← 端到端教程
    └── chart-types.md           ← 雷达图、3D 球体、散点图、fill_between、对数刻度
```

---

## 后端与契约规则

除非后端已经指定，否则请用户选择 **Python 或 R**。如果用户请求推荐，使用 `references/backend-selection.md`。

选定后端后，绘图、预览、导出和视觉 QA 都只用该后端。如果所选运行时或包缺失，停下并报告阻塞原因；不要用另一种语言渲染回退预览。这在两个方向上都适用：不用 Python 替代 R，也不用 R 替代 Python。

绘图之前，写出或推断核心结论、图的原型、panel 规划、证据层级、目标输出、统计/源数据需求和导出包。图必须首先服务于科学逻辑，美观润色和模板匹配是次要的。

面向用户的输出不得透露私有本地路径、私有文件名、内部参考文档、模板标识或私有材料的来源，除非用户明确要求提供这类审计线索。

---

## Python 强制规则

### 1. 三项必需的 rcParams：可编辑的 SVG 文本

```python
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans', 'Liberation Sans']
plt.rcParams['svg.fonttype'] = 'none'
```

**为什么用 `svg.fonttype = 'none'`**  
Matplotlib 的默认值（`'path'`）会把每个字形转换为贝塞尔曲线。结果看起来完全一样，但每个 `<text>` 元素都会变成 `<path d="M...">`：无法选中、无法搜索，也无法在 Illustrator 或 Inkscape 中重新对齐。  
使用 `'none'` 时，文本保留为 SVG `<text>` 节点，字体替换在渲染时进行。

**为什么字体栈里有三种字体**  
`Arial` 是 macOS/Windows 上的标准字体。`DejaVu Sans` 随 matplotlib 附带，是 Linux 上的回退字体。`Liberation Sans` 在 RHEL/Ubuntu 上与 Arial 度量兼容。这个级联顺序保证所有平台上的字间距一致。

### 2. 首要输出格式是 SVG

```python
fig.savefig('figure.svg', bbox_inches='tight')        # 首要格式 — 文本可编辑
fig.savefig('figure.png', dpi=300, bbox_inches='tight')  # 可选的栅格预览
```

当图要放入需要事后调整文本的论文或幻灯片时，绝不要只输出 PNG。

### 3. 始终关闭 figure

```python
plt.close(fig)
```

---

## 快速上手模板

```python
import matplotlib
matplotlib.use('Agg')                    # 无界面/服务器渲染
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np

# ── 强制 ─────────────────────────────────────────────────────────────────
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Arial', 'DejaVu Sans', 'Liberation Sans']
plt.rcParams['svg.fonttype'] = 'none'

# ── 样式 ──────────────────────────────────────────────────────────────────────
plt.rcParams.update({
    'font.size': 12,
    'axes.spines.right': False,
    'axes.spines.top': False,
    'axes.linewidth': 2.0,
    'legend.frameon': False,
    'xtick.major.width': 1.5,
    'ytick.major.width': 1.5,
})

# ── 图 ──────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(8, 5))
ax.spines['bottom'].set_linewidth(2)
ax.spines['left'].set_linewidth(2)

# ... 你的绘图代码 ...

fig.tight_layout(pad=2)
fig.savefig('output.svg', bbox_inches='tight')
fig.savefig('output.png', dpi=300, bbox_inches='tight')
plt.close(fig)
```

---

## 调色板

```python
PALETTE = {
    # 主要/主角方法
    'blue_main':      '#0F4D92',
    'blue_secondary': '#3775BA',

    # 正向/改进色阶
    'green_1': '#DDF3DE',
    'green_2': '#AADCA9',
    'green_3': '#8BCF8B',

    # 基线/对比
    'red_1':      '#F6CFCB',
    'red_2':      '#E9A6A1',
    'red_strong': '#B64342',

    # 中性辅助色
    'neutral_light': '#CFCECE',
    'neutral_mid':   '#767676',
    'neutral_dark':  '#4D4D4D',
    'neutral_black': '#272727',

    # 强调色（少量使用）
    'gold':    '#FFD700',
    'teal':    '#42949E',
    'violet':  '#9A4D8E',
    'magenta': '#EA84DD',
}
```

**语义映射约定**  
`blue_main` = 你的方法/主角系列。`green_3` = 正向变体。`red_strong` = 基线。`neutral_light` = 参考/背景。在图的每个 panel 中一致地应用这套映射。

**统一调色板策略（推荐用于近期 Nature Machine Intelligence 风格的布局）**  
默认不要追求最大的色相区分。在密集的多 panel 图中，优先使用**一个协调的基线色系**和**一个协调的主角色系**，绿色/红色则留给差值标记或确实带正负号的语义。

```python
PALETTE_NMI_PASTEL = {
    # 基线/对比色系（冷调蓝灰）
    'baseline_dark': '#484878',
    'baseline_mid':  '#7884B4',
    'baseline_soft': '#B4C0E4',

    # 主角/所提方法色系（淡紫 → 玫瑰）
    'ours_tiny':  '#E4E4F0',
    'ours_base':  '#E4CCD8',
    'ours_large': '#F0C0CC',

    # 概览/概念 panel 的背景块
    'bg_lilac': '#E0E0F0',
    'bg_aqua':  '#E0F0F0',
    'bg_peach': '#F0E0D0',

    # 中性辅助色
    'neutral_light': '#D8D8D8',
    'neutral_mid':   '#A8A8A8',
    'neutral_dark':  '#606060',

    # 仅用于方向性注释的强调色
    'delta_up':   '#2E9E44',
    'delta_down': '#E53935',
}

DEFAULT_COLORS_NMI_PASTEL = [
    PALETTE_NMI_PASTEL['baseline_dark'],
    PALETTE_NMI_PASTEL['baseline_mid'],
    PALETTE_NMI_PASTEL['baseline_soft'],
    PALETTE_NMI_PASTEL['ours_tiny'],
    PALETTE_NMI_PASTEL['ours_base'],
    PALETTE_NMI_PASTEL['ours_large'],
]
```

在以下情况使用 `DEFAULT_COLORS_NMI_PASTEL`：
- 比较相关的模型家族，例如 `Tiny / Base / Large`
- 制作单页结果图谱，且多个 panel 必须在视觉上统一
- 匹配低饱和度的期刊编辑风格，而不是追求最大的类别区分

**实用规则**  
同一方法家族在每个 panel 中保持相同的色系。某个模型在 panel `a` 中是蓝灰色，就不要仅仅因为 panel `d` 需要更强的对比而在那里把它改成绿色。

---

## 支持的图表类型

| 图表 | 文件 | 关键模式 |
|-------|------|-------------|
| 分组柱状图 | `tutorials.md` | 用 `x + offset` 调用 `ax.bar()`，最后一个 panel 仅放图例 |
| 堆叠柱状图 | `common-patterns.md` | 遍历 `col_order`，累加 `bottom` |
| 横向消融柱状图 | `tutorials.md` | `ax.barh()`，用 alpha 渐变编码完整程度 |
| 趋势图/折线图 | `tutorials.md` + `api.md` | `make_trend()`，用 `fill_between` 绘制不确定性阴影 |
| 热图（连续型） | `api.md` | `make_heatmap()`、`YlOrRd`，单元格注释带亮度检查 |
| 热图（发散型/z-score） | `design-theory.md §11` | `RdBu_r`、`vmin=-2.5, vmax=2.5` |
| 气泡散点图 | `design-theory.md §11` | x/y = 两个组分，`s=` = 第三变量 |
| 雷达图/极坐标图 | `chart-types.md` | `projection='polar'`、自定义辐条、逐辐条归一化 |
| 3D 球体/插图 | `chart-types.md` | 在 numpy 网格上通过光线投射实现 Lambertian 着色 |
| 区间填充（堆叠面积图） | `chart-types.md` | 用填充纹理（hatch）保证灰度打印可辨 |
| 对数刻度柱状图 | `chart-types.md` | `set_yscale('log')`，扩展顶部空间以放置注释 |
| 多 panel GridSpec | `chart-types.md` | `GridSpec(rows, cols)`，用 `gs[0, :]` 实现整行跨列 |

---

## 多 panel 信息架构

多 panel 图中的每个 panel 都必须回答一个**独立的**科学问题。遮住任何一个 panel，都应当留下无法从其他 panel 中补回的空缺。

### 三级递进复杂度（推荐）

| 层级 | 问题 | 编码 |
|-------|----------|----------|
| 概览 | “整体格局是什么？” | 堆叠柱状图、组成 |
| 偏差 | “每组有什么独特之处？” | Z-score 热图、发散色图 |
| 关系 | “变量如何共同变化？” | 气泡散点图、相关性 |

### 常见冗余陷阱

| 陷阱 | 示例 | 修正 |
|------|---------|-----|
| 绝对值 + 绝对值 | 堆叠柱状图 (%) + 相同 % 的热图 | 把热图换成 z-score 偏差 |
| 父集的子集 | 仅肿瘤的排序柱状图只是堆叠柱状图中的一列 | 换成散点图：肿瘤 % 对免疫 % |
| 两个排名 | 两张针对相关指标的排序柱状图 | 把其中一张换成气泡散点图 |
| 图表不同、数据相同 | 饼图 + 堆叠柱状图 | 合并，或换成关系图 |

### Z-score 偏差热图

```python
z = (heat - heat.mean(axis=0)) / heat.std(axis=0)
im = ax.imshow(z.values, cmap='RdBu_r', aspect='auto', vmin=-2.5, vmax=2.5)
cbar.set_label('Z-score vs pan-cohort mean')
```

`RdBu_r`：红色 = 高于平均的富集，蓝色 = 低于平均的减少。与 panel a 展示的绝对 % 相互正交。

### 带象限标签的气泡散点图

```python
ax.scatter(x, y, s=size_var * scale, c=colors, edgecolors='white', linewidth=0.8, alpha=0.9)
ax.axvline(np.median(x), lw=1.2, ls='--', color='#767676', alpha=0.6)
ax.axhline(np.median(y), lw=1.2, ls='--', color='#767676', alpha=0.6)
```

在四角用小号灰色斜体文本标注象限（`fontsize=7.5, color='#888888', style='italic'`）。

---

## 布局规则

### 图尺寸

| 类型 | `figsize` |
|------|-----------|
| 多指标柱状图（3–4 个指标 + 图例 panel） | `(28–45, 6–12)` |
| 大型多 panel 图（3 个 panel，2 行 GridSpec） | `(22, 17)` |
| 紧凑的单张柱状图 | `(9–16, 5–8)` |
| 多 panel 趋势图/折线图 | `(14, 4)` 或 `(9, 8)` |
| 单张热图 | `(8–20, 5–9)` |
| 极坐标雷达图 | `(12, 10)` |

**规则**：对比柱状图 panel 的宽度约为高度的 3–4 倍。

### Panel 标签

```python
ax.text(-0.05, 1.06, 'a', transform=ax.transAxes,
        fontsize=22, fontweight='bold', va='top', ha='right')
```

使用小写粗体（`a`、`b`、`c`），通过 `transAxes` 放在每个子图坐标轴的左上角。

### 图例

- 对于多坐标轴图：给图例单独一个坐标轴（`ax.set_axis_off()`）。
- 始终使用 `frameon=False`。
- 图例较大时，用 `bbox_to_anchor=(0.5, -0.24), loc='upper center'` 放在 panel 下方。

---

## 字号层级

| 场景 | `font.size` |
|---------|-------------|
| 基础（紧凑子图） | 12–16 |
| 大型柱状图 panel（figsize > 28 in） | 24 |
| 坐标轴标签（大型 panel） | 32–54，逐个标签覆盖设置 |
| 柱内/单元格内注释 | 6.5–12 |
| Panel 字母标签 | 20–22 |
| 图例 | 8–14 |

---

## 坐标轴与边框线规则

```python
plt.rcParams['axes.spines.right'] = False   # 始终关闭
plt.rcParams['axes.spines.top'] = False     # 始终关闭
plt.rcParams['legend.frameon'] = False

ax.spines['bottom'].set_linewidth(2)        # 加粗以突出
ax.spines['left'].set_linewidth(2)
```

默认不加网格线。用稀疏的 `set_yticks` 引导视线。  
Y 轴范围收紧到数据范围：当所有值都在 `80–95` 时，绝不要使用 `0–100`。

---

## 单元格内/柱内文本对比度

```python
def luminance_text_color(hex_color):
    c = hex_color.lstrip('#')
    r, g, b = int(c[0:2],16)/255, int(c[2:4],16)/255, int(c[4:6],16)/255
    return 'white' if 0.299*r + 0.587*g + 0.114*b < 0.5 else '#333333'
```

---

## 复现清单

- [ ] 在调整样式之前，核心结论和 panel 规划已经清楚
- [ ] 后端已明确为 Python 或 R
- [ ] **第 1–3 行**：`font.family`、`font.sans-serif`（三种字体）、`svg.fonttype = 'none'`
- [ ] 首要输出为 **SVG**（`bbox_inches='tight'`）
- [ ] 关闭右侧和顶部边框线；`legend.frameon = False`
- [ ] 字号与最终用途匹配：密集的期刊输出用 5–7 pt，只有幻灯片尺寸的 panel 才用更大字号
- [ ] 颜色来自一套协调的调色板体系：语义化的 `PALETTE` 或统一的 `PALETTE_NMI_PASTEL`
- [ ] 相关的模型规模/变体共用一个色系；不要给同族成员分配互不相关的高饱和颜色
- [ ] 绿色/红色只用于增益、下降、阈值或确实带正负号的语义
- [ ] Y 轴范围收紧到数据范围
- [ ] 多 panel 图：每个 panel 回答一个**不同的**问题（已通过防冗余清单）
- [ ] Panel 标签（`a`、`b`、`c`）为粗体小写，字号适合最终输出
- [ ] 用于论文时，已记录统计、`n`、源数据和图像完整性说明
- [ ] 保存前执行 `tight_layout(pad=2)`
- [ ] 保存后执行 `plt.close(fig)`
