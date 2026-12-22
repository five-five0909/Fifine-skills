---
name: academic-figure-skill
description: 为 Nature/Cell/Science 等期刊制作学术级科研图（scientific figure）。用户要求为论文投稿创建（create）、润色（polish）、审查（review）或导出（export）科研图时使用。触发词：scientific figure、manuscript figure、figure for Nature/Cell/Science、manuscript submission、科研图、论文配图、投稿图。不适用于：交互式仪表盘 interactive dashboard（Plotly/Bokeh/Altair）、无发表意图的探索性数据分析（exploratory data analysis）、数学函数图（math function plots）、饼图/3D 图（pie/3D charts）、PowerPoint 幻灯片，或以 Illustrator/Figma 为主的设计。涉及统计检验、数据清洗、文献综述或代码调试的请求一律跳过，这些不是作图任务。
---

# Academic Figure Skill 总览

Academic Figure Skill 为 Nature/Cell/Science 系列期刊生成发表级科研图。每张图都从科学问题出发，而不是从模板出发。

## 设计原则

**1. 一张图，一个核心信息。**
CNS 审稿人浏览很快，一张图必须在 3 秒内传达主要结论。删除会稀释核心信息的网格线、边框和图例条目。默认做到最简，而不是最满。

**2. 克制用色胜过大量用色。**
默认调色板（matplotlib tab10、ggplot2 hue_pal、Excel 配色）会立刻暴露“没有经过设计”。使用 2-4 种有语义的主色 + 1 种强调色。见 `references/color-palettes.md`。

**3. 为印刷设计，而不是为屏幕设计。**
期刊栏宽是固定的（单栏 89 mm，双栏 183 mm）。创建图时就设定尺寸，绝不在渲染后再缩小。

**4. 矢量优先，栅格兜底。**
线条图、散点图、柱状图 → PDF/SVG/EPS。只有真正的栅格内容（热图色块、显微照片）才使用 ≥300 dpi 的 TIFF/PNG。

---

## 完整工作流

每个请求都遵循这个闭环。绝不跳步，绝不臆测用户的问题。

```
收到用户请求
       │
       ▼
  Step -1: 理解任务 ←── 首先派发。如果用户给了数据，
       │                但没说想了解什么，就提问。
       ▼
  Step 0: 解析数据并匹配任务 ←── 数据解析由问题引导，
       │                         而不是由模板引导。
       ▼
  Step 1: 推荐并论证 ←── “要回答你的问题，需要这 N 个 panel，
       │                 理由如下。”N 取决于问题，
       ▼                 而不是某个固定数字。
  用户确认 ──→ 否 → 修改推荐方案
       │
       ▼ 是
  Step 2: 运行时与环境 ←── 检测 Python + R 是否可用。
       │                   缺失则安装或配置。
       ▼
  Step 3: 注入样式基线 ←── 排版 + 配色 + 导出代码块。
       │                   逐字（VERBATIM）复制到每个脚本。
       ▼
  Step 4: 扫描生产资产 ←── ls assets/figures/。对方案中的
       │                   每个 panel 都检查是否有匹配脚本。
       ▼
  Step 5: 生成 ←── 有匹配脚本 → COPY-FIRST → native run。
       │           无匹配 → 跨类型继承（cross-type inherit）。
       ▼
  Step 5.5: 校验数据 ←── 渲染之前先做数据合理性检查。
       │
       ▼
  Step 6: QA 协议 ←── 4 轮 QA（AP-0..AP-7、CL-1..CL-7、
       │              VI-1..VI-6、VV-1..VV-5）。修复 → 重新渲染。
       ▼
  Step 7: 交付 ←── 矢量 PDF 主文件 + 300dpi PNG 预览
                   + QA 报告 + 统计报告
```

---

### Step -1: 理解任务（Understand the Task）— 首先派发

**读取任何数据文件之前，先弄清用户想了解什么。** 没有问题的数据集只是一张电子表格，不是图。整个可视化方案都源自这个问题。

把请求归入以下之一：

