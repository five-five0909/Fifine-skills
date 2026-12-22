---
name: tech-diagrams
description: 生成专业技术图，涵盖架构图、C4 模型、网络图、数据流图、时序图、用例图和云厂商风格的可视化图示。触发词：/tech-diagrams、technical diagram、architecture diagram、C4 model、network diagram、data flow、sequence diagram、use case、cloud-style、技术图、架构图、网络图、数据流图、时序图、用例图。
---


# 技术图生成器

通过 Gemini 3.1 Flash 图像生成，产出达到出版质量的技术图。支持多种视觉风格和图类型。

## 环境要求

**认证（任选其一）：**

- **Vertex + ADC（GCP / Cloud Run 推荐）：** `GOOGLE_GENAI_USE_VERTEXAI=1`、`GOOGLE_CLOUD_PROJECT`，可选 `GOOGLE_CLOUD_LOCATION`。使用 Application Default Credentials，无需 API key。
- **API key（本地 / AI Studio）：** `GEMINI_API_KEY`（https://aistudio.google.com/apikey）

- 正式出图模型：`gemini-3.1-flash-image-preview`（快速草稿可回退到 `gemini-2.5-flash-image`）
- 快速草案模型：`gemini-3.1-flash-lite-image`，1K 分辨率。使用时先读 `references/flash-lite-rough-options.md`，并遵守其中关于方案组、文本预算、manifest 和 QA 的规则。
- 用 `scripts/generate.py`（或委托给它的 `generate.sh`）生成图像

## 图标库（Icon Library）

本 skill 在 `icons/` 中维护一套经过核实的品牌图标库，确保各图之间视觉一致。

**结构：**
- `icons/registry.json` — 清单，把系统/服务名称（及别名）映射到图标 PNG 文件
- `icons/*.png` — 256x256 透明 PNG 图标

**工作方式：**
- 构建请求时，`scripts/build-request.py` 扫描 prompt，查找与注册表匹配的系统名称
- 匹配到的图标会自动作为内联图像部分嵌入 Gemini 请求
- prompt 末尾会自动追加说明，要求 Gemini 忠实使用所提供的图标
- 这样多次重新生成时 logo 保持一致，不会每次都臆造出不同的样子

**按云厂商过滤（重要）：**
- 使用 `--provider gcp`（或 `azure`、`aws`）把图标匹配限制在单一云厂商
- 这可以防止跨厂商污染（例如把 Azure Security 图标注入 GCP 图）
- 图标按文件路径中的厂商前缀组织：`gcp/`、`azure/`、`aws/`、`material/`
- 无论厂商过滤器如何设置，Material Design 图标始终作为通用回退包含在内

