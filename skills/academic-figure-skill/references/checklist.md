# QA 协议

这是一份**可由 LLM 执行**的质量保证协议。生成图的代码后，LLM 自动执行本协议，作为 Hub 工作流的 Step 5。每项检查都说明要在生成的代码中找什么、如何核验，不需要外部脚本。

## 自动校验

对任意生成的脚本运行自动检查：
```bash
python academic-figure-skill/scripts/qa_validator.py <script.py>
```
它无需人工审查即可校验 AP-0 至 CL-7。完整检查项见 `academic-figure-skill/scripts/qa_validator.py`。

## 协议结构

协议分四轮执行。Pass 0 捕捉常见反模式。Pass 1 核验代码层面的合规性。Pass 2 检查视觉逻辑与数据完整性。Pass 3 核验渲染输出。每项未通过的检查都附有修复动作。

**停止条件：** 如果 Pass 0 或 Pass 1 发现 >2 项未通过，先修复并重跑该轮，再继续。只有 ≤2 个小问题的轮次可以继续，但要在报告中注明警告。

---

## Pass 0：反模式扫描（快速、影响大）

先运行这些检查。它们能捕捉审稿人最常指出的问题，且只需几秒即可核验。

### AP-0：样式基线注入（Style Baseline Injection）

**检查方法：** 确认生成的代码以参考文件中的三个强制基线代码块开头。按顺序搜索以下确切代码模式：

1. 字体排版基线必须包含以下全部内容：`font.family`、`font.sans-serif`、`font.size: 7`、`axes.spines.top: False`、`axes.spines.right: False`、`axes.linewidth: 0.6`、`xtick.direction: 'out'`、`legend.frameon: False`
2. 配色基线必须包含：`CATEGORICAL = ["#2166AC", "#B2182B", "#1B7837", "#F1A340", "#762A83", "#666666"]` 以及 `DIVERGING = ["#2166AC", "#F7F7F7", "#B2182B"]`
3. 导出基线必须包含：`pdf.fonttype: 42`、`svg.fonttype: 'none'`，以及名为 `save_cns_figure` 的函数

**通过条件：** 三个基线代码块全部存在，且数值完全一致。不得修改、不得遗漏，也不接受“类似的版本”。

**未通过时修复：** 从 `references/typography.md`、`references/color-palettes.md` 和 `references/export-specs.md` 逐字复制代码块。插入到脚本顶部、任何 panel 代码之前。不要改动数值。

### AP-1：默认配色（Default Color Palette）

**检查方法：** 在生成的代码中扫描以下模式。任一匹配即为 FAIL。

| 模式 | 含义 |
|---------|---------------|
| `cmap='tab10'`, `cmap='tab20'`, `cmap='jet'`, `cmap='rainbow'`, `cmap='hsv'` | matplotlib 默认 colormap |
| `plt.cm.tab10`, `plt.cm.tab20`, `plt.cm.jet` | 引用 matplotlib 内置 colormap |
| `sns.color_palette('deep')`, `sns.set_palette('muted')`, `sns.color_palette()` | seaborn 默认色板（deep/muted/pastel/bright/dark/colorblind） |
| `palette='deep'`, `palette='muted'`, `palette='Set1'`, `palette='Set2'` | seaborn/ggplot2 默认色板名 |
| `scale_color_hue()`, `scale_fill_hue()` | ggplot2 默认色相标度 |
| `scale_color_brewer(palette='Set1')`, `scale_fill_brewer(palette='Set2')` | ggplot2 Brewer 定性标度 |
| `brewer.pal(n, 'Set1')`, `brewer.pal(n, 'Paired')` | RColorBrewer 定性色板 |

**未通过时修复：** 换成自定义 hex 颜色。加载 `references/color-palettes.md` 并选择语义配色。绝不能只是换成 viridis 了事，要选择能为图的科学信息服务的颜色。

**通过条件：** 代码中不出现上述任何模式，改用自定义 hex 颜色（`#XXXXXX`）。

### AP-2：Jet / Rainbow Colormap

**检查方法：** 搜索用作 colormap 名称的 `jet`、`rainbow`、`hsv`。

**未通过时修复：** 换成感知均匀的顺序型 colormap。发散型数据使用 Academic Figure Skill 标准配色 `#2166AC - #F7F7F7 - #B2182B`。顺序型数据使用 viridis、cividis 或自定义的蓝色顺序色阶。

