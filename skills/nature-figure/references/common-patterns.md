# 常用模式 — Nature 图表制作

各发表级脚本中通用的可复用布局与编码模式。

---

## 模式 1：超宽多指标柱状图 panel

在许多方法之间比较 3–4 个指标时，使用宽画布，避免柱和标签拥挤。

```python
fig = plt.figure(figsize=(45, 12))   # 指标较少时用 (28, 6)
gs = gridspec.GridSpec(1, n_metrics)

for i, metric in enumerate(metrics):
    ax = fig.add_subplot(gs[i])
    ax.bar(x, values[metric], color=colors, ...)
    ax.set_ylabel(metric, fontsize=54, labelpad=12)
    ax.set_xticks([])

# 最后一个 panel：仅放图例
ax_leg = fig.add_subplot(gs[-1])
ax_leg.legend(handles, labels, fontsize=38, loc='center', frameon=False)
ax_leg.set_axis_off()

fig.tight_layout(pad=2)
```

**规则**：宽度通常为高度的 3–4 倍，便于从左到右按叙事顺序浏览。

---

## 模式 2：专用图例 panel

图例较大时，给它单独的坐标轴，让数据 panel 保持干净。

```python
fig, axes = plt.subplots(1, n_data + 1, figsize=(...))

for i, ax in enumerate(axes[:-1]):
    bars = ax.bar(...)
    if i == 0:
        handles, labels = ax.get_legend_handles_labels()

# 仅图例的 panel
axes[-1].legend(handles, labels, fontsize=28, loc='center', frameon=False)
axes[-1].set_axis_off()
```

---

## 模式 3：不带 x 刻度标签的分类柱状图

图例中已列出方法名时，完全隐藏 x 刻度。

```python
ax.set_xticks([])        # 移除刻度和标签
# 或者：
ax.set_xticklabels([])   # 保留刻度线，移除标签
```

---

## 模式 4：动态收紧 y 轴

所有数值都在 80–95 时，绝不使用 0–100。

```python
margin = (values.max() - values.min()) * 0.1   # 10% 留白
ax.set_ylim([values.min() - margin, values.max() + margin])

# 手动设置整齐的整数刻度
ax.set_yticks([0.75, 0.80, 0.85, 0.90])
ax.tick_params(axis='y', labelsize=36, length=10, width=2)
```

---

## 模式 5：alpha 渐变的消融柱状图（同色、不同不透明度）

```python
import numpy as np

blue_rgb = (0.215686, 0.458824, 0.729412)   # #3775BA 的浮点元组形式
n_ablations = len(ablation_configs)
alphas = np.linspace(0.2, 1.0, n_ablations)
colors = [(blue_rgb[0], blue_rgb[1], blue_rgb[2], a) for a in alphas]
# 完整方法 → alpha=1.0，消融最多 → alpha=0.2
```

---

## 模式 6：保证灰度印刷可辨的 hatch 编码

添加 hatch 填充纹理，让各柱在黑白印刷时仍可区分。

```python
hatches = ['/', '\\\\', '.', 'x', 'o', '+']
for bar_container, hatch in zip(grouped_bars, hatches):
    for patch in bar_container:
        patch.set_hatch(hatch)
        patch.set_edgecolor('black')
        patch.set_linewidth(1.5)
```

---

## 模式 7：按语义或家族映射颜色

始终在同一张图的所有 panel 中保持一致的颜色映射：

```python
method_colors = {
    'ResNet1d18': '#484878',   # baseline_dark
    'ResNet1d34': '#7884B4',   # baseline_mid
    'ECGFounder': '#B4C0E4',   # baseline_soft
    'CSFM-Tiny':  '#E4E4F0',   # ours_tiny
    'CSFM-Base':  '#E4CCD8',   # ours_base
    'CSFM-Large': '#F0C0CC',   # ours_large
}
colors = [method_colors[m] for m in methods]
```

优先使用协调的色相家族，不要仅因类别不同就交替使用饱和的蓝/绿/红。绿色和红色通常应保留给**方向性标注**，而不是用作主要的系列标识：

```python
ax.scatter(x_gain, y_gain, marker='^', color='#2E9E44', s=90, zorder=6)  # 提升
ax.scatter(x_drop, y_drop, marker='v', color='#E53935', s=90, zorder=6)  # 下降
```

---

## 模式 8：根据亮度选择颜色的柱内文字

```python
def annotate_bars(ax, bars, colors, fmt='{:.2f}', fontsize=32, offset=-0.10):
    for bar, color in zip(bars, colors):
        c = color.lstrip('#')
        r, g, b = int(c[0:2],16)/255, int(c[2:4],16)/255, int(c[4:6],16)/255
        lum = 0.299*r + 0.587*g + 0.114*b
        textcolor = 'white' if lum < 0.5 else 'black'
        value = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2,
                value + offset,
                fmt.format(value),
                ha='center', va='bottom',
                fontsize=fontsize, color=textcolor)
```

---

## 模式 9：带 hatch 的 fill-between 趋势图（印刷可辨）

```python
ax.fill_between(x, 0, cumsum_series,
                color=fill_color,
                hatch='\\\\\\',   # 三个反斜杠，得到密集 hatch
                edgecolor='black',
                label=label_name)
# 在视觉上消除边框伪影：
ax.fill_between(x, 0, cumsum_series,
                facecolor='none',
                edgecolor='white',
                linewidth=2)
```

---

## 模式 10：在趋势线上标注事件