| 用户意图 | 信号 | 示例 |
|-----------|--------|---------|
| **用户指定了图型** | "Make a volcano plot" / "画个热图" | 用户清楚自己要什么。按指定图型进入 Step 1。 |
| **用户有问题 + 数据** | "Does Treatment affect Pheno1?" / "What drives Group differences?" | 用户有科学问题。进入 Step 0。 |
| **用户给了数据，没有问题** | "Analyze this data" / "Visualize this" / "看看这个数据" | **停下。询问用户：“你想从这份数据中了解什么？是比较组间差异、寻找相关性、发现离群值，还是检验某个假设？”** 用户澄清之前不要继续。没有问题时，绝不生成泛泛的“分析”。 |
| **外观修改** | "Change this bar to blue" / "调整字号" | 跳到 Steps 4-6。不需要契约。 |

**如果用户给了数据却没有提出问题，默认的回应是一个问题，而不是一张图。**

---

### Step 0: 分类与解析

**Step 0a — 先对图的原型分类。** 解析数据之前，先把图归入四种原型之一。原型决定布局策略。

| 原型 | 描述 | 布局策略 |
|-----------|------------|----------------|
| `quantitative_grid` | 所有 panel 的科学权重相等。由相关数据图组成的标准网格。 | **对称。** 没有 hero panel。panel 尺寸相等。 |
| `schematic-led` | 以示意图/模型图为锚点，由数据 panel 支撑。 | **非对称。** 示意图就是 hero。数据 panel 起支撑作用。 |
| `image_plate + quant` | 显微图像/照片与定量分析配对。 | **非对称。** 图像板就是 hero。定量 panel 起支撑作用。 |
| `asymmetric_mixed` | 各 panel 信息密度不同。由一个高密度概览（热图/PCA/UMAP）主导。 | **非对称。** 信息密度最高的 panel 就是 hero。 |

**不确定时，默认使用 `asymmetric_mixed`**：它能得到 Nature 风格的外观，即一个主导 panel + 若干从属证据 panel。除补充材料外，纯对称网格在顶级期刊中很少见。

把原型传给 `compose_figure(archetype=...)`。当原型不是 `quantitative_grid` 或 `symmetric` 时，引擎会自动检测哪个 panel 是 hero，并应用非对称布局。

**Step 0b — 解析数据。** 原型确定后，读取并分析数据，但只看与问题相关的方面。

1. **解析结构：** 加载数据。统计行数、列数。对每一列分类（连续 / 分类 / 分组标签 / 标识符）。

**数据完整性规则 — 不可协商：**

- **使用用户提供的全部数据。** 绝不降采样，绝不挑选“有代表性的”行，绝不“为了简单只选几列”，用户给了 1200 行时绝不 `np.random.choice(df, 12)`。用户的数据就是事实依据，删减数据等同于伪造证据。
- **如果担心渲染性能**（例如 >50K 个点的散点图），使用 `rasterized=True` 或适合矢量输出的密度表示。绝不用抽样来解决渲染问题。
- **如果生产脚本期望的数据形状**与用户提供的不同（例如脚本需要 `real_value.csv + pred_value.csv`，而用户有 `Pheno1-Pheno8`），不要擅自挑两列来适配。告知用户：“这个脚本需要成对的 X/Y 数据，而你的数据有 N 列。应该用哪两列作为 X 和 Y？”等待确认后再继续。
- **如果因任何原因丢弃了行或列**，必须准确说明丢弃了多少、为什么丢弃，并在 QA 报告中取得用户确认。静默丢失数据是本 skill 第二严重的 bug。

2. **做由问题引导的分析：** 问题决定计算什么。
   - “X 在组间是否有差异？” → 计算组均值、组间/组内方差、两两检验
   - “什么在驱动 Y？” → 计算相关矩阵、PCA、特征重要性
   - “这两个变量是否相关？” → 计算相关性、拟合直线、检查残差
   - “分布是什么样的？” → 计算汇总统计量、检验正态性、检测离群值
3. **不要做泛泛的分析。** 如果问题是组间差异，就不要报告完整的相关矩阵；如果问题是相关性，就不要为每一种可能的分组计算组均值。数据解析为问题服务，而不是反过来。

---

### Step 1: 推荐图型并论证

根据问题和数据形态，提出可视化方案。对每个 panel 说明：