**通过条件：** 连续数据场景中没有 jet/rainbow/hsv colormap。

### AP-3：四边边框（Four-Sided Borders）

**检查方法：** 确认代码中存在以下内容（它们会关闭上/右 spine）：

- **Python：** `axes.spines.top: False` 且 `axes.spines.right: False`（在 rcParams 中或逐个坐标轴设置）
- **R ggplot2：** `theme(panel.grid = element_blank())`，或 `theme_bw()` + 移除 spine，或使用简洁主题
- **R base：** 显式设置 `bty='l'` 或移除 spine

**未通过时修复：** 添加移除 spine 的代码。matplotlib：`ax.spines[['top','right']].set_visible(False)`。R：`theme(panel.grid = element_blank())`。

**通过条件：** 上、右 spine 已移除；没有默认的灰色网格背景。

### AP-4：图例遮挡（Legend Occlusion）

**检查方法：** 查找调用 `ax.legend()` 或 `plt.legend()` 时既没有 `bbox_to_anchor`，`loc` 也不在绘图区外的情况，此时图例默认落在绘图区内。同时检查 R：`theme(legend.position = c(...))` 的坐标是否位于绘图区内。

**未通过时修复：** 把图例移到外侧：Python 用 `ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left', frameon=False)`；R 用 `theme(legend.position = 'right')` 或 `'bottom'`。也可以改用直接标注（直接在数据点/线条上注释）。

**通过条件：** 图例在绘图区外；或有理由放在内部且不遮挡数据；或改用直接标注。

### AP-5：仅有低分辨率导出（Low-Resolution Export Only）

**检查方法：** 代码是否包含矢量导出（`savefig(..., '*.pdf')`、`savefig(..., '*.svg')`、`ggsave('*.pdf')`、`ggsave('*.svg')`、`cairo_pdf()`、`pdf()`）？如果只有 PNG/JPG 导出，则为 FAIL。

**未通过时修复：** 添加矢量导出。Python：`fig.savefig('figure.pdf', bbox_inches='tight', dpi=300)`。R：`ggsave('figure.pdf', device=cairo_pdf)`。

**通过条件：** 代码中至少有一种矢量格式导出（PDF/SVG/EPS）。

### AP-6：缺少单个数据点（小样本量，Missing Individual Data Points）

**检查方法：** 如果图是柱状图或箱线图，且样本量看起来较小（从数据或上下文判断每组 n < 10），确认显示了单个数据点。查找 `stripplot`、`swarmplot`、`geom_point`、`geom_jitter` 或叠加的 `scatter`。

**未通过时修复：** 叠加单个数据点。Python：`sns.stripplot()` 或带抖动的 `ax.scatter()`。R：`geom_point(position = position_jitter(width = 0.1))`。

**通过条件：** 小样本量的柱状图/箱线图能看到单个数据点。如果 n 明显很大（每组 >30），本检查为 N/A。

### AP-7：默认字体（Default Font）

**检查方法：** 确认字体族显式设为 Arial、Helvetica 或 Liberation Sans。Python 检查 rcParams 中的 `font.family` 或 `font.sans-serif`；R 检查 `base_family` 或 `element_text(family=...)`。

**未通过时修复：** Python：在 rcParams 中添加 `font.sans-serif: ['Arial', 'Helvetica', 'Liberation Sans']`。R：在主题中添加 `base_family = 'Arial'`，或使用 `showtext` 包。

**通过条件：** 字体族显式设为 Arial/Helvetica/Liberation Sans，而不是沿用系统默认字体（DejaVu Sans、R 默认 sans）。

---

## Pass 1：代码层面的合规性

每项检查包括：**扫描内容**、**通过条件**和**未通过时的修复方法**。

### CL-1：字号下限（Font Size Floor）

**扫描内容：** 代码中所有字号声明。
- Python：`font.size`、`fontsize=`、`labelsize`、`titlesize` 参数
- R：`base_size`、`element_text(size=)`、`gpar(fontsize=)`

**通过条件：** 没有 < 5 的字号值。基础/默认字号 ≥6（期刊图通常为 6-7）。

**未通过时修复：** 把低于 5pt 的值提高到 ≥5。密集图的坐标轴刻度标签可以用 5pt，其他文本至少用 6-7pt。

