# 选图推荐与多 panel 契约

规划多 panel 图、用 `recommend` 推荐图型，或审查证据是否完整时加载。尺寸、配色、后端和导出见 `figure-standard.md`。

## 用 `recommend` 按数据条件推荐

在 skill 目录之外写请求 JSON（`--input-json -` 表示从 stdin 读取）：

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

| 字段 | 必填 | 说明 |
|---|---|---|
| `scientific_question` | 是 | 非空字符串，中英文均可；排序主要由它决定 |
| `evidence_roles` | 否 | 类别 ID（用 `categories` 命令查看），或 `quantitative_evidence`、`qualitative_evidence`、`mechanism_analysis`、`method_explanation` |
| `available_data` | 否 | 键只能是 `probabilities`、`labels`、`embeddings`、`gradients`、`images`、`timestamps`、`pairing_ids`、`seeds_or_folds` |
| `target_venue` | 否 | 只用于分数相同时决定先后 |

`available_data` 的键有三种状态：`true` 是确认有；`false` 是确认没有，硬性需要它的图会被拒绝，原因在 `rejected_examples`；不写表示不清楚，图会降权并列入 `data_to_confirm`，定稿前逐项确认，不要自行假定。

`optional_data_missing` 是有更好、没有也能画的数据。字段名、键名或类型写错时，脚本会列出可用值并以退出码 2 结束。

其他命令：`categories` 列出 18 个类别；`search --category reliability --backend r` 按条件浏览（此时 `search_score` 为 0，不代表推荐顺序）；过滤条件还有 `--evidence-role`、`--data-feature`、`--route`；`validate` 检查注册表。结果中的 `default_spec_owner` 是 `modules/` 下的模块名。

## 候选排序

1. 能否直接回答用户的问题
2. 与现有数据、实验设计是否匹配
3. 证据是否有力、诚实
4. 审稿人是否容易看懂
5. 在多 panel 叙事中是否互补
6. 实现成本

## 多 panel 契约

整张图写清：一句话论断、原型、主 panel、阅读顺序、最终尺寸和后端。每个 panel 写清：

- 标签和注册表 ID；
- 独有的子问题；
- 数据来源和选这种图的理由；
- 重要性：主视觉、支撑或对照；
- 使用的模块。

常见的 AI 论文顺序是：方法或设置 → 主要结果 → 训练、表征或机制分析 → 消融 → 鲁棒性、OOD、不确定性 → 效率、部署。只取论断真正需要的部分。

出现以下任一情况就删掉这个 panel：与另一个回答同一个问题；能从另一个推导出来；只是同一组数值换了画法；删掉后论断不受影响。

一张图只有一套配色、字体和坐标约定。数据 panel 与结构图 panel 混排时，各自导出 PDF，再用矢量方式合并，不转成位图。

## 证据完整性

对每个数据 panel：

- 每个图形标记都能对应到源数据；
- 保留用户声明的全部运行、种子、折、类别、数据集和方法；
- 写明样本单位、`n`、中心值、区间、检验和多重比较校正；
- 说明缺失或失败的运行，以及如何汇总；
- 区分训练、验证、测试和外部数据集；
- 需要比较的 panel 用可比的坐标范围。

AI 论文专项：

- 基准图说明任务和指标的汇总方式；
- 训练曲线区分原始值和平滑值；
- 消融不声称超出干预本身的因果关系；
- 扩展性图区分实测范围和外推；
- 校准图需要概率和标签；
- OOD 图写明 ID/OOD 数据集和分数方向；
- t-SNE、UMAP 的形状不能证明高维可分；
- 注意力不等于因果解释；
- LLM 评测说明裁判或评分者协议；
- 系统图写明硬件、批大小、并发和延迟条件。

结构图不得编造模块、连接或因果箭头。渲染后逐个核对标签。

## 可选风格

默认是 `ACCESSIBLE`，即 `figure-standard.md` 第 4 节。用户点名要求其他风格时才换，色值在 `modules/nature-figure/references/api.md`：

| 名称 | 用在 |
|---|---|
| `NMI_PASTEL` | 低饱和的方法族对比。色盲下难分辨，必须加直接标签 |
| `NATURE_CLASSIC` | 中性色为主，加一种信号色和一种强调色 |
| `CNS_RESTRAINED` | 2–4 种主色加一种强调色，用标准配色的前几种即可 |
| `NATURE_IMAGING` | 真实成像图：图像区黑底，通道用青、品红、白 |
| `NATURE_MATERIAL`、`NATURE_CLINICAL`、`NATURE_GENOMICS` | 材料、纵向临床、组学 |
| `NATURE_SYSTEMS` | 系统结构图：浅色平涂、清楚的模块边界，无渐变和阴影 |