1. **这个 panel 回答什么问题？** — 每个 panel 一句话。
2. **为什么用这种图型？** — 依据数据特征论证选择，而不是依据习惯。
3. **需要多少个 panel？** — 由不同问题的数量决定，而不是由模板决定。两个问题 → 两个 panel。六个问题 → 六个 panel。不要凑数的 panel。

推荐方案必须遵循以下结构：

```
可视化方案

科学目标：[一句话 — 用户想了解什么]

| Panel | 图型 | 回答的问题 | 数据依据 |
|-------|------------|---------|------------|
| (a)   | [图型]     | [问题] | [例如 Pheno1-6 all r>0.9 → 热图] |
| (b)   | [图型]     | [问题] | [例如 PC1=92% → 按组着色的 PCA] |
| ...   | ...        | ...     | ... |

合计：N 个 panel。布局：[M×N]。期刊：[目标期刊]。
```

**收到用户反馈后重新评估。** 如果用户说“再加上 X”或“不需要 Y”，更新方案并重新展示。只有得到明确确认后才能继续。

---

### Step 2: 运行时与环境

方案确认之后、生成任何代码之前，先核实执行环境。

1. **检测可用的运行时：**

```bash
python --version 2>/dev/null || python3 --version 2>/dev/null
Rscript --version 2>/dev/null || ls "/c/Program Files/R/"*/bin/Rscript.exe 2>/dev/null
```

保存为 `PYTHON_AVAILABLE`、`R_AVAILABLE`、`R_PATH`。

2. **把运行时与方案匹配：** 对已确认方案中的每个 panel：
   - 如果存在生产脚本（将在 Step 3 检查）→ 必须有该脚本语言对应的运行时
   - 如果不存在生产脚本 → 用 Python（默认）或 R（用户偏好）生成

3. **处理缺失的运行时：**
   - 需要 R panel 但找不到 R → 告诉用户：“panel (c) 需要 R 和 ComplexHeatmap。请安装 R，否则我将使用 Python 回退方案（质量较低）。”
   - 需要 Python panel 但找不到 Python → 告诉用户：“找不到 Python。请安装 Python 3.9+。”
   - 缺少 R 包 → 提供 `install.packages(...)` 命令
   - 缺少 Python 包 → 提供 `pip install ...` 命令

**不要静默回退。** 由用户决定是安装缺失的运行时，还是接受较低的质量。

---

### Step 3: 注入样式基线（始终最先执行）

加载以下三个文件，把其中标有 "COPY VERBATIM" 的代码块复制到脚本中：按顺序放在最顶部，位于任何 panel 逻辑之前：

1. `references/typography.md` — rcParams/theme 代码块。字体、轴线（spine）、刻度、图例默认值。
2. `references/color-palettes.md` — PALETTE 常量。所有颜色变量。
3. `references/export-specs.md` — 字体嵌入 + 保存函数。

同时阅读 `references/journal-specs.md`，获取目标尺寸（单栏 89mm / 双栏 183mm）。

---

### Step 4: 扫描生产资产（每个 panel）

**在方案确认之后、代码生成之前执行。对已确认方案中的每个 panel：**

1. **首先阅读 `references/directory-map.md`。** 该表把用户用语（中文 + 英文）映射到确切的 `assets/figures/<dir>/` 路径。在 "Keywords" 列中找到用户的描述 → 使用对应的确切目录路径。这可以避免第二常见的反复出现的 bug：“柱状图”匹配到错误的柱状图子目录。
2. 用 `ls assets/figures/<matched-dir>/` 核实目录存在且包含脚本。
3. 检查匹配目录中的生产脚本（`.py`、`.R`、`.r`）。
4. 对每个匹配项，检查脚本语言的运行时是否可用（来自 Step 2）。
5. **核实脚本能否用于用户数据。** 阅读脚本，找出脚本的“数据入口点”，即哪些变量接收外部数据（列名、数据框、文件路径），并把它们映射到用户的数据列。如果映射成立但列名不同（例如脚本期望 `length`/`number_of_cds`，而用户有 `Pheno1`/`Pheno2`），标记为 "visual adapt"：保留脚本的视觉系统，只改变数据映射。只有当数据结构根本不同时（例如脚本期望成对的 X/Y CSV 文件，而用户只有一张宽表），才标记为 "incompatible"。
6. **回退：** 只有当 `directory-map.md` 中没有匹配条目时，才回退到扫描 `ls assets/figures/` 并匹配目录名。

