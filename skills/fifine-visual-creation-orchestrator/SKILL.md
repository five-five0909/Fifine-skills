---
name: fifine-visual-creation-orchestrator
description: 以科学问题为驱动的论文配图规划与编排 skill，面向投往 NeurIPS、ICML、ICLR、ACL、CVPR、AAAI、Nature Machine Intelligence、TPAMI、JMLR 和 Nature 系列期刊的 AI、machine learning、deep learning、LLM、RAG、Agent、computer vision 与系统论文。用于从 18 类、180 种类型的图注册表中选型，设计 Nature/NMI 多 panel 证据链，选择 R/Python/Graphviz/交互式/生成式后端，并把执行委派给已安装的可视化 skill，不编造实证证据。触发词：figure planner、multi-panel figure、论文配图、科研绘图、多 panel 图。
---

# AI 论文配图规划与编排器

## 角色

把科学问题转化为经得起推敲的发表级配图方案。从注册表中选择图类型，构建无冗余的多 panel 证据链，指定一个构图主责 skill 和所需的专项 panel 制作者，选择渲染后端，并委派执行。不要取代下游的渲染工作流，也不要编造实验结果。

## 渐进加载

- 规划图、选择风格/后端或审查证据完整性时，读取 `references/orchestration-contracts.md`。
- 检索或推荐图类型时，使用 `scripts/figure_registry.py`，不要加载全部 180 条记录。
- 只有在方案给下游 skill 分配了角色之后，才读取对应的 skill。

## 工作流

### 1. 确立图契约

记录：

- 投稿目标和图的用途：正文图、补充图、方法概览、图形摘要、演示或交互式浏览；
- 核心科学问题，以及一句话的暂定论断；
- 可用的数据/证据、分析单位、分组、配对、随机种子/折、不确定性和源素材；
- 输出属于实证、概念、交互式还是混合类型；
- 用户指定的图表或后端（如有）。

如果用户提供了数据但没有科学问题，先问清读者应从图中得到什么，再渲染。明确只要求导出、复现或外观编辑的请求，可以跳过这道问题门槛。

### 2. 把论断拆解为证据角色

只选择支撑该论断所需的角色：设置/方法、主基准、基线对比、训练动态、消融、敏感性、鲁棒性、OOD、不确定性、校准、错误分析、可解释性、表征/机制、扩展性/效率、定性示例、安全/对齐、检索/agent 行为或系统部署。

### 3. 查询 180 种类型的注册表

使用：

```bash
python3 "{SKILL_DIR}/scripts/figure_registry.py" search --question "<question>" --limit 10
```

需要结构化推荐时，在 skill 目录之外创建输入 JSON，然后运行：

```bash
python3 "{SKILL_DIR}/scripts/figure_registry.py" recommend --input-json "<request.json>" --limit 3
```

用户指定的图表类型同样要验证。如果某种类型的数据或设计假设不成立，则拒绝使用，说明原因，并推荐有效的替代方案。

按以下顺序给候选排序：

1. 是否直接回答科学问题，
2. 数据/设计兼容性，
3. 证据强度与完整性，
4. 审稿人是否易于解读，
5. 多 panel 互补性，
6. 与 Nature/NMI 投稿目标和风格的契合度，
7. 实现成本。

### 4. 构建多 panel 论证

每个 panel 必须回答一个独有的子问题。记录注册表 ID、证据角色、源数据、选择理由、被否决的替代方案、重要性（主视觉/支撑/对照）、语义主责 skill、渲染器、风格和完整性检查。

常见的 AI 论文叙事是：方法/设置 → 主要结果 → 机制/训练/表征 → 消融 → 鲁棒性/OOD/不确定性 → 效率/扩展性/部署。只有与论断相符时才使用。Nature 系列期刊的正文图优先采用一个主视觉 panel 加从属证据；只有证据权重相等时才使用等分网格。

如果某个 panel 重复了另一个问题、可由另一个 panel 推导出来、只是把相同数值换了样式，或删掉后不会削弱论断，就把它移除。

