---
name: fifine-visual-creation-orchestrator
description: 画图、改图、审图、导出图的统一入口，用于论文、报告和 PPT 里的静态图。包括数据图（柱状图、折线图、散点图、箱线图、热图、ROC、Recall@k、消融、校准曲线等）、多 panel 主图、机制图、机理图、方法框架图、技术路线图、系统架构图、流程图、时序图。只要用户要给实验数据配图、说“画个图放论文里”、要讲清方法为什么有效、规划 Figure 1、改绘图脚本的字号或配色，或要投 Nature、NMI、NeurIPS、CVPR 等，就用它，即使没说用哪种图。用 ggplot2、ComplexHeatmap、matplotlib、Graphviz 和 CAD（ezdxf）产出可编辑矢量图，可导出 DXF，不用 AI 生图。不适用于浏览器交互图表、仪表盘、照片级或手绘式插画、图形摘要插画和数据清洗。触发词：/fifine-visual-creation-orchestrator、论文配图、科研绘图、画图、作图、柱状图、热图、机制图、机理图、方法框架图、方法总览图、技术路线图、CAD 画图、架构图、流程图、多 panel 图、投稿图、paper figure、scientific figure、mechanism figure、method overview、architecture diagram、plot、chart、matplotlib、ggplot2。
---

# 绘图总入口

把用户的问题变成一张站得住脚、可以直接用的图。所有绘图能力都在本 skill 内，不依赖其他 skill。`{SKILL_DIR}` 指本文件所在目录。

## 先分流

| 请求 | 做法 |
|---|---|
| 只改外观（字号、颜色、尺寸） | 直接改用户的脚本，只动要求的部分，数值按 `references/figure-standard.md`。导出格式等不合要求的地方指出来，不擅自改 |
| 给了数据，没说想说明什么 | 先问一个问题：读者应从图里看出什么。有 2–3 个从数据列推得出的选项就列出来 |
| 指定的图数据不支持 | 不画。说明缺什么，给出现有数据能支持的替代图 |
| 单张图 | 走下面的流程，方案一两句话带过 |
| 多 panel 主图、整篇论文配图 | 走完整流程，先给方案 |
| 机制图、机理图、方法框架图、技术路线图 | 派给 `modules/cad-mechanism-figure/MODULE.md`，用 CAD 图元画，不用 AI 生图 |
| 照片级或手绘式插画、图形摘要插画、网页交互图表、仪表盘 | 不属于本 skill，直接说明；不要用本 skill 的工具硬做 |

## 流程

### 1. 定目标

弄清投到哪里（论文、幻灯片、报告）、一句话结论、有哪些数据、`n` 和误差的含义。能从文件里读到的不要问。

### 2. 选图

已经明确要什么图时直接核对数据条件。拿不准时查注册表（180 种图），不要整份加载：

```bash
python3 "{SKILL_DIR}/scripts/figure_registry.py" search --question "<用户的问题>" --limit 5
python3 "{SKILL_DIR}/scripts/figure_registry.py" show fig-127
```

需要按数据条件推荐时用 `recommend`，写法见 `references/orchestration-contracts.md`。注册表只做初筛：看 `avoid_when` 和数据要求，最后按“能否直接回答问题”决定。返回 `no_match` 时换更具体的词，不要硬选。

多 panel 时，每个 panel 回答一个不同的问题。遮住它不影响结论，就删掉它。

### 3. 选模块

读 `references/figure-standard.md` 定尺寸、字号、配色和后端，再读**一个**最合适的模块。只有图里确实同时有数据图和结构图时才读两个：

| 模块 | 用在 |
|---|---|
| `modules/nature-figure/MODULE.md` | 默认。论文数据图和多 panel 图 |
| `modules/academic-figure-skill/MODULE.md` | 需要现成脚本作视觉参考的专门图型：桑基、Mantel、山脊、雷达、配对箱线、扇形混淆矩阵、标记基因点图、3D 热图等 |
| `modules/scientific-figure-making/MODULE.md` | 幻灯片、海报、报告里的大字号 matplotlib 图 |
| `modules/cad-mechanism-figure/MODULE.md` | 讲方法为什么有效、怎样起作用的图：机制图、机理图、方法框架图、方法总览图、技术路线图；要在 CAD 里继续改的 DXF 图 |
| `modules/tech-diagrams/MODULE.md` | 只需节点加箭头的图：系统架构图、逐层网络结构、普通流程图、时序图、数据流图、C4、部署图 |

拿不准时先问：只画方框和箭头，读者能不能明白用户要讲的事？

- 能明白，用 `tech-diagrams`：改起来省事，例如 RAG 流程、智能体调用流程、U-Net 的层级和通道数。
- 不能，必须画出曲线、分布、矩阵、权重或前后对比才讲得清，用 `cad-mechanism-figure`：例如跳跃连接为什么能找回边缘、阈值怎样随误差调整。
- 用户明确说机理图、机制图、方法框架图、方法总览图或技术路线图时，一律用 `cad-mechanism-figure`。

模块与 `figure-standard.md` 冲突时，以 `figure-standard.md` 为准；机理图是写明的例外，见该文件第 8 节。

### 4. 画

从 `figure-standard.md` 的代码基线开始写脚本，数据从文件读，不手抄数值。绝不编造、补齐或抽样数据，绝不用图像生成模型画数据图或给论文用的结构图。

### 5. 检查

```bash
python3 "{SKILL_DIR}/scripts/check_export.py" <图>.pdf <图>.svg --width <毫米>
```

机理图改用 `modules/cad-mechanism-figure/code/check_fig.py`。

打开 PNG 看重叠、截断和遮挡，再把图上的关键数值与源数据核对。有问题就改完重画，不带着已知问题交付。投稿前的完整清单见 `modules/nature-figure/references/qa-contract.md`。

## 交付

给出：图文件（PDF、SVG、PNG；机理图为 PDF、DXF、PNG）、绘图脚本、一句话说明图证明了什么、图注需要的 `n`、误差含义和检验方法。没验证的、需要用户确认的单独列出。

只要方案时，按这个格式：结论、每个 panel（问题、图型、所需数据、模块）、尺寸与后端、放弃了哪些图和原因、还缺什么。