每个 panel 的决策：

```
Panel 图型在 assets/figures/<type>/ 中有匹配
    │
    ├── 脚本存在 + 运行时可用 + 数据结构匹配 → COPY-FIRST。
    │   1. 把整个脚本文件复制到 work_dir/<panel>_production.<ext>
    │   2. 找到加载数据的那一行，只替换数据路径
    │   3. 执行：subprocess.run([python/r_bin, script])
    │   4. 如果失败：记录原因 → 降级为 VISUAL ADAPT 并告知
    │   5. 如果成功：组图时通过 Image.open() 加载渲染好的 PNG
    │   Panel 质量 = PRODUCTION。绝不为这个 panel 编写绘图函数。
    │
    ├── 脚本存在 + 数据列不同但结构匹配 → VISUAL ADAPT（新增）。
    │   保留脚本的视觉系统（布局、坐标、colormap、标注、插图位置、
    │   统计叠加层），只改变数据映射。
    │
    │   VISUAL ADAPT 协议 — 保留生产脚本的视觉系统：
    │
    │   **Step 0: 语义匹配检查（新增 — 在列映射之前执行）。**
    │   打开生产脚本配套的 PNG，回答：
    │   - 这个脚本实际产出什么？（带边际密度的散点图？分组 KDE？
    │     2D 核密度等高线？山脊图？小提琴图？）
    │   - 用户想要什么？（依据其请求："边际密度图"、"核密度图"、
    │     "分布图"、"density"、"KDE" 等）
    │   - 两者语义上是否兼容？（1D 对 1D？2D 对 2D？
    │     数据维度数相同？）
    │
    │   **如果是 → 进入第 1 步（列映射）。**
    │   脚本产出的正是用户想要的。列名不同，但视觉系统
    │   （布局、坐标轴、变换）可以保留。
    │
    │   **如果否 → 停下。不要做 VISUAL ADAPT。**
    │   列映射无法修复语义不匹配。无论怎么映射列，JointGrid 2D 散点
    │   脚本都不可能产出 1D 边际密度图。分两种情况：
    │   - 用户想要多个变量的 1D 密度 → 从 Ridge（密度填充 + 带宽）
    │     或 KDE/Density（分布模式）跨类型继承
    │   - 用户想要 2D 散点密度 → 找一个语义匹配的 2D 脚本
    │
    │   1. 找出脚本的数据入口点：
    │      - 它引用了哪些列名？（例如 "length"、"number_of_cds"）
    │      - 分组变量是什么？（例如 "type"、"Group"）
    │      - 用于过滤的列是什么？（例如 "is_drep95"）
    │   2. 映射到用户数据：
    │      - 脚本列 X → 用户列 ____（选择语义最相近的）
    │      - 脚本列 Y → 用户列 ____
    │      - 脚本分组列 → 用户列 ____（用户没有分组则为 None）
    │   3. 把映射展示给用户确认。
    │   4. **数据范围兼容性检查（新增）：** 复制脚本之前，核实用户的
    │      数据值与脚本的数学运算兼容。具体检查：
    │      - 脚本是否使用对数坐标轴？→ 用户数据不得有 ≤ 0 的值
    │      - 脚本是否归一化到 [0,1]？→ 用户数据的范围必须有限
    │      - 脚本是否使用开方/除法？→ 用户数据必须非负
    │      - 脚本是否对连续数据分箱？→ 用户数据必须有足够的范围
    │
    │      只要有任何一项检查不通过，就找出必须调整的视觉元素：
    │      - 对数坐标遇到负值 → 去掉对数变换，保留线性坐标轴
    │      - 归一化时范围为零 → 跳过归一化，使用原始值
    │      - 存在除零风险 → 加 epsilon 保护
    │      告诉用户去掉了哪些变换以及原因。
    │   5. 复制脚本。只修改：
    │      - 列名引用（查找替换：旧列名 → 用户列名）
    │      - 分组列映射（没有分组则设 group=None）
    │      - 与数据范围冲突的数学变换（来自第 4 步）
    │      - 数据路径
    │      - 绝不修改：布局结构、调色板、标注逻辑、
    │        图尺寸、导出参数
    │   6. 执行改好的脚本。核实输出 PNG 能正常渲染。
    │   7. 如果执行失败：记录原因 → 降级为 PARAM INHERIT 并告知
    │   Panel 质量 = PRODUCTION VISUAL SYSTEM。布局和美学来自
    │   生产脚本，只有数据来源发生了变化。
    │
    ├── 脚本存在 + 数据结构不兼容 → CROSS-TYPE INHERIT + 告知。
    │   告诉用户：“[dir] 中有脚本，但数据结构根本不同。
    │   将使用跨类型继承，视觉质量会较低。”
    │
    ├── 脚本存在 + 运行时不可用 → 提取参数。
    │   阅读脚本的完整内容。打开其配套 PNG。
    │   提取 Class A/B/C 参数。跨类型继承。
    │   告知用户质量上的取舍。
    │
    └── 没有脚本 → CROSS-TYPE INHERIT。
        按下方借用表，从相近的图型借用。
```

