# tech-diagrams

使用 Gemini 图像生成，产出达到出版质量的技术图。适用于 Claude Code、Cursor、Copilot、Windsurf、Continue、Aider、Roo Code，以及任何支持 Agent Skills 的工具。

## 功能

接收对系统的自然语言描述，产出精致、可直接用于发表的 PNG 图。本 skill 会阅读你的代码库和架构文档，选择合适的图类型和视觉风格，撰写带有空间布局说明的详细 prompt，从包含 536 个图标的库中自动注入匹配的品牌图标，并通过 Gemini 原生图像生成能力出图。

## 支持的图类型

- **C1 System Context（系统上下文图）** — 系统 + 外部参与者/系统
- **C2 Container（容器图）** — 按关注点分组的内部可部署单元
- **C3 Component（组件图）** — 单个容器的内部结构
- **Network & Security（网络与安全图）** — 访问路径、信任边界、私有端点
- **Data Flow（数据流图）** — 带编号步骤的端到端请求生命周期
- **Sequence（时序图）** — 组件之间的时间编排
- **Use Case Map（用例图）** — 功能/能力矩阵
- **Comparison / Split-Screen（对比图 / 分屏图）** — 前/后、当前/未来、方案 A 与方案 B
- **Layered Ecosystem Map（分层生态图）** — 产品在技术栈中的定位
- **Cyclical / Measurement Loop（循环 / 度量闭环图）** — 持续的流程循环（DevOps、FinOps）
- **Decision Tree / Flowchart（决策树 / 流程图）** — 由问题驱动的选择流程
- **Deployment Topology（部署拓扑图）** — 软件运行在哪些基础设施上
- **Concentric Rings / Containment（同心环 / 包含图）** — 分层防护或抽象环
- **Threat Model / Attack Surface（威胁模型 / 攻击面图）** — 攻击向量和缓解措施

## 前置条件

| 要求 | 说明 |
|-------------|---------|
| **ADC / Vertex**（推荐） | `GOOGLE_GENAI_USE_VERTEXAI=1`、`GOOGLE_CLOUD_PROJECT` — 在 GCP 上无需 API key |
| **或** `GEMINI_API_KEY` | 通过 [AI Studio](https://aistudio.google.com/apikey) 进行本地开发 |
| `python3` | `scripts/build-request.py`、`scripts/generate.py` |

## 安装

### Claude Code

克隆到你的 skills 目录：

```bash
git clone https://github.com/smwitkowski/tech-diagrams.git ~/.claude/skills/tech-diagrams
```

本 skill 通过 `SKILL.md` 自动注册，并显示为 `/tech-diagrams`。

### Cursor

把仓库克隆到你的项目中（或作为 submodule），之后 `.cursor/rules/tech-diagrams.mdc` 适配器会在相关时自动加载。

```bash
git clone https://github.com/smwitkowski/tech-diagrams.git .cursor/tech-diagrams
```

也可以把 `.cursor/rules/tech-diagrams.mdc` 复制到你项目的 `.cursor/rules/` 目录，并调整路径。

### GitHub Copilot

处理与图相关的文件时，`.github/instructions/tech-diagrams.instructions.md` 文件会激活。克隆仓库并复制该说明文件：

```bash
cp tech-diagrams/.github/instructions/tech-diagrams.instructions.md your-project/.github/instructions/
```

### Windsurf

`.windsurf/rules/tech-diagrams.md` 适配器由模型判断是否激活。克隆并复制：

```bash
cp tech-diagrams/.windsurf/rules/tech-diagrams.md your-project/.windsurf/rules/
```

### Continue.dev

把 prompt 文件复制到你的 Continue 配置中：

```bash
cp tech-diagrams/.continue/prompts/tech-diagrams.md ~/.continue/prompts/
```

然后在 Continue 中用 `@tech-diagrams` 调用。

### Aider

添加到你的 `.aider.conf.yml`：

```yaml
read: path/to/tech-diagrams/SKILL.md
```

### Roo Code / 通用 Agent Skills

任何会读取仓库根目录下 `SKILL.md` 或 `AGENTS.md` 的工具都会自动识别本 skill。克隆仓库，并让你的工具指向它即可。

## 示例

所有示例均由 `gemini-3.1-flash-image-preview` 生成。每个 prompt 位于 `examples/` 中对应的 `.prompt.txt` 文件。

### 网络与安全 — GCP 企业级 Landing Zone

Hub-and-spoke VPC 架构，包含 Cloud Armor、IAP、VPN，以及跨三个信任区的工作负载 VPC。

![网络与安全图](examples/network-security-gcp.png)

### 对比 — 单体到微服务迁移

分屏展示本地部署的 Java/Oracle 单体，与使用 Cloud SQL 和 Pub/Sub 的 GCP Cloud Run 微服务。

![对比图](examples/comparison-migration.png)

### 分层生态 — AI/ML 平台技术栈

从基础设施到应用的五层技术栈，包含 Vertex AI、BigQuery、GKE，以及横切的安全/可观测性侧栏。

![分层生态图](examples/layered-ecosystem-aiml.png)

## 用法

让你的 AI 编程助手创建一张图：

> "Create a C2 container diagram of our payment processing system"（为我们的支付处理系统创建一张 C2 容器图）

本 skill 会：
1. 阅读你的代码库，提取组件名称和关系
2. 选择合适的图类型和视觉风格
3. 撰写带有 ASCII 布局和空间说明的详细 prompt
4. 从包含 536 个图标的库中自动注入匹配的品牌图标
5. 通过 Gemini 生成达到出版质量的 PNG

输出保存在源文档旁边，使用描述性文件名，例如 `payment-c2-container.png`。

## 图标库

`icons/` 目录包含 536 个经过核实的品牌图标，涵盖四个提供方：

| 提供方 | 目录 | 示例 |
|----------|-----------|----------|
| Google Cloud | `icons/gcp/` | Cloud Run、BigQuery、Pub/Sub |
| Azure | `icons/azure/` | App Service、Cosmos DB、Event Hub |
| AWS | `icons/aws/` | Lambda、DynamoDB、SQS |
| Material Design | `icons/google/material/` | 通用回退（数据库、API、用户） |

`scripts/build-request.py` 会自动匹配图标并注入 Gemini 请求，确保所有生成的图中品牌 logo 一致。

## Gemini Enterprise 远程 agent（内部）

**Gemini Enterprise** A2A 远程 agent 的托管部分（Cloud Run、Terraform、CI）位于私有的 **66degrees** 仓库，不在这个公开的 skill 目录树中：

**[github.com/66degrees/tech-diagrams-agent](https://github.com/66degrees/tech-diagrams-agent)**（仅限 66degrees 工程师）。

本公开仓库仍是 **skill + 图标库**，由该 agent 以固定的 git ref 引用。

## 许可证

[MIT](LICENSE)
