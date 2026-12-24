# API 参考 — Nature 图表制作

matplotlib 辅助函数。先复制[图的唯一标准](../../../references/figure-standard.md)第 6 节的代码基线（字体、字号、`CAT` 配色、`save_figure`），再按需取用下面的函数。

---

## 常量

### 可选配色

默认用基线里的 `CAT`。下面的配色只在用户点名要求时使用，并加直接标签。

```python
PALETTE = {
    "blue_main":      "#0F4D92",
    "blue_secondary": "#3775BA",
    "green_1": "#DDF3DE",
    "green_2": "#AADCA9",
    "green_3": "#8BCF8B",
    "red_1":   "#F6CFCB",
    "red_2":   "#E9A6A1",
    "red_strong": "#B64342",
    "neutral_light": "#CFCECE",
    "neutral_mid":   "#767676",
    "neutral_dark":  "#4D4D4D",
    "neutral_black": "#272727",
    "gold":   "#FFD700",
    "teal":   "#42949E",
    "violet": "#9A4D8E",
    "magenta":"#EA84DD",
}

PALETTE_NMI_PASTEL = {
    "baseline_dark": "#484878",
    "baseline_mid":  "#7884B4",
    "baseline_soft": "#B4C0E4",
    "ours_tiny":  "#E4E4F0",
    "ours_base":  "#E4CCD8",
    "ours_large": "#F0C0CC",
    "bg_lilac": "#E0E0F0",
    "bg_aqua":  "#E0F0F0",
    "bg_peach": "#F0E0D0",
    "neutral_light": "#D8D8D8",
    "neutral_mid":   "#A8A8A8",
    "neutral_dark":  "#606060",
    "delta_up":   "#2E9E44",
    "delta_down": "#E53935",
}

PALETTE_NATURE_IMAGING = {
    "bg": "#000000",
    "context": "#B8B8B8",
    "cyan": "#22D7E6",
    "magenta": "#FF2AD4",
    "white": "#FFFFFF",
}

PALETTE_NATURE_MATERIAL = {
    "aqua": "#77D7D1",
    "teal": "#33B5A5",
    "lilac": "#B9A7E8",
    "violet": "#7C6CCF",
    "callout_red": "#E53935",
    "neutral": "#D9D9D9",
}

PALETTE_NATURE_CLINICAL = {
    "baseline": "#272727",
    "week6": "#E28E2C",
    "week13": "#D24B40",
    "week26": "#5B8FD6",
    "year1": "#7BAA5B",
    "year2": "#C45AD6",
    "group_band": "#F2E6D9",
}

PALETTE_NATURE_GENOMICS = {
    "neutral_light": "#D8D8D8",
    "neutral_mid": "#8F8F8F",
    "wave1": "#D9544D",
    "wave2": "#5B7FCA",
    "wave3": "#B89BD9",
    "outline": "#4D4D4D",
}
```

---

## is_dark(hex_color, threshold=128)

```python
def is_dark(hex_color, threshold=128):
    """十六进制颜色较深时返回 True（其上使用白色文字）。"""
    c = hex_color.lstrip('#')
    r, g, b = int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)
    return (0.299*r + 0.587*g + 0.114*b) < threshold
```

---

## add_panel_label(ax, label, ...)

```python
def add_panel_label(ax, label, x=-0.06, y=1.02, fontsize=8,
                    color='black', fontweight='bold'):
    """在左上边缘附近放置 Nature 风格的 panel 标签。"""
    ax.text(
        x, y, label,
        transform=ax.transAxes,
        fontsize=fontsize,
        fontweight=fontweight,
        color=color,
        ha='left',
        va='bottom',
    )
```

对于深色图像板，把标签移到 panel 内部并改为白色：
`add_panel_label(ax, 'a', x=0.01, y=0.98, color='white')`

---

## style_dark_image_ax(ax, ...)

```python
def style_dark_image_ax(ax, facecolor='black'):
    """为显微图像 / 渲染图像板准备坐标轴。"""
    ax.set_facecolor(facecolor)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    return ax
```

---

## make_grouped_bar(ax, categories, series, labels, ...)

```python
def make_grouped_bar(ax, categories, series, labels,
                     ylabel='Value', colors=None,
                     annotate=False, bar_width=0.8,
                     error_kw=None):
    """
    分组柱状图。

    参数
    ----------
    ax         : matplotlib Axes
    categories : list[str]  — x 轴类别名（长度 K）
    series     : list[array] — 每组一个数组（长度均为 K）
    labels     : list[str]  — 每组的图例标签
    ylabel     : str
    colors     : list[str] | None  — 默认为代码基线中的 CAT
    annotate   : bool  — 在每根柱上方标出数值
    bar_width  : float — 同一类别内所有柱的总宽度
    error_kw   : dict  — 作为 error_kw 传给 ax.bar

    返回
    -------
    list[BarContainer]
    """
    import numpy as np
    if colors is None:
        colors = CAT
    if error_kw is None:
        error_kw = {'elinewidth': 0.6, 'capthick': 0.6, 'capsize': 2}
    n_groups = len(series)
    n_cats = len(categories)
    w = bar_width / n_groups
    x = np.arange(n_cats)
    containers = []
    for i, (vals, label, color) in enumerate(zip(series, labels, colors)):
        offset = (i - (n_groups - 1) / 2) * w
        bars = ax.bar(x + offset, vals, width=w, label=label,
                      color=color,
                      error_kw=error_kw)
        containers.append(bars)
        if annotate:
            for bar, val in zip(bars, vals):
                ax.text(bar.get_x() + bar.get_width() / 2,
                        bar.get_height(),
                        f'{val:.2f}', ha='center', va='bottom', fontsize=5)
    ax.set_xticks(x)
    ax.set_xticklabels(categories)
    ax.set_ylabel(ylabel)
    ax.set_ylim(bottom=0)   # 柱状图从 0 开始；含负值时改为以 0 为基线
    ax.legend(loc='lower right', bbox_to_anchor=(1, 1), ncols=n_groups)   # 放在图上方，不压数据
    return containers
```