### CL-2：图尺寸（Figure Dimensions）

**扫描内容：** 图尺寸声明。
- Python：`figsize=(W, H)`、`W * mm_to_inch`、`W / 25.4`
- R：`width = W, height = H`，配合 `units = 'mm'` 或 `'in'`

**通过条件：** 宽度在 89mm（单栏）或 183mm（双栏）的 ±3mm 以内。高度 ≤ 247mm。

**未通过时修复：** 调整尺寸以匹配目标栏宽。重新计算：单栏用 `figsize=(89/25.4, height/25.4)`。

### CL-3：导出 DPI（Export DPI）

**扫描内容：** savefig/ggsave 中的 `dpi=`，R png/tiff 设备中的 `res=`。

**通过条件：** 位图导出的 DPI ≥ 300。矢量导出（PDF/SVG）不需要 DPI，但设置 dpi=300 也无害。

**未通过时修复：** 在所有保存调用中设置 `dpi=300`。matplotlib 默认 DPI 为 100，不足以用于印刷。

### CL-4：字体嵌入（Font Embedding）

**扫描内容：** Python rcParams 中的 `pdf.fonttype`、`svg.fonttype`。R 中是否使用 `cairo_pdf` 或 `showtext`。

**通过条件：** 存在 `pdf.fonttype: 42`（Python）。使用了 `cairo_pdf()` 或 `showtext`（R）。存在 `svg.fonttype: 'none'`（Python，且使用了 SVG 导出时）。

**未通过时修复：** 在 rcParams 中添加 `"pdf.fonttype": 42` 和 `"svg.fonttype": "none"`（Python）。使用 `cairo_pdf()` 设备（R）。

### CL-5：Spine 线宽（Spine Linewidth）

**扫描内容：** Python rcParams 中的 `axes.linewidth`。R 中的 `axis.line` 或 `panel.border` 主题元素。

**通过条件：** Spine 线宽为 0.5-0.8pt。数据元素（线、点）使用更粗的线条。

**未通过时修复：** 在 rcParams 中设置 `axes.linewidth: 0.6`（Python），或在主题中调整 `axis.line`（R）。默认的 1.0-1.5pt spine 对期刊图来说太粗。

### CL-6：刻度方向（Tick Direction）

**扫描内容：** Python rcParams 中的 `xtick.direction`、`ytick.direction`。R 中的 `axis.ticks` 主题。

**通过条件：** 刻度朝外（`'out'`），不朝内。朝内的刻度可能在绘图区边界与数据重叠。

**未通过时修复：** 在 rcParams 中设置 `xtick.direction: 'out'` 和 `ytick.direction: 'out'`。

### CL-7：导出完整性（Export Completeness）

**扫描内容：** 代码中的保存/导出调用。

**通过条件：** 至少有一个矢量保存（`*.pdf`、`*.svg` 或 `*.eps`），且至少有一个位图预览（≥300 dpi 的 `*.png` 或 `*.tiff`）。交付的代码中两者必须都有。

**未通过时修复：** 添加缺少的导出。始终同时交付两种格式。

---

## Pass 2：视觉逻辑与数据完整性

这些检查需要推理代码会产出什么，而不只是模式匹配。LLM 阅读代码、想象输出，并核验视觉逻辑。

### VI-1：核心结论可见性（Core Conclusion Visibility）

**问题：** 审稿人看这张图 3 秒，能看出 Step 0 确定的核心结论吗？

**检查方法：** 看代码的视觉层级：哪个元素的视觉权重最强（最大、颜色饱和度最高、位置最显眼）？承载结论的是不是这个元素？还是某个次要元素在视觉上占了主导？

**通过条件：** 承载核心结论的元素在视觉上占主导。如果 hero 元素与结论不一致，则为 FAIL。

**未通过时修复：** 调整视觉权重：增大 hero 元素的尺寸/饱和度，弱化与之竞争的元素，调整位置。如果无法让结论在视觉上占主导，说明这张图需要重新组织结构。

### VI-2：颜色可及性（Color Accessibility）

**问题：** 图在灰度下能看懂吗？是否有关键比较只靠红色和绿色区分？

**检查方法：**
1. 扫描是否只用 `#FF0000`/`red` 和 `#00FF00`/`green` 作为仅有的两种类别颜色
2. 确认关键比较至少有一种颜色以外的区分手段（形状、线型、直接标注、分面）