```python
def mark_events(ax, x_labels, y_cumsum, events_dict, dy_fraction=0.1):
    """在趋势线的事件日期处添加带标签的箭头。"""
    x_index = {label: i for i, label in enumerate(x_labels)}
    y_lo, y_hi = ax.get_ylim()
    dy = dy_fraction * (y_hi - y_lo)
    for date, label in events_dict.items():
        if date not in x_index:
            continue
        i = x_index[date]
        stars = label.count('*')
        clean_label = label.replace('*', '')
        y_data = y_cumsum[i]
        ax.annotate(
            clean_label,
            xy=(i, y_data),
            xytext=(i, y_data + (1 + 0.8 * stars) * dy),
            ha='center', va='bottom', fontsize=11,
            arrowprops=dict(arrowstyle='-|>', lw=1.3, color='black',
                            shrinkA=0, shrinkB=0, mutation_scale=15)
        )
```

---

## 模式 11：跨多个数据集的分组柱状图（组中有组）

```python
num_methods = len(methods)
xtick_positions = []

for dataset_idx, dataset_name in enumerate(datasets):
    x_start = dataset_idx * (num_methods + 1)   # 组间间隔为 1
    ax.bar(
        np.arange(num_methods) + x_start,
        values[dataset_name],
        color=method_colors,
        label=methods if dataset_idx == 0 else ['_nolegend_'] * num_methods,
    )
    xtick_positions.append(np.mean(np.arange(num_methods)) + x_start)

ax.set_xticks(xtick_positions)
ax.set_xticklabels(datasets)
```

---

## 模式 12：示意图主 panel（hero panel）+ 支撑性定量行

用于由一个机制或制备过程的故事主导、下方配 2–4 个较小证据图的情况。

```python
fig = plt.figure(figsize=(7.2, 6.2))
gs = fig.add_gridspec(
    2, 4,
    height_ratios=[2.2, 1.0],
    hspace=0.18, wspace=0.28,
)

ax_top = fig.add_subplot(gs[0, :])    # 主视觉示意图
ax_b = fig.add_subplot(gs[1, 0])
ax_c = fig.add_subplot(gs[1, 1:3])
ax_d = fig.add_subplot(gs[1, 3])

# 顶部 panel 应承载主配色和主要视觉叙事
```

规则：

- 把总高度的 `45–60%` 分配给主视觉示意图。
- 在下方的图中复用同一组颜色的柔化版本。
- 支撑图的视觉强度要低于主 panel。

---

## 模式 13：重复视图的深色图像板

用于显微图像、体渲染或以荧光为主的 panel。

```python
fig = plt.figure(figsize=(7.2, 6.5))
gs = fig.add_gridspec(3, 5, hspace=0.08, wspace=0.04)

for r in range(3):
    for c in range(5):
        ax = fig.add_subplot(gs[r, c])
        ax.set_facecolor('black')
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)
```

规则：

- 只在图像板的单元格内使用黑色。
- 通道标签、比例尺和小的裁剪引导标记直接放在图像板上。
- 整个网格中保持裁剪几何和比例尺位置一致。

---

## 模式 14：临床三联图

用于结局随时间变化的图，把轨迹、效应量和汇总比例组合在一起。

```python
fig = plt.figure(figsize=(7.2, 6.8))
gs = fig.add_gridspec(
    3, 3,
    height_ratios=[1.0, 1.35, 0.8],
    hspace=0.28, wspace=0.32,
)

axes_top = [fig.add_subplot(gs[0, i]) for i in range(3)]
axes_mid = [fig.add_subplot(gs[1, i]) for i in range(3)]
axes_bot = [fig.add_subplot(gs[2, i]) for i in range(3)]

# 在 axes_top 上方放一条共用图例条，而不是重复图例。
```

规则：

- 三列在语义上保持平行。
- 在森林图行中使用垂直虚线参考线。
- 森林图行中的分组底纹应浅淡，处于从属地位。

---

## 模式 15：非对称主 panel（hero panel）

用于某个 panel 在概念上处于核心、应占主导的情况。

```python
fig = plt.figure(figsize=(7.2, 5.8))
gs = fig.add_gridspec(3, 4, hspace=0.25, wspace=0.28)

ax_a = fig.add_subplot(gs[0, :2])
ax_b = fig.add_subplot(gs[0, 2])
ax_c = fig.add_subplot(gs[1, :2])
ax_d = fig.add_subplot(gs[1, 2])
ax_e = fig.add_subplot(gs[:, 3])      # 主 panel 跨越所有行
ax_f = fig.add_subplot(gs[2, :2])
```

规则：如果各部分的科学重要性并不相同，不要把所有子图统一成同样大小。

---

## 模式 16：填充区域内的直接标签

用于同一分类结构反复出现、图例会变得过大的情况。

```python
for x_text, y_text, text, color in label_specs:
    ax.text(
        x_text, y_text, text,
        color=color,
        ha='center', va='center',
        fontsize=9, fontweight='bold',
    )
```

规则：

- 标签放在稳定且视觉上较大的区域内。
- 如果下方填充色变化剧烈，加细的白色或黑色描边。
- 对于重复的堆叠面积图或相图，优先使用直接标签，而不是巨型图例。

---

## 相关文件

- [SKILL.md](../SKILL.md) — 何时使用本 skill
- [api.md](api.md) — 辅助函数签名和 PALETTE
- [design-theory.md](design-theory.md) — 上述每个模式的设计理由
- [nature-2026-observations.md](nature-2026-observations.md) — 这些模式背后的真实 Nature 页面原型
- [tutorials.md](tutorials.md) — 端到端演练
- [chart-types.md](chart-types.md) — 雷达图、3D、散点图模式