**借用表（没有匹配脚本时）：**

```
请求的图型          Borrow from（借用来源） 可迁移的内容
─────────────────────────────────────────────────────
RDA                PCA                  散点大小、alpha、椭圆样式
Radar              Bar                  调色板比例、图例样式
KDE / Density      Ridge                alpha 填充、线条颜色、带宽系数
UpSet              Confusion Matrix     填充色、边线颜色、字号
Single-cell traj.  PCA                  散点大小、alpha、colormap
Forest             Bar                  线宽、标记大小、配色逻辑
Sankey             （若存在则用自身脚本） 节点调色板、流带 alpha
Heatmap            CorrHeatmap          colormap、colorbar 设置
Correlation Scatter Scatter (basic)     点大小、alpha、回归线样式
```

#### Class A/B/C 参数提取

**Class A — 硬参数（逐字复制）：** 颜色 hex、alpha、线宽、标记大小、带宽、密度缩放、间距比例。

**Class B — 缩放参数（保持比例）：** 字号 → 按比例缩放到 Academic Figure Skill 的 7pt 基准。图尺寸 → 缩放到期刊栏宽。

**Class C — 逻辑参数（复制行为）：** 图例开/关、网格开/关、轴线（spine）可见性、统计标注格式、frameon。

#### 预览 PNG — 硬性规则

**在最终确定参数之前，必须打开配套 PNG。** 找到与脚本同名（basename 相同）的 PNG 并检查，自问：*我提取的参数能否重现这个视觉输出？* 如果不确定 → 重新阅读脚本。

---

### Step 5: 生成代码

**资产确认表（Asset Confirmation Table）— 必须是生成脚本的最开头几行。**

在任何 import 和任何基线代码块之前，生成的脚本必须以下面这个注释块原样开头：

```python
# Academic Figure Skill Asset Confirmation (verified against assets/figures/)
# (a) [figure type] → [asset path or "cross-type inherit"] → [native run | param inherit]
# (b) [figure type] → [asset path or "cross-type inherit"] → [native run | param inherit]
# ...
# RULE: "native run" = load pre-rendered PNG via Image.open().ax.imshow().
#       "param inherit" = drawing function below that copies Class A/B/C values.
#       If a panel says "native run" and you write a drawing function, you broke the contract.
```

**COPY-FIRST 规则 — 这是机械执行的规则，不是主观判断。**

对资产确认表中标记为 "native run" 的每个 panel：

1. **把生产脚本文件复制为工作文件。** 使用 `shutil.copy()` 或 shell `cp`。文件名必须是 `<panel_label>_production.<ext>`。
2. **只修改数据路径。** 打开复制后的文件，找到读取数据的那一行（`pd.read_csv(...)`、`read.csv(...)`、`read.delim(...)`），把路径替换为用户的数据路径。其他内容一律不改。
3. **执行复制后的脚本。** Python：`subprocess.run([sys.executable, script])`。R：`subprocess.run([r_bin, script])`。
4. **核实输出。** 检查输出的 PNG/PDF 文件存在且大小不为零。如果执行失败（语法错误、缺少包、数据不匹配），记录错误，在标注 REVISED 的资产确认表注释中把该 panel 改为 "param inherit"，然后改用跨类型继承继续。失败原因必须写入 QA 报告。
5. **对于 R 脚本：** 按 `references/r-rendering.md` 的要求，确保使用 `png(type="cairo")`，并在 `png()` 之前调用 `showtext_auto(FALSE)`。