**每张卡片都必须有图标。** 如果某服务没有对应云厂商的专用图标：
1. 检查 `icons/google/material/` 中是否有匹配的 Material Design 图标（单色，GCP 用 #4285F4 蓝）
2. 如果没有，从 [fonts.google.com/icons](https://fonts.google.com/icons) 下载与风格颜色匹配的 Material Design 图标
3. 保存到 `icons/google/material/` 并注册——Material Design 图标适用于所有厂商

**添加新图标：**
1. 找到或下载干净的图标 PNG（图标尺寸、无文字标识、透明背景、约 256x256）
2. 保存到相应的厂商目录：`icons/gcp/`、`icons/azure/`、`icons/aws/` 或 `icons/material/`
3. 在 `icons/registry.json` 中添加条目，包含 name、aliases、file 和 description
4. 此后任何提到该系统的图都会自动注入该图标

## 工作流

### 1. 确定图类型和风格

询问用户，或从上下文推断：

**图类型：**
- **C1 System Context（系统上下文图）** — 系统 + 外部参与者/系统
- **C2 Container（容器图）** — 按关注点分组的内部可部署单元
- **C3 Component（组件图）** — 单个容器的内部结构
- **Network & Security（网络与安全图）** — 访问路径、信任边界、私有端点
- **Data Flow（数据流图）** — 带编号步骤的端到端请求生命周期
- **Sequence（时序图）** — 组件之间的时间编排（带编号的交互）
- **Use Case Map（用例图）** — 展示范围覆盖情况的功能/能力矩阵
- **Comparison / Split-Screen（对比图 / 分屏图）** — 并排展示前/后、当前/未来或方案 A 与方案 B
- **Roadmap / Milestone Timeline（路线图 / 里程碑时间线）** — 分阶段交付历程 / 上线计划，带随时间推进的里程碑
- **Layered Ecosystem Map（分层生态图）** — 产品在技术栈中的定位（水平分层）
- **Cyclical / Measurement Loop（循环 / 度量闭环图）** — 持续的流程循环（DevOps、FinOps、tokconomics）
- **Decision Tree / Flowchart（决策树 / 流程图）** — 由问题驱动选择，导向推荐结果
- **Deployment Topology（部署拓扑图）** — 软件运行在哪些基础设施上（嵌套包含）
- **Concentric Rings / Containment（同心环 / 包含图）** — 分层防护、爆炸半径或抽象环
- **Threat Model / Attack Surface（威胁模型 / 攻击面图）** — 攻击向量、威胁类别和缓解措施

先读 `references/best-practices.md`（跨类型共享规则——标签、范围、诚实/来源，以及可复用的原语）和 `references/diagram-types.md`（所有类型的概要），再加载具体类型的深度参考：
- `references/best-practices.md` — 跨类型规则 + 指向 `styles/google-cloud.md` 中共享视觉原语（Shared Visual Primitives）的指引
- `references/c1-system-context.md` — 完整的 C1 规则、边界判定、标签、反模式
- `references/c2-container.md` — 完整的 C2 规则、容器定义、归属边界、协议标签
- `references/c3-component.md` — 完整的 C3 规则、组件粒度、agent 专用模式、布局检查清单
- `references/sequence.md` — 完整的时序图规则、agent 委派约定、密度上限、反模式
- `references/data-flow.md` — 完整的数据流规则、AI/ML 模式、DFD 层级、转换约定
- `references/network.md` — 完整的网络与安全规则、泳道、信任边界、私有端点、hub-and-spoke、各云专用模式
- `references/comparison.md` — 分屏约定、共享结构原则、变更标记
- `references/roadmap.md` — 路线图 / 里程碑时间线：阶段色带、里程碑与当前位置标记、泳道
- `references/layered-ecosystem.md` — 层数指引、归属着色、横切侧栏
- `references/cyclical-loop.md` — 环形布局规则、中心元素模式、tokconomics 细节
- `references/decision-tree.md` — ISO 5807 形状、临床算法约定、汇聚
- `references/flash-lite-rough-options.md` — 1K 草案方案组：三种真正不同的构图、稳定 ID、manifest 和评审规则
- `references/deployment-topology.md` — GCP 资源层级、C4 部署约定、扩缩容
- `references/concentric-rings.md` — 纵深防御、agent 隔离、环形与矩形的取舍
- `references/threat-model.md` — OWASP Agentic Top 10、STRIDE、MAESTRO、攻击树、bow-tie

**风格：** 从 `styles/` 读取相应的风格文件：
- `styles/google-cloud.md` — Google Cloud Architecture 视觉设计系统（默认）
- 可以添加更多风格（azure.md、aws.md、minimal.md 等）

### 2. 收集内容

阅读相关源文件（架构文档、设计文档、代码），提取：
- 组件名称——使用真实的资源名，不用泛称
- 关系和数据流
- 外部系统和集成
- 网络拓扑细节（如适用）

### 3. 评估密度

撰写 prompt 之前，先清点元素数量。执行以下硬性上限：
- C1：最多 6 个外部系统
- C2：每张图最多 8 个容器——超过则拆分
- C3：每张图 5-15 个组件（最佳区间），最多 20 个
- Network：最多 3 条泳道
- Data Flow：最多 8 个编号步骤
- Sequence：6–9 个参与者（最佳为 7 ± 2），最多 15–20 条消息

如果超限，按关注点拆分，生成标题清晰的独立图（例如 "C2a — Compute & Data Flow"、"C2b — Security & Identity"）。

### 4. 撰写 prompt

依次拼接以下各层来构建 prompt：

```
[Style Design System Block]  ← 来自 styles/*.md
+
[Diagram Type Instructions]  ← 来自 references/diagram-types.md
+
[Content Specifics]          ← 来自第 2 步的分析
```

**关键规则：**
- **prompt 正文用英文撰写**——`references/` 中的中文说明供你阅读，写入 prompt 时转成英文，与英文的风格系统块保持一致。图上要显示的文字按用户要求的语言书写。
- **绝不向 Gemini 传入外部参考布局图/示意图图像。** 模型会过于照搬布局。所有风格规则都必须以文本形式编码。（小的品牌图标**可以**传——见上文“图标库（Icon Library）”。）
- 为同一基础布局创建变体视图（例如路径高亮视图）时，**应当传入你自己此前生成的图**。这能确保整组图中卡片的位置、尺寸、图标和标签在像素级保持一致。见下文“多视图图组（Multi-View Diagram Sets）”。
- **始终使用图标库**——在 `icons/registry.json` 中查找匹配的系统，并通过 `build-request.py` 嵌入图标。
- **始终在 prompt 中包含 ASCII 布局图**，用来锚定空间位置。为行/列加标签，并说明哪个元素放在哪里。与纯文字的位置描述相比，这会大幅提升布局准确度。
- **绝不使用泛称**——使用项目中的真实资源名。
- **绝不在图上写具体个人的姓名**——使用团队/组织角色。
- **始终在底部包含图例（LEGEND）**，且只列出实际用到的类别。
- **始终指定 16:9 宽高比**，保持一致。

### 5. 生成

把 prompt 文本写入文件，然后用 `build-request.py` 自动注入匹配的图标并创建 Gemini 请求 JSON：

```bash
# 第 1 步：把 prompt 文本写入临时文件
cat > /tmp/diagram-prompt.txt << 'PROMPT'
... your full prompt text here ...
PROMPT

# 第 2 步：构建自动注入图标的请求 JSON（使用 --provider 避免跨云污染）
python3 scripts/build-request.py /tmp/diagram-prompt.txt /tmp/diagram-request.json --provider gcp

# 第 3 步：生成图像
scripts/generate.sh /tmp/diagram-request.json /path/to/output.png

# Flash Lite 草案（1K；显式传入模型）
scripts/generate.sh /tmp/diagram-request.json /path/to/output.png gemini-3.1-flash-lite-image
```

`build-request.py` 脚本：
- 扫描 prompt，查找与 `icons/registry.json` 匹配的系统名称
- 把匹配的图标 PNG 作为内联图像部分嵌入
- 如果 prompt 中还没有图标使用说明，则自动追加
- 支持用 `--icons name1 name2` 显式选择图标
- 支持 `--aspect-ratio`（默认：16:9）

对于没有已注册图标的简单图，仍可内联构建请求：

```python
import json

request = {
    "contents": [{"parts": [{"text": FULL_PROMPT}]}],
    "generationConfig": {
        "responseModalities": ["TEXT", "IMAGE"],
        "imageConfig": {"aspectRatio": "16:9"}
    }
}

with open("/tmp/diagram-request.json", "w") as f:
    json.dump(request, f)
```

### 6. 验证并迭代

生成之后：
1. 用 Read 工具读取 PNG，进行视觉验证
2. 检查：所有标签是否清晰可读？所有元素是否齐全？连接线是否正交？有无重复？
3. 如果发现问题，**调整 prompt 文本并重新生成**——**不要**把有缺陷的图像作为参考传回

**常见修复：**
- **文字乱码**：简化标签，减少总文本量，写出缩写的全称
- **过于拥挤**：拆成多张图，减少元素数量
- **布局错误**：更明确地写出空间位置（TOP、CENTER、LEFT、BOTTOM-RIGHT）
- **出现斜线**：再次强调 "ORTHOGONAL ONLY" 和 "NO diagonals NO curves"
- **图标缺失**：明确描述图标形状（GKE 用六边形，数据库用圆柱体，等等）

### 7. 输出

用描述性文件名保存生成的图：
- 使用格式：`{document-prefix}-{diagram-type}-{subject}.png`
- 示例：`aip-sdd-c1-system-context.png`、`aip-sdd-data-flow.png`
- 除非用户另有指定，否则把图放在源文档旁边

## 多视图图组（Multi-View Diagram Sets）

当一张图需要展示多条流程或路径时（例如带有备选路由路径的 C3），应从同一基础布局生成**一组视图**，而不是把所有内容塞进一张杂乱的图。

**模式（受 Google Cloud RAG 参考架构启发）：**

1. **先生成 Overview（总览图）。** 这是基础图，以全彩展示所有组件并带关系标签，但**不含**编号流程步骤。获得认可后再继续。

2. **生成路径高亮视图**：把已认可的总览 PNG 作为 `--base-image` 传给 `build-request.py`。写一个**简短、只含增量的 prompt**——**不要**重复完整的风格系统，而是把 prompt 表述为对参考图的修改：
   - "Reproduce this diagram EXACTLY. The ONLY changes are:"
   - 列出要 REMOVE（移除）的箭头（非活动路径）
   - 列出要 ADD（添加）的编号箭头（活动路径，含圆圈编号、标签和走线）
   - 列出要 KEEP（保持）不变的箭头（共享基础设施）
   - 如适用，指定置灰的卡片
   - 更改副标题
   - 明确写出 "Do NOT move any cards. Do NOT change any labels."

3. **每个视图只高亮一条流程路径。** 非活动元素仍可见但淡化，既提供空间上下文，又不争夺视觉注意力。prompt 越短、越精准，Gemini 对基础布局的还原就越忠实。

**工作流：**
```bash
# 第 1 步：生成总览图并获得认可
scripts/generate.sh overview-request.json overview.png

# 第 2 步：构建以总览图为参考的路径视图请求
python3 scripts/build-request.py path-prompt.txt path-request.json --base-image overview.png
```

**置灰技法：**
- 活动卡片：全彩、深色文字、彩色图标
- 非活动卡片：#F8F9FA 背景，#DADCE0 文字和图标，无箭头
- 各区域在所有视图中保持全彩
- LiteLLM/共享基础设施色带在所有视图中保持活动状态

**命名约定：**
- `{prefix}-c3-{subject}-overview.png`
- `{prefix}-c3-{subject}-{path-name}.png`

## 编号流程步骤（Google Cloud 模式）

在图中展示某条特定流程路径时，使用 Google Cloud Architecture Center 的约定：

- **蓝色实心圆**（#4285F4，约 20-24px），内含白色数字
- 圆圈放在它所描述的箭头**之上或紧邻处**
- 箭头旁放**简短的动作标签**（2-4 个词）——协议细节放到下方图例
- 编号只遵循该路径的**时间顺序**
- **只为主流程编号**——共享基础设施连接（如 LLM 代理 → AI 端点）不编号
- **返回/响应箭头**有自己的编号，并平行走在去程箭头下方
- 当图中存在**分支路径**（非顺序）时，**不要**使用单一编号序列——改用独立的路径高亮视图

用**堆叠卡片**表示多实例：
- 当某服务有多个实例（例如 7 个 bot API）时，在正面卡片后方显示 2-3 张略微错位的白色卡片
- 只有正面卡片有图标 + 文字；后方卡片是带灰色边框的空白白色矩形
- 错位量约为向右、向下 4-6px

## 反模式

- **绝不传入外部参考布局图/示意图图像**——Gemini 会过于照搬布局。`icons/` 中的小品牌图标**可以**传。创建变体视图时，你自己此前生成的图**可以**传（见“多视图图组（Multi-View Diagram Sets）”）。
- **绝不让 Gemini 臆造 logo**——如果某系统在注册表中有图标，务必嵌入。遇到新系统时，把新图标加入注册表。
- **绝不在一张图里塞入超过 8 个元素**——按关注点拆分
- **绝不使用泛称**——使用项目中的真实资源名
- **绝不对未定的拓扑下定论**——添加 "illustrative — TBD" 标注
- **绝不混用风格**——每个图组只用一种风格
- **绝不省略图例**——始终在底部包含一个