**通过条件：** 关键比较不只靠红绿配对区分。至少具备以下之一：额外的区分手段、色盲友好配色、直接标注。

**未通过时修复：** 添加形状/线型区分，或把红绿配对换成蓝橙或蓝紫。连续数据要确保 colormap 感知均匀。

### VI-3：数据墨水比（Data-Ink Ratio）

**问题：** 是否存在不承载信息的视觉元素？

**检查方法：** 查找：网格线（尤其是同时有主、次网格线）、装饰性边框、冗余图例项、不必要的背景填充、图表垃圾（二维数据上的 3D 效果、无谓的渐变、投影）。

**通过条件：** 所有视觉元素都服务于数据传达。没有网格线，或只有极少网格线（很浅、仅主网格线）。没有装饰性元素。

**未通过时修复：** 移除非数据元素。如果需要网格线引导读者，使用 `color='#E0E0E0', linewidth=0.3, alpha=0.3`。

### VI-4：坐标轴范围正确性（Axis Range Correctness）

**问题：** y 轴范围是服务于数据，还是在误导？

**检查方法：**
1. 柱状图的 y 轴是否从 0 开始？（必须如此，因为柱子用距基线的长度编码数值）
2. 非柱状图的坐标轴范围是否接近数据范围？（如果所有值都在 80-95，坐标轴应约为 75-100，而不是 0-100）
3. 对数标度是否在坐标轴标签中明确注明？

**通过条件：** 柱状图从 0 开始。非柱状图的坐标轴贴合数据。对数标度已标注。

**未通过时修复：** 调整坐标轴范围。柱状图：`ax.set_ylim(0, ...)`。非柱状图：`ax.set_ylim(data_min*0.9, data_max*1.1)`。

### VI-5：统计标注完整性（Statistical Annotation Completeness）

**问题：** 统计论断是否有可见证据支持？

**检查方法：** 如果代码包含显著性括号、p 值或统计标注，核验：
1. 写明了所用检验，或能从上下文推断
2. 定义了误差棒（SD、SEM、CI，是哪一种？）
3. 写明了 n，或能从数据计算得出
4. 如果使用星号，定义了星号阈值

**通过条件：** 统计标注完整且自洽。读者不看图注也能理解统计量的含义。

**未通过时修复：** 补充缺失的信息。优先使用精确 p 值而非星号。在代码注释中或图上定义误差棒类型。

### VI-6：Panel 标签一致性（仅多 panel 图，Panel Label Consistency）

**问题：** Panel 标签的位置、字体和样式是否一致？

**检查方法：** 确认所有 panel 标签调用使用相同的坐标系、相同的 fontsize、相同的 fontweight 和相同的位置偏移。检查是否混用放置策略（panel a 在左上角，panel d 在右下角）。

**通过条件：** 所有标签的样式和定位完全一致。没有缺失的标签。

**未通过时修复：** 把所有标签调用统一为同一模式。标准写法：`ax.text(-0.12, 1.02, label, transform=ax.transAxes, fontsize=8.5, fontweight='bold')`。

### VI-7：修改案例交叉比对（Revision Case Cross-Reference）

**问题：** 这种图型与期刊的组合是否匹配已知的同行评审拒稿模式？

**检查方法：** 加载 `references/revision-cases.md`。扫描案例，与以下内容比对：
1. 用户的图型（如热图、火山图、柱状图）
2. 用户的目标期刊（如已指定）
3. 该图型的常见失败模式（如“热图 → 默认红蓝 colormap”“火山图 → 缺少阈值线”“柱状图 → n < 10 时没有单个数据点”）

**通过条件：** 对每个匹配的案例，生成的代码中不得包含其描述的失败模式。如果某案例警告不要使用默认 colormap，而代码使用了 `cmap='jet'`，则为 FAIL。

**未通过时修复：** 应用匹配修改案例中描述的修复方法。每个案例都包含审稿人原话、修复动作和经验教训。

**匹配示例：**
- 热图 + Nature Genetics → 查看案例 1（默认红蓝 colormap）
- 柱状图/箱线图 + n < 10 → 查看案例 2（缺少单个数据点）
- 火山图 → 查看案例 3（缺少显著性阈值）
- 多 panel → 查看案例 4（各 panel 样式不一致）
- 示意图/模型图 → 查看案例 10（视觉语言不一致）
- 相关性热图 → 查看案例 8（缺少遮罩填充）
- 系统发育树 → 查看案例 9（末端标签难以辨认）

