# Nature 图表设计理论

提炼自 [figures4papers](https://github.com/ChenLiu-1996/figures4papers) 仓库中的脚本（发表于 *Nature Machine Intelligence* 及顶级 ML/生物信息学会议与期刊）。

---

## 1) 字体排印

### 字体栈（按优先级）
- **Nature 标准**：`font.family = 'sans-serif'`，`font.sans-serif = ['Arial']`
- **回退字体栈**：`['Arial', 'Helvetica', 'DejaVu Sans', 'sans-serif']`
- **Helvetica**（等效）也以 `font.family = 'helvetica'` 的形式出现在许多脚本中
- SVG/PDF 可编辑文字：始终设置 `svg.fonttype = 'none'`
- LaTeX 数学标签：仅在已安装 LaTeX 时使用 `text.usetex = True`

### 字号层级
| 场景 | font.size | axes.linewidth |
|---------|-----------|---------------|
| 按发表版宽排版的期刊终稿密集多 panel 图 | 7–9 | 0.8–1.2 |
| 大型对比柱状图 panel（figsize 宽度 > 28in） | 24 | 3 |
| 紧凑子图 / 分析图 | 15–16 | 2 |
| 大型 panel 的轴标签 | 32–54 （逐个标签覆盖） | — |
| 柱内标注 | 32–36 | — |
| 大型 panel 的图例文字 | 28–38 | — |
| 刻度标签 | 20–36 | — |

以 `Nature` 双栏图页的最终尺寸为目标时，起始字号要小于幻灯片尺寸的预览图。抽样的 2026 年论文中，密集复合图的最终文字通常落在 `7–9 pt` 区间。

---

## 2) 坐标轴与 spine

```python
plt.rcParams['axes.spines.right'] = False   # 始终关闭
plt.rcParams['axes.spines.top'] = False     # 始终关闭
plt.rcParams['legend.frameon'] = False      # 所有图例均无边框
```

- 只保留左侧 + 底部 spine — 极简，符合 Nature 要求。
- 默认不画网格线；用稀疏的 y 刻度引导视线。

---

## 3) 配色

语义：蓝色 = 所提方法，绿色 = 正向变体，红/粉色 = baseline，中性色 = 参考/背景。但在密集多 panel 图中，**家族一致性优先于最大化色相区分**。

```python
PALETTE = {
    # 所提 / 关键方法
    "blue_main":      "#0F4D92",   # 深蓝 — 主角方法
    "blue_secondary": "#3775BA",   # 中蓝 — 作者的第二个方法

    # 正向 / 提升色阶（浅 → 深）
    "green_1": "#DDF3DE",
    "green_2": "#AADCA9",
    "green_3": "#8BCF8B",

    # Baseline / 对比色阶（浅 → 深）
    "red_1":      "#F6CFCB",
    "red_2":      "#E9A6A1",
    "red_strong": "#B64342",

    # 中性辅助色
    "neutral_light": "#CFCECE",
    "neutral_mid":   "#767676",
    "neutral_dark":  "#4D4D4D",
    "neutral_black": "#272727",

    # 强调 / 标注（谨慎使用）
    "gold":   "#FFD700",
    "teal":   "#42949E",
    "violet": "#9A4D8E",
    "magenta":"#EA84DD",
}

DEFAULT_COLOR_ORDER = [
    "#0F4D92",   # blue_main
    "#8BCF8B",   # green_3
    "#B64342",   # red_strong
    "#42949E",   # teal
    "#9A4D8E",   # violet
    "#CFCECE",   # neutral_light
]
```

### 统一家族规则（推荐用于 NMI 风格页面）

发表级图读起来应该像**一张图**，而不是六张互不相关的图。优先用一个冷色系表示各 baseline，用一个淡紫/玫瑰色系表示所提方法系列。

```python
PALETTE_NMI_PASTEL = {
    "baseline_dark": "#484878",
    "baseline_mid":  "#7884B4",
    "baseline_soft": "#B4C0E4",
    "ours_tiny":  "#E4E4F0",
    "ours_base":  "#E4CCD8",
    "ours_large": "#F0C0CC",
    "delta_up":   "#2E9E44",
    "delta_down": "#E53935",
}

DEFAULT_COLOR_ORDER_NMI_PASTEL = [
    "#484878",   # baseline_dark
    "#7884B4",   # baseline_mid
    "#B4C0E4",   # baseline_soft
    "#E4E4F0",   # ours_tiny
    "#E4CCD8",   # ours_base
    "#F0C0CC",   # ours_large
]
```

规则：
1. 相关的 baseline 归入同一个冷色系。
2. `Tiny / Base / Large` 或同系列变体归入同一个 hero 色系。
3. 绿/红保留给箭头、增益、下降、阈值或带正负号的生物学方向。
4. 绝不在另一个 panel 中把同一方法改映射到不同色系。
5. 拿不准时，先降低饱和度，再考虑增加类别。

### 从抽样的 2026 年 Nature 图中总结的分模态配色纪律

- **成像图像板**：黑底上使用灰度背景信息 + 1–2 个荧光强调通道。
- **示意图/材料类页面**：从示意图中的实体物件提取配色，再在支撑图中复用这些颜色的柔化版本。
- **临床复合图**：深色的基线/参考系列，克制的暖/冷色随访色相，森林图中使用浅色背景带。
- **基因组学 / 系统类页面**：中性灰骨架加少量有生物学意义的高亮色系，通常是一红一蓝。

### 消融的 alpha 编码
对同一方法的组件做消融时，使用**单一颜色、不同 alpha**：
```python
color = (0.215686, 0.458824, 0.729412)   # blue_secondary 的 RGB 元组
alphas = np.linspace(0.2, 1.0, n_variants)
colors = [(color[0], color[1], color[2], a) for a in alphas]
# alpha=1.0 → 完整方法，alpha=0.2 → 最简/消融后的变体
```

---

## 4) 布局与构图

### 图尺寸
| 图类型 | 常用 figsize |
|-------------|----------------|
| 期刊版宽复合页 / 非对称多 panel | (7.0–7.4, 5.5–7.8) |
| 多指标柱状图（3–4 个指标 + 图例） | (28–45, 6–12) |
| 紧凑单幅柱状图 | (9–16, 5–8) |
| 趋势 / 折线多 panel | (14, 4) 或 (9, 8) |
| 单幅热图 | (8–20, 5–9) |
| 雷达极坐标图 | (12, 10) |
| 3D / 示意图多 panel | (24, 8) |

**规则**：对比柱状图的宽度 ≈ 高度的 3–4 倍；这样可避免纵向拥挤，并支持从左到右的叙事阅读。

### 专用图例 panel
对于多坐标轴图，**最后一个子图仅放图例**：
```python
ax_legend = fig.add_subplot(1, n+1, n+1)
ax_legend.legend(handles, labels, fontsize=..., loc='center', frameon=False)
ax_legend.set_axis_off()
```

### 动态 y 轴缩放
数值落在窄区间时，绝不使用固定的 0–100。把范围收紧到数据区间，例如 `ax.set_ylim([data.min() - margin, data.max() + margin])`。

### 从抽样的 2026 年论文中总结的 Nature 页面原型

`Nature` 的图并非千篇一律的仪表盘式布局，而是反复使用几种鲜明的页面原型：

| 原型 | 布局特征 | 实用规则 |
|-----------|---------------|----------------|
| 示意图主导的复合图 | 一个宽幅故事 panel，下方配较小的定量 panel | 让示意图占据视觉层级的主导；支撑图应起验证作用，而不是争夺注意力 |
| 深色图像板 | 带荧光通道的重复黑色图块 | 只在图像板区域内使用黑色；比例尺、间隔和通道标签保持高对比度 |
| 临床三联图 | 顶部纵向随访行、中间森林图行、底部汇总行 | 各结局复用同一套列逻辑，共用图例放在该行上方 |
| 非对称主视觉布局 | 一个占主导的圆形/示意图 panel 加若干小支撑图 | 让一个 panel 跨多个网格单元；不要求 panel 大小相等 |

### Panel 标签与间隔

- 在左上边缘附近使用小号加粗小写 panel 字母。
- 间隔要紧凑但真实存在；深色与浅色模态相邻时加大间距。
- 图下方紧接密集图注时，底部多留空间。
- 避免装饰性的 panel 边框。结构应由对齐和留白来承载。

### 精简图例与直接标注

- 区域、通道或线条身份在空间上稳定时，使用直接标签。
- 优先在一行上方放一条共用图例条，而不是在多个坐标轴内重复图例。
- 密集的分类面积图用内嵌文字往往比用分离的图例更易读。
- 如果有图例，通常应无边框，且视觉上比数据更安静。

### 隐藏 x 刻度
柱代表方法且图例已列出其名称时：
```python
ax.set_xticks([])   # 隐藏 x 刻度标签；改用图例 + panel 标题
```

---

## 5) 柱状图规则

### 垂直柱（比较）
```python
bars = ax.bar(
    x_positions,
    values,
    yerr=std_values,
    capsize=5,
    color=colors,
    label=method_names,
    edgecolor='black',      # 清晰分隔
    linewidth=1.5,
)
```

### 水平柱（消融）
```python
ax.barh(
    y_positions,
    values,
    xerr=std_values,
    color=[(r, g, b, alpha) for alpha in alphas],
    ecolor='k',
    capsize=5,
)
```

### 柱内数值标注
以 32–36pt 在柱内或柱上方标出精确数值，无需网格也能读数：
```python
for bar, value in zip(bars, values):
    luminance = compute_luminance(bar_color)
    textcolor = 'white' if luminance < 128 else 'black'
    ax.text(bar.get_x() + bar.get_width()/2,
            bar.get_height() - 0.10,
            f'{value:.2f}',
            ha='center', va='bottom',
            fontsize=32, color=textcolor)
```

### 保证灰度印刷可辨的 hatch 编码
```python
hatches = ['/', '\\', '.', 'x', 'o']
for bar, hatch in zip(bars, hatches):
    bar.set_hatch(hatch)
```

### 误差棒样式
```python
error_kw = {
    'elinewidth': 2,
    'capthick': 2,
    'capsize': 15,
}
```

---

## 6) 折线 / 趋势图

- 线宽：2–3pt，控制 alpha。
- 标记大小：8–12pt 圆点。
- 对于临床或纵向随访三联图，在该行上方放一个共用图例，而不是每个坐标轴重复一次。
- 用渐变 alpha 表示时间推进：
  ```python
  from matplotlib.collections import LineCollection
  alphas = np.linspace(0.3, 0.9, n_segments)
  # 构建每段 alpha 不同的 LineCollection
  ```
- 用 `fill_between` 画不确定性带（alpha 保持较低：0.1–0.2）。
- 参考基线画成水平虚线：`ax.axhline(y=..., linestyle='--', alpha=0.3, linewidth=4)`。
- 不画网格；用稀疏的 y 刻度引导视线。

---

## 7) 热图规则

```python
import matplotlib as mpl

# 发散型（正/负）：按列的方向使用红 + 蓝 colormap
cmap_pos = plt.cm.Reds
cmap_neg = plt.cm.Blues_r

# 被屏蔽的 NaN 单元格显示为白色
cmap.set_bad(color='white')

# 按列归一化
norm = mpl.colors.Normalize(vmin=col_min, vmax=col_max)

# 移除边框
ax.set_frame_on(False)

# 移除刻度线，保留标签
ax.tick_params(axis='x', which='both', bottom=False, top=False, length=0)
```

单元格文字对比度：
```python
r, g, b, _ = cmap(norm(value))
luminance = 0.299*r + 0.587*g + 0.114*b
text_color = 'white' if luminance < 0.5 else 'black'
```

---

## 8) 雷达图 / 极坐标图

- 投影：`fig.add_subplot(projection='polar')`。
- 移除默认网格和 spine；绘制自定义辐条和等值多边形。
- 用各基准自己的刻度列表，把每根辐条归一化到显示范围（例如 45–90）。
- 用 `ax.set_theta_zero_location('N')` 从顶部开始。
- 图例：`bbox_to_anchor=(1.40, 0.05)`，位于右边缘外侧。

---

## 9) 导出策略

### SVG 是必需的主格式

SVG 保留可编辑文字（当 `svg.fonttype = 'none'` 时），支持无损缩放；凡是文字标签可能需要事后在 Illustrator 或 Inkscape 中对齐的图，都必须使用 SVG。始终先保存 SVG。

```python
import os
os.makedirs('./figures/', exist_ok=True)
fig.tight_layout(pad=2)   # 默认值；紧凑多 panel 用 pad=1

# ── 主格式 ── 可编辑矢量，文字为 <text> 节点 ─────────────────────────
fig.savefig('./figures/name.svg', bbox_inches='tight')

# ── 次要格式 ── 位图，用于快速预览 / 投稿系统 ────────────────
fig.savefig('./figures/name.png', dpi=300, bbox_inches='tight')

plt.close(fig)   # 始终关闭以释放内存
```

**DPI 指南（仅 PNG）**：
- `dpi=300` — 所有图类型的标准值。
- `dpi=600` — 含许多方法的密集柱状图 panel。

**绝不**使用 `svg.fonttype = 'path'`（matplotlib 默认值）：它会把字形转成贝塞尔曲线，破坏文字可编辑性。强制的三行 rcParams（见 api.md）必须在任何 `savefig` 调用之前设置。

---

## 11) 多 panel 信息架构

### 规则：每个 panel 必须回答一个独有的科学问题

在多 panel 图中，每个 panel 都应独立提供信息。遮住任何一个 panel，都应留下无法从其他 panel 补回的缺口。

**推荐的三级递进**：

| 层级 | 回答的问题 | 典型编码 |
|-------|------------------|-----------------|
| 概览 | “整体格局是什么？” | 堆叠柱状图、组成 |
| 偏离 | “每组有何独特之处？” | Z-score 热图（发散型 cmap） |
| 关系 | “变量如何共同变化？” | 散点图 / 气泡图 |

### 去冗余检查清单

定稿之前：

- [ ] Panel b **没有**以另一种视觉形式重复展示 panel a 的同一数据
- [ ] Panel c 增加了 a 和 b 中没有的维度（例如相关性、生物学关系）
- [ ] 每个 panel 有自己的轴标签词汇（不同的 x/y 量）

### 常见冗余陷阱

| 陷阱 | 示例 | 修正 |
|------|---------|-----|
| 绝对值 + 绝对值 | 堆叠柱状图（%）+ 同一 % 的热图 | 把热图换成 z-score 偏离 |
| 父图的子集 | 仅含肿瘤的排序柱状图只是堆叠柱状图中的一列 | 换成散点图：肿瘤 % vs. 免疫 % |
| 两个排序 | 两个相关指标的排序柱状图 | 把其中一个换成散点图 / 气泡图 |
| 图表不同、数据切片相同 | 饼图 + 堆叠柱状图 | 合并，或把其中一个换成关系图 |

### Z-score 偏离热图（与组成柱状图互补）

panel a 展示绝对组成时，panel b 应展示每组**有哪些反常之处**：

```python
# heat：DataFrame（队列 × 细胞类型类别），数值单位为 %
z = (heat - heat.mean(axis=0)) / heat.std(axis=0)
im = ax.imshow(z.values, cmap="RdBu_r", aspect="auto", vmin=-2.5, vmax=2.5)
# colorbar 标签：
cbar.set_label("Z-score vs pan-cohort mean")
```

使用 `RdBu_r`（红 = 高于平均的富集，蓝 = 低于平均的耗减）。这种发散视图与 panel a 的绝对百分比视图正交。

### 气泡散点图（与前两者互补）

当 a = 组成、b = 偏离时，panel c 应揭示**生物学共变**：

```python
# x：主导区室（例如肿瘤 %）
# y：功能读出（例如免疫细胞 %）
# size：第三变量（例如间质 %）
ax.scatter(x, y, s=stroma * scale, c=colors,
           edgecolors="white", linewidth=0.8, alpha=0.9)
# 在 x 中位数和 y 中位数处画象限参考线
ax.axvline(np.median(x), lw=1.2, ls="--", color="#767676", alpha=0.6)
ax.axhline(np.median(y), lw=1.2, ls="--", color="#767676", alpha=0.6)
```

用小号灰色文字标注各象限（“Immune-hot / low tumor”、“Immune-desert / high tumor”……）。

---

## 10) 复现检查清单

为符合 Nature 发表标准：

- [ ] **强制的开头几行**：`font.family='sans-serif'`、`font.sans-serif=['Arial','DejaVu Sans','Liberation Sans']`、`svg.fonttype='none'`
- [ ] **保存为 SVG**（主格式）。PNG dpi=300 作为可选的位图预览。
- [ ] 顶部和右侧 spine 关闭；图例无边框
- [ ] 有意识地选择图架构：网格、示意图主导的复合图、图像板或非对称主视觉布局
- [ ] 基础字号 ≥ 16；大型柱状图 panel 用 24；大型 panel 的轴标签用 32–54
- [ ] 颜色取自蓝-绿-红-中性语义配色
- [ ] 黑色背景仅用于成像图像板，不用于普通图
- [ ] 直接标签或一条图例条更易读时，省略图例或共用图例
- [ ] Y 轴范围收紧到数据区间（数值在 80–95 时不用 0–100）
- [ ] 图例中已列出方法名时，隐藏 x 刻度
- [ ] 图例放在专用 panel 中，或设置 `frameon=False`
- [ ] 保存前调用 `tight_layout(pad=2)`
- [ ] 保存后调用 `plt.close(fig)`