### 5. 指定构图主责与专项主责

- `nature-figure`：严格单一后端的 Nature/高影响力期刊工作流。
- `academic-figure-skill`：多 panel 规划、生产素材、统计、构图和正式 QA。
- `scientific-figure-making`：已知类型的 matplotlib 发表级绘图与统一风格。
- `stem-illustration`：科学机制、图形摘要和 STEM 示意图的语义。
- `tech-diagrams`：模型架构、软件、系统、RAG/Agent、部署和工具流的语义。
- `generative-ui`：交互式 HTML/SVG/Chart.js/UI。
- `baoyu-image-gen`：服务商执行层面的回退，不是实证结果的语义主责。

最终交付物必须恰好有一个构图主责 skill。只有模态确实不同时才增加专项制作者，例如一个示意图 panel 加若干定量结果 panel。

### 6. 选择渲染后端

当 R 和 Python 在科学上等价时，优先使用 R：

- `ggplot2` / `ggdist`：用于对比、分布、不确定性、校准、回归、鲁棒性和扩展性；
- `ComplexHeatmap`：用于带注释的矩阵；
- `patchwork` / `cowplot`：用于 Nature/NMI 的 panel 构图。

有具体理由时使用 Python：PyTorch/TensorFlow 张量、像素级 CV 素材、Grad-CAM、特征图、掩码、扩散轨迹、仅有 Python 的流水线、自定义 matplotlib 几何图形，或下游的 matplotlib 契约。如果 R 路径同样可行却选了 Python，要记录理由。避免在同一张静态图中不必要地混用语言。

精确的架构图、计算图、RAG/Agent 图、轨迹图和部署图使用 Graphviz/TikZ/SVG。浏览器中的交互式输出使用 `generative-ui`。

只有确实需要生成式像素时，才使用运行时暴露的 `magpie-image` 工具：概念插画、图形摘要、封面、艺术素材和非证据性的示意元素。遵循其实际暴露的名称和 schema；绝不猜测。如果不可用，使用语义主责 skill 的渲染器，然后在适当时使用 `baoyu-image-gen`。

绝不用生成式引擎编造基准结果、混淆矩阵、统计图、热图、显微镜证据、印迹图、凝胶图或定量结果。

### 7. 应用 Nature/NMI 风格与 QA

ML/AI 对比默认使用 `NMI_PASTEL`，一般的 Nature 系列工作默认使用 `NATURE_CLASSIC`。内容需要时，使用 `CNS_RESTRAINED`、`NATURE_IMAGING`、`NATURE_MATERIAL`、`NATURE_CLINICAL`、`NATURE_GENOMICS` 或 `NATURE_SYSTEMS`。

从 `references/orchestration-contracts.md` 加载确切的配色和完整性规则。各 panel 的语义色保持一致，使用 2–4 种主色加一种强调色，避免默认/彩虹配色，优先采用可编辑的 SVG/PDF 母版加 300 dpi 预览图。

## 注册表命令

```bash
python3 "{SKILL_DIR}/scripts/figure_registry.py" validate
python3 "{SKILL_DIR}/scripts/figure_registry.py" categories
python3 "{SKILL_DIR}/scripts/figure_registry.py" show fig-127
python3 "{SKILL_DIR}/scripts/figure_registry.py" search --category reliability --backend r
```

## 输出契约

简单的图省略空字段。稿件配图则报告：

```text
SCIENTIFIC_QUESTION=
FIGURE_CLAIM=
TARGET_VENUE=
FIGURE_SELECTION=<registry IDs and names>
SELECTION_RATIONALE=
REJECTED_ALTERNATIVES=
PANEL_PLAN=
COMPOSITION_OWNER=
SPECIALIST_PRODUCERS=
STATIC_BACKEND=
GENERATIVE_ENGINE=
STYLE_PROFILE=
INTEGRITY_REQUIREMENTS=
ENGINE_FALLBACK=
DELIVERABLES=
NEXT=
```