---

## Pass 3：视觉核验（渲染 + 检查）

Pass 0-2 核验的是**代码**。Pass 3 核验的是**输出**。这些问题在代码中看不出来，在渲染图中却很明显。

### VV-1：数据遮挡（Data Occlusion）

**问题：** 是否有视觉元素覆盖或重叠数据点、标签或其他关键信息？

**检查方法：** 检查渲染出的 PNG。查找：

| 问题 | 查看位置 |
|-------|--------------|
| 图例与数据重叠 | 图例边界框与散点/柱子坐标 |
| 基因/数据点标签相互重叠 | 标签注释附近的密集区域 |
| 颜色条挤占绘图区 | 热图/UMAP 的右边缘 |
| 误差棒越过坐标轴标签 | 下/上边距 |
| Panel 标签盖住数据 | 每个 panel 的左上角 |

**未通过时修复：**
- 图例遮挡 → 用 `bbox_to_anchor=(1.02, 1)` 移到外侧，或把 `loc` 调整到空白角落
- 标签重叠 → 字号减小 1pt、增大 xytext 偏移，或减少标注项；用 `adjustText`（Python）或 `ggrepel`（R）自动避让标签
- 颜色条拥挤 → 增大 `pad` 参数、减小 `shrink`，或把颜色条改为水平放在图下方
- 误差棒冲突 → 把 y 轴上限提高 10-15%
- Panel 标签遮挡 → 把标签偏移从 (-0.08, 1.02) 移到 (-0.15, 1.04)

**通过条件：** 看不到数据遮挡。所有标签、图例和注释都与数据元素明显分开。

### VV-2：布局规整性（Layout Regularity）

**问题：** 各 panel 是否正确对齐？边距是否一致？图是否均衡？

**检查方法：** 检查渲染出的 PNG。查找：
- 网格中 panel 的宽度/高度不均
- Panel 边缘未对齐
- 某个 panel 比同类小得多/大得多（有意设置的 hero panel 除外）
- 文本在图边界处被截断
- Panel 之间的留白过多或不一致
- 颜色条超出 panel 边界

**未通过时修复：**
- Panel 不均 → 在 gridspec 中显式设定 `width_ratios` 和 `height_ratios`；坐标轴相同的 panel 使用 `sharex=True, sharey=True`
- 文本截断 → 增大图边距：`gs.update(left=0.12, bottom=0.12)`，或使用 `bbox_inches='tight'`
- 间距不均 → 在整个 gridspec 中使用一致的 `wspace` 和 `hspace` 值
- 某个 panel 过于突出 → 检查它是不是预定的 hero panel；如果不是，调整 `height_ratios` 或 `width_ratios`

**通过条件：** Panel 对齐，边距一致，没有文本被截断，布局看起来是有意设计的。

### VV-3：文本可读性（Text Legibility）

**问题：** 在渲染尺寸下，所有文本是否真的能读清？

**检查方法：** 检查渲染出的 PNG。这才是最终依据：CL-1 的代码层面字号检查只核验设置，只有目视检查才能核验结果。检查：
- 坐标轴刻度标签，尤其是长字符串或旋转的标签
- 基因/蛋白名，小字号斜体可能模糊
- 图例文本，往往是图中最小的文本
- 颜色条刻度标签，颜色条太窄时可能挤在一起
- Panel 标签，应当一眼可见，不会淹没在杂乱的边距中

**未通过时修复：**
- 刻度标签太小 → 从 5pt 提高到 6pt，或用 45° 旋转代替 90°
- 基因标签难以辨认 → 从 4pt 提高到 5pt，或从斜体改为正体（小字号下正体比斜体更易读）
- 图例读不清 → 字号增大 1pt、精简图例内容，或移到更大的 panel
- 颜色条标签挤在一起 → 增大颜色条宽度（用 `aspect=10` 代替 `aspect=15`）

**通过条件：** 在预定印刷尺寸下，读者不必眯眼就能读清每个文本元素。

### VV-4：颜色渲染（Color Rendering）

**问题：** 颜色渲染是否符合预期？相邻颜色能否区分？

