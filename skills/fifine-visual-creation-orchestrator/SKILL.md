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

按问题检索。问题可以用中文、英文或中英混合，直接写图名、别名或要回答的问题都行：

```bash
python3 "{SKILL_DIR}/scripts/figure_registry.py" search --question "<question>" --limit 10
```

结果在 `results` 中，按 `search_score` 降序，`matched_terms` 是命中的词。没有命中时返回 `"status": "no_match"`：换更具体的词，或用 `categories` 找到类别后按 `--category` 浏览，不要硬选一个图。

需要结合数据条件的结构化推荐时，在 skill 目录之外创建请求 JSON：

```json
{
  "scientific_question": "我们的模型在哪些类别上容易混淆？",
  "evidence_roles": ["classification"],
  "available_data": {"labels": true, "probabilities": true, "embeddings": false},
  "target_venue": "NeurIPS"
}
```

```bash
python3 "{SKILL_DIR}/scripts/figure_registry.py" recommend --input-json "<request.json>" --limit 3
```

`--input-json -` 表示从 stdin 读取。

| 字段 | 必填 | 说明 |
|---|---|---|
| `scientific_question` | 是 | 非空字符串，中英文均可；排序主要由它决定 |
| `evidence_roles` | 否 | 字符串数组，取值为类别 ID（见 `categories`）或 `quantitative_evidence`、`qualitative_evidence`、`mechanism_analysis`、`method_explanation` |
| `available_data` | 否 | 对象，键只能是 `probabilities`、`labels`、`embeddings`、`gradients`、`images`、`timestamps`、`pairing_ids`、`seeds_or_folds` |
| `target_venue` | 否 | 字符串，只用于分数相同时按风格决定先后 |

`available_data` 的每个键有三种状态：

- `true`：确认有。
- `false`：确认没有。硬性要求该数据的图会被拒绝，原因见 `rejected_examples`。
- 不写：还不清楚。图不会被拒绝，但会降权，并把该项列入 `data_to_confirm`；定稿前逐项向用户确认，不要自行假定为 `true` 或 `false`。

`optional_data_missing` 列出有更好、没有也能画的数据，只作提示。问题和证据角色都没有命中时返回 `no_match`，不会凑数；`note` 提示仅按证据角色命中时，先核对是否切题。字段名、键名或类型写错会报错并列出可用值，退出码为 2。

用户指定的图表类型同样要验证。如果某种类型的数据或设计假设不成立，则拒绝使用，说明原因，并推荐有效的替代方案。脚本只按相关度和数据条件初筛，最终选择按 `references/orchestration-contracts.md` 的“候选排序”决定，其中首要标准是能否直接回答科学问题；同时核对候选的 `avoid_when`。

### 4. 构建多 panel 论证

每个 panel 必须回答一个独有的子问题；重复的、可推导的、只换样式的或删掉也不削弱论断的 panel 一律移除。叙事顺序、主视觉与从属证据的安排、每个 panel 要记录的字段，按契约的“多 panel 契约”执行。

### 5. 指定构图主责与专项主责

最终交付物必须恰好有一个构图主责 skill；只有模态确实不同时才增加专项制作者。各 skill 的分工见契约的“下游主责归属”。

### 6. 选择渲染后端

- 静态定量图：R 和 Python 在科学上等价时优先使用 R；选 Python 要有具体理由并记录，不要在同一张静态图中不必要地混用语言。
- 精确的架构图、流程图和系统图使用 Graphviz/TikZ/SVG；浏览器交互式输出使用 `generative-ui`。
- 只有确实需要生成式像素时才使用运行时暴露的 `magpie-image`，不猜测其名称或 schema。绝不用生成式引擎生成或编造任何实证或定量结果。

具体的库选择、Python 适用场景和生成式引擎的回退顺序，见契约的“后端策略”和“生成式引擎策略”。

### 7. 应用 Nature/NMI 风格与 QA

ML/AI 对比默认使用 `NMI_PASTEL`，一般的 Nature 系列工作默认使用 `NATURE_CLASSIC`；内容需要时改用契约中的其他风格配置。配色、全局视觉规则、证据完整性检查和导出格式都以契约为准，渲染后逐项核对。

## 注册表命令

```bash
python3 "{SKILL_DIR}/scripts/figure_registry.py" validate
python3 "{SKILL_DIR}/scripts/figure_registry.py" categories
python3 "{SKILL_DIR}/scripts/figure_registry.py" show fig-127
python3 "{SKILL_DIR}/scripts/figure_registry.py" search --category reliability --backend r
```

不带 `--question` 时只按过滤条件列出，`search_score` 为 0，不代表推荐顺序。过滤条件还有 `--evidence-role`、`--data-feature`、`--route`。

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