---

## make_trend(ax, x, y_series, labels, ...)

```python
def make_trend(ax, x, y_series, labels,
               colors=None, ylabel=None, xlabel=None,
               show_shadow=False, shadow_alpha=0.15,
               lw=1, marker='o', markersize=3):
    """
    多线趋势图。

    参数
    ----------
    x        : array-like   — 共用的 x 值
    y_series : list[array]  — 每条线一个 1D 数组
    labels   : list[str]
    show_shadow : bool  — y_series 含 2D 数组（行=各次运行）时，用 fill_between 画 ± std
    """
    import numpy as np
    if colors is None:
        colors = CAT
    for y, label, color in zip(y_series, labels, colors):
        y = np.asarray(y)
        if y.ndim == 2:
            mean, std = y.mean(0), y.std(0, ddof=1)
        else:
            mean, std = y, None
        ax.plot(x, mean, color=color, lw=lw, marker=marker,
                markersize=markersize, label=label)
        if show_shadow and std is not None:
            ax.fill_between(x, mean - std, mean + std,
                            color=color, alpha=shadow_alpha)
    if ylabel:
        ax.set_ylabel(ylabel)
    if xlabel:
        ax.set_xlabel(xlabel)
    ax.legend()
```

---

## make_forest_plot(ax, labels, estimates, ci_low, ci_high, ...)

```python
def make_forest_plot(ax, labels, estimates, ci_low, ci_high,
                     colors=None, ref=0.0, xlabel=None, xlim=None,
                     marker='o', markersize=3, lw=0.8):
    """
    用于 Nature 风格临床/统计 panel 的极简森林图辅助函数。
    """
    import numpy as np
    y = np.arange(len(labels))[::-1]
    if colors is None:
        colors = [CAT[0]] * len(labels)
    for yi, est, lo, hi, color in zip(y, estimates, ci_low, ci_high, colors):
        ax.plot([lo, hi], [yi, yi], color=color, lw=lw)
        ax.plot(est, yi, marker=marker, ms=markersize, color=color)
    ax.axvline(ref, color='#767676', linestyle='--', linewidth=0.6)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    if xlabel:
        ax.set_xlabel(xlabel)
    if xlim is not None:
        ax.set_xlim(xlim)
    ax.spines['right'].set_visible(False)
    ax.spines['top'].set_visible(False)
```

需要 `Nature` 那种临床三联图外观时，在连续的标签组后面加浅色的 `ax.axhspan(...)` 色带。

---

## make_heatmap(ax, matrix, ...)

```python
def make_heatmap(ax, matrix, x_labels=None, y_labels=None,
                 cmap='viridis', cbar_label=None, annotate=False,
                 fmt='{:.2f}', fontsize=5):
    """
    2D 热图，可选 colorbar 和单元格标注。
    """
    import numpy as np
    import matplotlib as mpl
    im = ax.imshow(matrix, cmap=cmap, aspect='auto')
    if cbar_label:
        cbar = ax.figure.colorbar(im, ax=ax)
        cbar.set_label(cbar_label)
    if x_labels:
        ax.set_xticks(range(len(x_labels)))
        ax.set_xticklabels(x_labels, rotation=30, ha='right')
    if y_labels:
        ax.set_yticks(range(len(y_labels)))
        ax.set_yticklabels(y_labels)
    if annotate:
        norm = mpl.colors.Normalize(vmin=matrix.min(), vmax=matrix.max())
        cm_obj = plt.get_cmap(cmap)
        for (i, j), val in np.ndenumerate(matrix):
            r, g, b, _ = cm_obj(norm(val))
            lum = 0.299*r + 0.587*g + 0.114*b
            color = 'white' if lum < 0.5 else 'black'
            ax.text(j, i, fmt.format(val), ha='center', va='center',
                    fontsize=fontsize, color=color)
    ax.set_frame_on(False)
```

---

## 校验规则

- `make_grouped_bar`：`len(categories)` 必须等于 `series` 中每个数组的长度。
- `make_trend`：`y_series` 中每个数组的长度必须与 `x` 相同。
- `make_heatmap`：`matrix` 必须是 2D；`x_labels` 长度 = `matrix.shape[1]`；`y_labels` 长度 = `matrix.shape[0]`。

---

## 约定

- 用代码基线里的 `save_figure` 保存。
- 在 headless / 批处理运行中，导入 pyplot 之前先设置非交互式后端：
  ```python
  import matplotlib
  matplotlib.use('Agg')
  import matplotlib.pyplot as plt
  ```
- 保存后始终调用 `plt.close(fig)` 以释放内存。
- 多 panel 图优先采用一个 baseline 色系加一个 hero 色系；绿/红保留给增减变化提示。
- 颜色角色、分辨率或布局说明不足且会影响图的结果时，先与用户确认再定稿。