**检查方法：** 检查渲染出的 PNG。核验：
- 相邻的类别颜色在视觉上明显不同（不是同一色相的两种深浅）
- 渐变/顺序型 colormap 有可见的递进（不是看起来都一样）
- 阈值线在背景数据密度下仍然可见
- 火山图/UMAP 中的灰色 NS 点没有压过彩色信号点
- 白色或很浅的元素在白色背景上可见

**未通过时修复：**
- 相邻颜色太相似 → 拉大色相差；把其中一个换成色环上距离更远的颜色
- 渐变看不出来 → 增大 `vmin`/`vmax` 范围，或换用对比度更高的 colormap
- 阈值线被淹没 → 把线条颜色加深到 `#444444`，线宽增至 0.8pt，或添加低调的注释
- NS 点压过信号 → 把 NS 点的 alpha 从 0.4 降到 0.25，或先绘制 NS 点（更低的 zorder）
- 浅色元素看不见 → 添加很细的深色边缘（`edgecolors='#CCCCCC', linewidth=0.1`）

**通过条件：** 所有颜色区分都清晰可见。没有元素融入背景或其他类别。

### VV-5：数据信号完整性（Data Signal Integrity）

**问题：** 所绘数据是否真的承载了该图型所需的信号？这是最常见的一类静默失败：代码能运行，图也能渲染，但底层的数据生成在数学上是错的，结果产出空白或饱和的图。

**本检查适用于所有图型。** LLM 同时扫描生成的数据值和渲染出的像素输出。

**按图型检查：绘图前对生成的数据运行以下定量检查：**

| 图型 | 检查 | 通过条件 | 常见失败 |
|-----------|-------|---------------|----------------|
| **火山图（Volcano）** | `(padj < 0.05).sum()` | ≥10 个 DE 基因，且 ≤80% 总数 | 所有点都是灰色（p 值太大），或所有点都有颜色（p 值人为偏小） |
| **AUROC / ROC** | 任一 FPR 点处的 `(tpr - fpr).max()` | 任一曲线 ≥0.15 | 曲线贴着对角线（AUC≈0.5），或瞬间饱和（高 AUC 下公式失控） |
| **热图（Heatmap）** | `np.std(data, axis=1).mean()` | 行方差 > 0.2 | 行过于平坦：所有 Z-score 接近 0，聚类没有意义 |
| | `len(np.unique(data))` | > 30 个唯一值 | 数据全部相同或只有两个取值 |
| **柱状图（Bar chart）** | `abs(means.max() - means.min())` | 范围 > 0.05× means.max() | 所有柱子等高：没有信号 |
| | `(sem / mean).max()` | 每组 < 1.0 | 误差棒大于测量值 |
| **相关性矩阵（Correlation matrix）** | `abs(corr_mat).max()`（非对角线） | ≥0.3 | 没有相关性：图就是单位矩阵 |
| **RDA / PCA** | 组间方差 / 组内方差（有标签的分组） | 比值 > 1.0 | 各组完全重叠：排序失败 |
| **箱线图 / 小提琴图（Box / Violin）** | `abs(medians.max() - medians.min())` | ≥10% 数据范围 | 所有组分布相同 |
| **散点图（Scatter）** | `abs(pearson_r)` | 有标注的回归 ≥0.15 | 点形成没有形状的云团 |
| **折线图 / 趋势图（Line / Trend）** | `(y.max() - y.min()) / y.mean()` | 范围 > 0.1 | 平直线：没有趋势 |
| **多 panel 图通用** | 每个 panel 的像素内容密度 | 每个 panel：内容密度 > 1.5% | Panel 空白或不可见 |

**如何运行检查（两阶段）：**

**阶段 A：代码层面检查（渲染前）。** 扫描数据生成代码。对图中出现的每种图型，从数据数组计算相应统计量。如果任一统计量未满足通过条件，标记 VV-5 FAIL，并注明具体图型和数值。

**阶段 B：像素层面检查（渲染后）。** 从渲染出的 PNG 计算每个 panel 的内容密度。如果任一 panel 的非背景像素 <1.5%，标记 VV-5 WARN。如果非背景像素 >50%，标记 VV-5 WARN（可能过度重叠绘制）。