**这在组图脚本中意味着：**
- "native run" panel → 没有绘图函数。脚本通过 `Image.open()` 加载预先渲染的 PNG。
- "param inherit" panel → 绘图函数，使用从指定资产中提取的 Class A/B/C 值。
- 如果某个 native run 失败 → REVISED 表显示已降级为 "param inherit" 及其原因。

**禁止的模式（出现即说明违反了 COPY-FIRST 规则）：**
- 绘图函数的名称与表中标记为 "native run" 的 panel 对应。
- 绘图函数是某个生产脚本的“简化版”。
- 从生产脚本中导入函数，而不是执行整个脚本。

脚本结构：
```
1. 资产确认表 Asset Confirmation Table（强制 — 最开头几行）
2. 样式基线（逐字来自 Step 3）— 只在顶部出现一次
3. 数据部分 — 所有用户数据都在此加载，绝不降采样
4. 执行生产脚本（用于 "native run" panel）— subprocess 调用
5. Panel 函数 — "native run" 用 PNG 加载器，"param inherit" 用绘图函数
6. 调用 compose_figure() — 处理布局、间距、标签、导出
```

**Python+R 混用：** 先运行 R panel，以符合规范的尺寸输出 PNG。Python 引擎通过 `ax.imshow()` 加载它们。

**R PNG 渲染：** 遵循 `references/r-rendering.md` 中的三条强制规则。绝不跳过，它们能避免最常反复出现的 R PNG 质量 bug。

---

### Step 5.5: 渲染前校验数据

对每个 panel 的数据数组执行对应图型的检查。渲染前修复未通过项。

```
Volcano: (padj < 0.05).sum() ≥ 10 AND ≤ 80%
AUROC:   (tpr - fpr).max() ≥ 0.15
Heatmap: np.std(data, axis=1).mean() > 0.2
Bar:     abs(means.max() - means.min()) / means.max() > 0.05
Corr:    abs(corr_mat).max() (off-diag) ≥ 0.3
PCA/RDA: between_group_var / within_group_var > 1.0
Box/Violin: abs(medians.max() - medians.min()) / data_range > 0.1
```

同时预测在目标 panel 宽度下可能出现的 3 个视觉问题，并在渲染前修复。

---

### Step 6: QA 协议

执行 `references/checklist.md` 中的 4 轮 QA 协议。

- **Pass 0：** 反模式扫描（AP-0 至 AP-7）+ 修改案例交叉比对（VI-7）
- **Pass 1：** 代码层面的合规性（CL-1 至 CL-7）
- **Pass 2：** 视觉逻辑与数据完整性（VI-1 至 VI-6）
- **Pass 3：** 渲染输出核验（VV-1 至 VV-5）

QA 关卡：READY（全部通过）→ 交付。FIX（≤2）→ 修复并重新运行。ESCALATE（>2）→ 审稿人模拟模式。

如果 Python/R 运行时不可用，跳过 Pass 3 并警告用户。

---

### Step 7: 交付

输出：
1. 完整代码块
2. QA 自检报告
3. 矢量 PDF 主文件 + 300dpi PNG 预览
4. **统计与可重复性报告** — 针对每个定量 panel：
   - n 的定义（每个重复代表什么？）
   - 中心统计量（均值？中位数？）
   - 离散程度 / 区间（SD？SEM？95% CI？— 明确使用的是哪一种）
   - 统计检验名称
   - 多重比较校正（如适用）
   - 源数据可追溯性（每个数据点由哪个文件/列产生）
   - 对于 ML/模型图：训练/验证/测试划分、随机种子数/折数、指标定义、基线定义
5. 建议的下一步

**统计报告不是可选项。** 没有统计说明的图不是发表级的图。审稿人期望看到这些信息，缺失时会要求补充。

---

## 审稿人模拟模式

如果用户问“这能通过审稿吗？”（"will this pass review?"）：

