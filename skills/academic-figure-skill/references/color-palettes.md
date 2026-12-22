# 配色参考

> **BASELINE -- COPY VERBATIM（基线，逐字复制）：** 把此代码块复制到每个生成的脚本中。不要修改数值、遗漏行，或换成默认配色。

```python
# Academic Figure Skill Nature/Cell/Science Color Palette -- COPY VERBATIM
CATEGORICAL = ["#2166AC", "#B2182B", "#1B7837", "#F1A340", "#762A83", "#666666"]
CATEGORICAL_EXTENDED = [
    "#2166AC", "#B2182B", "#1B7837", "#F1A340", "#762A83", "#666666",
    "#4393C3", "#D6604D", "#5AAE61", "#B35806", "#9970AB", "#999999",
]
DIVERGING   = ["#2166AC", "#F7F7F7", "#B2182B"]
SEQUENTIAL  = ["#F7FBFF", "#6BAED6", "#08306B"]
ACCENT_RED  = "#B2182B"
GREY        = "#999999"
BLACK       = "#222222"
```

```r
# Academic Figure Skill Nature/Cell/Science Color Palette -- COPY VERBATIM
categorical <- c("#2166AC", "#B2182B", "#1B7837", "#F1A340", "#762A83", "#666666")
categorical_extended <- c(
  "#2166AC", "#B2182B", "#1B7837", "#F1A340", "#762A83", "#666666",
  "#4393C3", "#D6604D", "#5AAE61", "#B35806", "#9970AB", "#999999"
)
diverging  <- c("#2166AC", "#F7F7F7", "#B2182B")
sequential <- c("#F7FBFF", "#6BAED6", "#08306B")
accent_red <- "#B2182B"
grey       <- "#999999"
black      <- "#222222"
```

---

## Nature / Cell / Science 配色规则

Academic Figure Skill 使用克制、适合期刊的配色，而不是 matplotlib、ggplot2、seaborn、Excel、Scanpy 的默认配色或彩虹配色。目标效果是：高对比度、适合印刷、兼顾色盲读者，并按语义分配颜色。

### 1. 使用语义角色

- 蓝色 `#2166AC`：主要参照、对照、基线或负方向。
- 红色 `#B2182B`：最强的强调，疾病/高风险/上调方向；谨慎使用。
- 绿色 `#1B7837`：处理、恢复、有益，或正交的生物学分组。
- 橙色 `#F1A340`：红色已留作强调时的次要对比色。
- 紫色 `#762A83`：第三/第四类别、模型家族或另一谱系。
- 灰色 `#999999`：背景、不显著、其他或低优先级类别。

### 2. 限制高饱和颜色的面积

使用 2-4 种主色加一种强调色。强调色应只占很小的面积：选定的标签、阈值高亮、排名靠前的基因，或单个 hero 结果。大面积的高饱和红色块会让图显得危言耸听，在印刷品中也更难读。

### 3. 避免只靠红绿编码

配色中可以同时出现红色和绿色，但它们不能是关键比较的唯一线索。至少添加一种冗余编码：形状、线型、直接标注、分面或排序。

### 4. 让配色匹配数据类型

- 类别型数据：六类以内使用 `CATEGORICAL`。
- 超过六类：使用 `CATEGORICAL_EXTENDED`，再添加直接标注或分组；尽可能避免有 12 个以上小条目的图例。
- 发散型数据，如 log2FC、z-score、带符号的相关性：使用 `DIVERGING`，中心设在科学意义上的零点。
- 顺序型数据，如表达量、密度、丰度、置信度：使用 `SEQUENTIAL` 或感知均匀的单色相 colormap。
- 不显著点或背景点：使用低 alpha 的灰色，绘制在信号图层下方。

### 5. 绝不使用这些配色

最终的期刊配色不得使用 `jet`、`rainbow`、`hsv`、`tab10`、`tab20`、seaborn `deep/muted/pastel/bright/dark/colorblind`、ggplot2 默认色相、Excel 默认配色，以及 Brewer 定性色板 `Set1/Set2/Set3/Paired`。它们一看就是默认配色，可能扭曲亮度，或在多 panel 图中显得拥挤。

### 6. 多 Panel 一致性

同一张图的所有 panel 中，一种颜色只表示一个含义。如果蓝色在 panel a 中表示对照，在 panel d 中就不能表示处理。在整张图中，把红色留给唯一最强的结果或风险方向。

## 快速使用

**Python**
```python
colors = CATEGORICAL[:n_groups]
ax.plot(x, y, color=CATEGORICAL[0])
ax.scatter(x_ns, y_ns, color=GREY, alpha=0.25)
```

**R**
```r
scale_color_manual(values = categorical[seq_len(n_groups)])
scale_fill_gradientn(colors = diverging)
```