**未通过时修复：**
- 数据生成公式错误 → 调试公式；先用快速原型测试验证，再嵌入完整图中
- 参数过于极端 → 调整模拟参数（效应量、噪声水平、样本数）
- 全部为同一数值 → 检查是否有除以零、log(0) 或常量数组
- Panel 不可见 → 确认数据数组非空且在坐标轴范围内；检查 `set_xlim`/`set_ylim` 是否把所有数据排除在外

**通过条件：** 所有图型专属检查通过。所有 panel 的内容密度为 1.5%-50%。

### 视觉核验协议

1. **渲染图。** 运行生成的代码。如果本地没有 Python/R，跳过 Pass 3，并向用户说明这一限制。
2. **逐项检查。** 按顺序检查 VV-1 至 VV-5。不要一扫而过，每次只专注一项检查。
3. **修复并重新渲染。** 每个 FAIL 都需要修复代码并重新渲染。修复所有 VV 问题，重新渲染，再重新检查。最多 3 轮渲染-修复循环。
4. **卡住时升级。** 如果 3 轮后问题仍未解决，布局很可能需要重新组织。升级到审稿人模拟模式，做更全面的诊断。

**Pass 3 报告格式：**
```
Pass 3 — 视觉核验：
  [PASS] VV-1: 无数据遮挡
  [FAIL] VV-2: Panel (c) 图例超出图右边缘 — 调整 bbox_to_anchor
  [PASS] VV-3: 所有文本在 300dpi 下可读
  [WARN] VV-4: Treatment 蓝 (#2166AC) 与 Knockout 绿 (#1B7837) 可区分，但需检查灰度效果
  [FAIL] VV-5: AUROC AUC=0.94 曲线饱和 — fpr=0.05 处 tpr>0.99，公式失控
```

---

## QA 报告格式

执行完全部四轮后，输出结构化报告：

```
============================================================
Academic Figure Skill QA 报告
============================================================
图：[简要描述]
目标：[期刊]，[单/双] 栏
后端：[Python/R]

Pass 0 — 反模式扫描：
  [PASS] AP-1 默认配色
  [PASS] AP-2 Jet/Rainbow Colormap
  [FAIL] AP-3 四边边框 — 未移除上/右 spine
  [PASS] AP-4 图例遮挡
  ...

Pass 1 — 代码合规性：
  [PASS] CL-1 字号下限（最小 6pt）
  [FAIL] CL-2 图尺寸 — 宽度 120mm，不是 89mm 或 183mm
  ...

Pass 2 — 视觉逻辑：
  [PASS] VI-1 核心结论可见性
  [WARN] VI-2 颜色可及性 — 使用了红绿配对，需添加形状区分
  ...

Pass 3 — 视觉核验（需要渲染）：
  [PASS] VV-1: 无数据遮挡
  [PASS] VV-2: 布局规整，panel 对齐
  [FAIL] VV-3: 4pt 斜体基因标签难以辨认 — 增大到 5pt
  ...

汇总：
  Pass: X/Y   Fail: X/Y   Warn: X/Y

结论：
  [READY] — 所有检查通过。交付。
  [FIX]  — N 项未通过，需要处理。修复后重新运行本协议。
  [WARN] — 可以交付，附带上述保留性说明。

============================================================
```

## QA 之后

- **READY →** 所有轮次（0-3）通过。进入 Hub Step 6（交付）。交付时附上完整 QA 报告。
- **FIX →** 修复未通过的项目，只重跑未通过的那一轮；如果做了视觉改动，再为 Pass 3 重新渲染。最多 3 轮渲染-修复循环。
- **WARN →** 交付并注明警告，提醒用户。
- **SKIP Pass 3 →** 如果本地没有 Python/R 运行时，跳过 Pass 3（视觉核验），并警告用户：“已跳过 Pass 3（视觉核验）：本地没有 Python/R 运行时。投稿前请目视检查输出。”

如果一轮修复后仍有 >2 项未通过，或 Pass 3 问题在 3 轮渲染-修复循环后依然存在，升级到**审稿人模拟模式**（Hub SKILL.md 的“审稿人模拟模式”一节），做更全面的诊断。

如果一轮修复后仍有 >2 项未通过，图很可能存在结构性问题。在尝试更多修复之前，升级到**审稿人模拟模式**（Hub SKILL.md 的“审稿人模拟模式”一节），做更全面的诊断。