> 角色：你是 [期刊] 的审稿人。从 5 个角度审查：
> 1. 科学清晰度 — 主要信息能否在 3 秒内传达？
> 2. 视觉层级 — 最重要的元素是否最吸引目光？
> 3. 配色与无障碍 — 是否适合印刷、对色盲友好？
> 4. 排版与标注 — 在印刷尺寸下是否清晰可读？
> 5. 整体精致度 — 有没有任何让你“皱眉”的地方？

输出：结构化反馈，包含优先级（必须修复或建议）和修复说明。

---

## 反模式识别

审查用户代码时，遇到以下情况立即指出：
- 默认调色板 → 提供语义化调色板
- 四边边框 → 提供只保留左/下轴线的简洁样式
- 图例放在绘图区内 → 提供外置图例/直接标注
- 只用截图导出 → 提供矢量 PDF
- Jet/rainbow colormap → 提供感知均匀的 colormap
- 柱状图没有单个数据点（n < 10）→ 提供 strip/swarm 叠加
- 默认字体 → 提供 Arial/Helvetica

---

## 图型路由

所有图型都通过 `assets/figures/<type>/` 路由。新增图型 = 新增一个包含脚本的目录，无需注册。

## 评测与质量跟踪

```bash
# 完整资产审计 — 脚本、语法、基线合规性
py academic-figure-skill/scripts/eval_runner.py
py academic-figure-skill/scripts/eval_runner.py --type PCA

# 触发准确率基准测试 — 40 条 prompt，F1/precision/recall
py academic-figure-skill/scripts/trigger_benchmark.py
py academic-figure-skill/scripts/trigger_benchmark.py --calibrate

# QA 校验器覆盖率 — 用已知的好/坏脚本测试每项检查
py academic-figure-skill/scripts/qa_coverage.py

# 引用完整性 — directory-map、PANEL_ASPECT、SKILL.md 交叉链接
py academic-figure-skill/scripts/check_references.py
py academic-figure-skill/scripts/check_references.py --json

# E2E 集成 — 自动化 A/B 场景评分
py academic-figure-skill/scripts/e2e_runner.py
py academic-figure-skill/scripts/e2e_runner.py --scenario S1_pca
```

## 跨平台适配器

为 Claude Code 以外的 agent 生成平台专用的适配文件：
```bash
python academic-figure-skill/scripts/generate_adapters.py            # 所有平台
python academic-figure-skill/scripts/generate_adapters.py --target cursor  # 仅 Cursor
```

生成的适配器位于 `install/`：
- `install/cursor/.cursorrules` → 复制到项目根目录，供 Cursor 使用
- `install/copilot/copilot-instructions.md` → 复制到 `.github/`，供 GitHub Copilot 使用
- `install/codex/manifest.yaml` + `instructions.md` → 复制到 `~/.codex/skills/academic-figure-skill/`，供 Codex 使用
- `install/claude-code/README.md` → 已通过 `~/.claude/skills/` 原生支持

---

## 参考资料

### 始终加载

| 文件 | 用途 |
|------|---------|
| `references/figure-contract.md` | 科学论断、证据链、原型、审稿风险 |
| `references/color-palettes.md` | 颜色选择 |
| `references/typography.md` | 字体设置 |
| `references/journal-specs.md` | 尺寸与轴线（spine）设置 |
| `references/export-specs.md` | 格式与分辨率 |
| `references/checklist.md` | 完整 QA 检查清单 |

### 按需加载

| 文件 | 何时加载 |
|------|------|
| `references/journal-intel.md` | 用户指定了目标期刊 |
| `references/common-pitfalls.md` | 代码生成之后 |
| `references/revision-cases.md` | 图型与已知案例匹配 / “这能通过审稿吗” |
| `references/multipanel-layout.md` | 多 panel 图 — 去冗余、hero panel、叙事 |
| `references/directory-map.md` | Step 4 — 把用户用语映射到确切的图目录路径 |
| `references/figure-deconstruction.md` | 构图灵感 |
| `references/matplotlib.md` | Python/matplotlib/seaborn |
| `references/complexheatmap.md` | R 热图 |
| `references/r-rendering.md` | R PNG 输出 — cairo 设备、关闭 showtext、符合规范的尺寸 |

### 生产资产

| 路径 | 何时使用 |
|------|------|
| `assets/figures/<type>/` | Step 4 — 扫描生产脚本 |
| `assets/figures/other/` | 长尾图型回退 |
