# Fifine Skills

一套可复用的 AI agent skill，适用于 Claude Code、Codex 及其他支持 Agent Skills 格式的工具。

## 安装

根据你的 `ccswitch` 版本，用以下任一方式从 GitHub 安装：

```bash
ccswitch add five-five0909/Fifine-skills
```

或：

```bash
ccswitch add https://github.com/five-five0909/Fifine-skills.git
```

使用 `skills` CLI：

```bash
npx skills add five-five0909/Fifine-skills
```

也可以通过 npm 安装：

```bash
npm install github:five-five0909/Fifine-skills
```

## Agent 工具

源码仓库把 agent 工具放在 `agent_tool/` 下，与可发布的 skill 分开。CodeBuddy Code 的工具在 `agent_tool/cbc/`，包含状态栏脚本和 [watchdog 插件源码与使用说明](agent_tool/cbc/codebuddy-watchdog/README.md)。修改 watchdog 源码副本不会自动更新已安装的插件，安装、配置或移除之前请先看它的说明。

这些工具只存在于源码仓库：既不在 npm 包的 `files` 白名单里，也不会由 postinstall 分发。

## 环境变量

部分 skill 从本地明文 env 文件读取凭据，不从仓库或 agent 配置读取。使用共享加载器的 skill 按以下顺序查找，先找到的生效：

1. `FIFINE_SKILLS_ENV` 指向的文件（可选覆盖）。
2. `~/.config/fifine-skills/secrets.env`（所有 Fifine skill 共用）。
3. `~/.config/fifine-skills/<skill-name>.env`（单个 skill 专用）。

已有的进程环境变量始终优先，加载器不会覆盖已设置的变量（`skills/fifine-trans-criptase/lib/shared/config.mjs`）。每条 skill 命令启动时读取这些值，所以修改 env 文件后，新命令会直接用上新值。

有几个 skill 只在使用在线 API 功能时才需要凭据或外部服务配置，例如：

- `fifine-trans-criptase`：语义/混合检索会话与代码所需的 embedding 端点、密钥和模型。
- `fifine-paddleocr-vl`：OCR 解析所需的 AI Studio token。
- `baoyu-image-gen`、`stem-illustration`、`tech-diagrams`：对应图像服务的 API 密钥或云凭据。

把 [`examples/fifine-skills-secrets.env.example`](examples/fifine-skills-secrets.env.example) 复制到 `~/.config/fifine-skills/secrets.env`，填入所用 skill 需要的真实值，并把文件权限保持为 `600`。该文件有意放在仓库之外：**绝不要在这里提交真实的密钥或 token**。`fifine-trans-criptase` 另有一份 [`docs/environment.md`](skills/fifine-trans-criptase/docs/environment.md)，列出完整的变量、优先级规则、已核实的服务信息和代理设置。

## Skill 总览

原创的 Fifine skill 大多使用 `fifine-<原名>` 命名。部分引入的 skill 保留上游名称；写作类引入使用独立的、与宿主无关的适配器名称，原始指令以 `INSTRUCTIONS.md` 的形式保留在 `references/upstream/` 下，不单独注册为嵌套 skill。pstack 系列是中文本地化版，统一使用 `pstack-` 前缀。

完整的本地扫描索引见 [`skills.json`](skills.json)，其中包含仅限本地使用的条目。它不是公开安装白名单，白名单是 [`scripts/publishable-skills.json`](scripts/publishable-skills.json)。

### 文献与写作

- `fifine-live-humanizer`、`fifine-paper-weaver`、`fifine-pdf-ref-classify`、`fifine-paper-idea-hook-forge` 等覆盖中文创作、论文阅读、文献整理和 hook 提取。
- `fifine-media-to-txt` 把本地音视频转成文稿。
- `fifine-translation-multiple-kanban` 处理单文件或多文件的结构化翻译，支持可恢复的 JobID 分块和可选的 HTML/Markdown 输出。
- `fifine-english-research-write` 用短语库、章节模板和句式基线支持英文科技写作与 IMRaD 润色。
- `fifine-science-research-writing-skills` 是范围更广的 STEMM 论文写作助手，覆盖起草、修订、审阅和分章节指导。

### 运行时、记忆与文件

- `fifine-adaptive-runtime-orchestrator` 探测真实的执行环境，自动选择执行器和 shell，用自适应轮询等待长时间的构建、训练和远程任务，并能按“先测量”的方法做性能诊断与优化，不为利用率而追求利用率。
- `fifine-session-memory-curator` 把长期有效的偏好、纠正、踩坑和经验保存在可审计的账本里，只把有依据、可修订的规则提升为全局 agent 指令。
- `fifine-file-naming-organizer` 应用【状态标签】+YYYYMMDD+核心信息+版本号的命名公式：为新文件提议规范名称，只读体检现有文件夹，并在确认后执行重命名/移动计划，含定稿锁定、冲突拒绝、映射日志和回滚。

### 图表与视觉

- `fifine-visual-creation-orchestrator` 是面向 NeurIPS/ICML/ICLR/ACL/CVPR 和 Nature 系列的 AI 论文 Figure Planner。它把科学问题映射到 18 类 180 种图型的注册表，规划 Nature/NMI 多 panel 证据链，并按图型在 R、Python、Graphviz/SVG、交互式、专业工具或运行时提供的生成引擎之间选择。已有的视觉 skill 仍负责投稿图、STEM 插图、架构图、交互式可视化和基于服务商的图像生成。
- `fifine-enhance-slide-image` 把现有的 PPT 页面、截图或幻灯片文字美化为风格统一的图片。它保留原文、数据和真实素材，支持选页或批量处理，并在交付前检查实际输出。附带的黑金示例是可选的，不是默认风格。生成图像需要一个用户选定且可用的服务；明确要求使用 Magpie 时，需要它的图像 MCP。生成的文字和素材仍需人工核对。选择性安装时，在项目的 `skills.json` 中写 `"include": ["fifine-enhance-slide-image"]`。
- `fifine-ppt-typography-designer` 是仅限本地扫描的条目，用于 PPT 字体搭配、预览和 PPTX 排版。历史清单和八套方案写在该 skill 中，字体文件不进入 Git 和 npm。它默认使用 ModelScope 数据集 `fifine/fifine-font`，需要时通过进程环境变量 `MODELSCOPE_API_TOKEN` 提供凭据，也可以指定本地字体目录。字体的再分发权限仍需核实，该 skill 目前不在 postinstall 白名单中。

### pstack：严谨的工程工作流（中文版）

pstack 是 Lauren Tan（poteto）为 Cursor 编写的一套工程 skill，MIT 许可。本仓库收录了 v0.15.51（提交 `559923e`）全部 60 个 skill 的简体中文版：36 个工作流 skill 和 24 条工程原则。

从这里开始：

1. 运行 `/pstack-setup`，选择推理预算和各角色使用的模型。
2. 需要严谨完成的任务，用 `/pstack-poteto-mode` 加上目标和完成检查。例如：`/pstack-poteto-mode 重试之后会写入重复的行。先复现，再修复并验证。`
3. 不知道该用哪个时，问 `/pstack-poteto-help`。

更多内容见 [pstack 中文版说明](skills/pstack-poteto-help/references/README.md)和十页的[使用指南](skills/pstack-poteto-help/references/guide/README.md)。

使用前需要知道：

- **命名。** 上游 `<名称>` 对应本仓库的 `pstack-<名称>`，例如 `/how` 对应 `/pstack-how`。唯一的例外是 `setup-pstack`，改名为 `pstack-setup`。skill 之间的引用已同步改名，建议整套安装。
- **触发方式。** 除 `pstack-setup` 外都不会自动触发，需要输入命令，或由 `/pstack-poteto-mode` 在步骤中调用。
- **宿主。** 这套 skill 沿用 Cursor 的工具名、模型 slug 和路径。Claude Code 用户按[宿主映射表](skills/pstack-poteto-mode/references/claude-code.md)换算；依赖 Cursor 专有功能（Bugbot、Automations、云端 agent）的步骤会跳过。Codex 等宿主没有现成的映射表。
- **外部依赖。** `/deslop`、`control-ui` 和 `control-cli` 来自 Cursor 的 `cursor-team-kit` 插件，`/loop` 和 `create-skill` 是 Cursor 内置功能，均未收录。
- **脚本。** `pstack-poteto-mode` 的 PR 观察器需要 Bun，首次运行会在 skill 目录内安装依赖，所以请在安装后的副本中运行，不要在本源码仓库中运行。`pstack-statechart` 需要 Node 22.18+/23.6+、Bun 或 Deno，检查 TLA+ 时会用 mise 安装 TLC 和 Java。脚本与上游逐字节一致，输出为英文。

<details>
<summary>36 个工作流 skill</summary>

| Skill | 作用 |
|---|---|
| [`pstack-architect`](skills/pstack-architect/SKILL.md) | 写代码前先勾勒类型与模块形状 |
| [`pstack-arena`](skills/pstack-arena/SKILL.md) | 多候选并行，择优并嫁接 |
| [`pstack-automate-me`](skills/pstack-automate-me/SKILL.md) | 把个人工作习惯变成 mode skill |
| [`pstack-benchmark-checklist`](skills/pstack-benchmark-checklist/SKILL.md) | 审查性能测量是否可信 |
| [`pstack-blast-radius`](skills/pstack-blast-radius/SKILL.md) | 找出改动在 diff 之外会弄坏什么 |
| [`pstack-bro`](skills/pstack-bro/SKILL.md) | 用大白话重述上一条消息 |
| [`pstack-correct`](skills/pstack-correct/SKILL.md) | 让 agent 的重复错误不可能再发生 |
| [`pstack-create-formal-verification-skill`](skills/pstack-create-formal-verification-skill/SKILL.md) | 为高风险代码生成形式化验证 skill |
| [`pstack-create-verification-skill`](skills/pstack-create-verification-skill/SKILL.md) | 生成驱动真实应用的验证 skill |
| [`pstack-figure-it-out`](skills/pstack-figure-it-out/SKILL.md) | 为没有现成流程的大任务设计 playbook |
| [`pstack-how`](skills/pstack-how/SKILL.md) | 解释代码如何工作、该放哪里 |
| [`pstack-in-your-own-words`](skills/pstack-in-your-own-words/SKILL.md) | 复述用户的目标与问题 |
| [`pstack-interrogate`](skills/pstack-interrogate/SKILL.md) | 多模型对抗评审，只留已证明的发现 |
| [`pstack-ketchup`](skills/pstack-ketchup/SKILL.md) | 让用户跟上本聊天的变化与待决事项 |
| [`pstack-ketchup-video`](skills/pstack-ketchup-video/SKILL.md) | 用字幕短视频让用户跟上进度 |
| [`pstack-maintain-formal-verification-skill`](skills/pstack-maintain-formal-verification-skill/SKILL.md) | 让形式化验证与代码保持一致 |
| [`pstack-maintain-verification-skill`](skills/pstack-maintain-verification-skill/SKILL.md) | 维护验证 skill 与功能地图 |
| [`pstack-make-bot-ui`](skills/pstack-make-bot-ui/SKILL.md) | 制作通过 webhook 唤醒 bot 的页面 |
| [`pstack-no-comments`](skills/pstack-no-comments/SKILL.md) | 清理注释并修复其掩盖的问题 |
| [`pstack-no-prose`](skills/pstack-no-prose/SKILL.md) | 用代码和检查替换 agent 文档 |
| [`pstack-poteto-help`](skills/pstack-poteto-help/SKILL.md) | pstack 使用指引与 skill 选择 |
| [`pstack-poteto-mode`](skills/pstack-poteto-mode/SKILL.md) | 严谨执行任务的总入口 |
| [`pstack-recall`](skills/pstack-recall/SKILL.md) | 重建近期工作上下文 |
| [`pstack-reflect`](skills/pstack-reflect/SKILL.md) | 把会话经验落实为 skill 编辑 |
| [`pstack-reframe`](skills/pstack-reframe/SKILL.md) | 教会用户专业词汇并重写描述 |
| [`pstack-setup`](skills/pstack-setup/SKILL.md) | 配置各角色模型与推理预算 |
| [`pstack-sharpen`](skills/pstack-sharpen/SKILL.md) | 把提示词改得更深而不是更大 |
| [`pstack-show-me-your-work`](skills/pstack-show-me-your-work/SKILL.md) | 保留可评审的决策日志 |
| [`pstack-statechart`](skills/pstack-statechart/SKILL.md) | 把 TLA+ 模型或 Lean 4 证明画成图 |
| [`pstack-swarm`](skills/pstack-swarm/SKILL.md) | 并行分发 worker 并汇总成一份报告 |
| [`pstack-tdd`](skills/pstack-tdd/SKILL.md) | 先写失败的测试再修 bug |
| [`pstack-teach`](skills/pstack-teach/SKILL.md) | 把一项工作讲明白 |
| [`pstack-technical-writing`](skills/pstack-technical-writing/SKILL.md) | 分层的技术写作标准 |
| [`pstack-typescript-best-practices`](skills/pstack-typescript-best-practices/SKILL.md) | TypeScript 类型与边界规则 |
| [`pstack-unslop`](skills/pstack-unslop/SKILL.md) | 去除文字中的 AI 痕迹 |
| [`pstack-why`](skills/pstack-why/SKILL.md) | 依据提交与 PR 记录解释原因 |

</details>

<details>
<summary>24 条工程原则</summary>

| Skill | 作用 |
|---|---|
| [`pstack-principle-attack-the-premise`](skills/pstack-principle-attack-the-premise/SKILL.md) | 质疑前提 |
| [`pstack-principle-boundary-discipline`](skills/pstack-principle-boundary-discipline/SKILL.md) | 边界纪律 |
| [`pstack-principle-build-the-lever`](skills/pstack-principle-build-the-lever/SKILL.md) | 先造杠杆 |
| [`pstack-principle-encode-lessons-in-structure`](skills/pstack-principle-encode-lessons-in-structure/SKILL.md) | 把教训编码进结构 |
| [`pstack-principle-exhaust-the-design-space`](skills/pstack-principle-exhaust-the-design-space/SKILL.md) | 穷尽设计空间 |
| [`pstack-principle-experience-first`](skills/pstack-principle-experience-first/SKILL.md) | 体验优先 |
| [`pstack-principle-explain-the-number`](skills/pstack-principle-explain-the-number/SKILL.md) | 解释数字 |
| [`pstack-principle-fix-root-causes`](skills/pstack-principle-fix-root-causes/SKILL.md) | 修复根因 |
| [`pstack-principle-foundational-thinking`](skills/pstack-principle-foundational-thinking/SKILL.md) | 基础思维 |
| [`pstack-principle-guard-the-context-window`](skills/pstack-principle-guard-the-context-window/SKILL.md) | 保护上下文窗口 |
| [`pstack-principle-laziness-protocol`](skills/pstack-principle-laziness-protocol/SKILL.md) | 懒惰协议 |
| [`pstack-principle-make-operations-idempotent`](skills/pstack-principle-make-operations-idempotent/SKILL.md) | 让操作幂等 |
| [`pstack-principle-migrate-callers-then-delete-legacy-apis`](skills/pstack-principle-migrate-callers-then-delete-legacy-apis/SKILL.md) | 先迁移调用方，再删除旧 API |
| [`pstack-principle-minimize-reader-load`](skills/pstack-principle-minimize-reader-load/SKILL.md) | 最小化读者负担 |
| [`pstack-principle-model-the-domain`](skills/pstack-principle-model-the-domain/SKILL.md) | 为领域建模 |
| [`pstack-principle-never-block-on-the-human`](skills/pstack-principle-never-block-on-the-human/SKILL.md) | 绝不卡在等人上 |
| [`pstack-principle-outcome-oriented-execution`](skills/pstack-principle-outcome-oriented-execution/SKILL.md) | 以结果为导向的执行 |
| [`pstack-principle-prove-it-works`](skills/pstack-principle-prove-it-works/SKILL.md) | 证明它能用 |
| [`pstack-principle-redesign-from-first-principles`](skills/pstack-principle-redesign-from-first-principles/SKILL.md) | 从第一性原理重新设计 |
| [`pstack-principle-separate-before-serializing-shared-state`](skills/pstack-principle-separate-before-serializing-shared-state/SKILL.md) | 先分离，再串行化共享状态 |
| [`pstack-principle-sequence-verifiable-units`](skills/pstack-principle-sequence-verifiable-units/SKILL.md) | 把工作排成可验证的单元 |
| [`pstack-principle-subtract-before-you-add`](skills/pstack-principle-subtract-before-you-add/SKILL.md) | 先减后加 |
| [`pstack-principle-test-behavior-not-implementation`](skills/pstack-principle-test-behavior-not-implementation/SKILL.md) | 测试行为，而不是实现 |
| [`pstack-principle-type-system-discipline`](skills/pstack-principle-type-system-discipline/SKILL.md) | 类型系统纪律 |

</details>

### 写作类引入与发布边界

本地保留了七个引入的适配器，另有原创的 `fifine-writing-orchestrator`：

| 根 skill | 公开安装 | 来源 / 许可边界 |
|---|---|---|
| `kiterlin-anti-defensive-writing` | 是 | Kiterlin/anti-defensive-writing；MIT |
| `adkid-anti-defensive-writing` | 是 | Adkid-Zephyr/anti-defensive-writing-Skill；MIT，含中英文资源 |
| `academic-defensive-writing-auditor` | 是 | Worigin0314/academic-defensive-writing-auditor；MIT，保留原始署名 |
| `ai-revision-guard` | 是 | ShiyanW/ai-revision-guard；MIT |
| `nature-paper-skills` | 仅获许可的子集 | Boom5426/Nature-Paper-Skills；各组件分别适用 MIT/Apache-2.0 声明 |
| `momojee-writing-skills` | 否，仅限本地 | MoMoJee/MoMoJeeObsidian；混有许可未明和非商业材料 |
| `writing-guard-skill` | 否，仅限本地 | xmutfyh/writing-guard-skill；声明为 MIT，但第三方 Apache 署名/NOTICE 义务尚未解决 |
| `fifine-writing-orchestrator` | 是 | 原创的轻量策划与单一主笔编排 |

已下载或可公开访问，**不等于**允许再分发。每个引入的包都保留自己的 `source.json`、适用的许可证、署名和声明，仓库的 MIT 声明不会改变第三方内容的许可。两个仅限本地的包既不进入 npm 归档，也不在 postinstall 白名单中。`nature-paper-skills` 中许可未明的 `references/upstream/skills/core/rebuttal-response/` 子树不进入 npm 归档，postinstall **也不会**复制它，直接从 GitHub 安装时同样如此。它的清单记录的是本地库存，不保证列出的每个文件都会发布；适配器在使用这个可选组件之前会先检查它是否存在。

其他安装器或直接扫描源码的工具可能会发现仅限本地的 skill，需要自行明确选择，npm 白名单管不到它们。仅限本地的 `momojee-writing-skills` 保留了上游的 `.codex` 参考目录，供本地使用和许可记录，不属于 npm 发布内容。

pstack 系列同样遵循这套规则：每个目录都带有上游的 MIT `LICENSE`，以及记录来源提交、原始文件哈希和改动说明的 `source.json`。

### 写作路由与推荐组合

涉及多个 skill 的写作策划、起草、修订或审校，用自然语言向 `fifine-writing-orchestrator` 提出。它选定一个主笔，只在需要时加载专家，保留证据和原文锁定，并在回退之前检查实际可用性、说明缺失。简单编辑可以直接用某个专家；只要求策划的请求不代表授权写出全稿。自动路由取决于宿主是否发现已安装的元数据，不保证在每个宿主、每次请求上都生效。

- ML/CV/NLP 论文结构：`fifine-research-paper-writing`。
- 通用 STEMM 起草：`fifine-science-research-writing-skills`。
- 英文科技写作，以及有模板化或 AI 味的英文：`fifine-english-research-write`，按需加 `ai-revision-guard`。不要把中文 humanizer 的标点和风格约束用在英文论文上。
- 面向读者的中文创作/修订：`fifine-live-humanizer`；指定角色或风格：`fifine-writing-style`。
- Nature 风格的全稿/综述架构和专项检查：`nature-paper-skills`；防御式表达诊断：`academic-defensive-writing-auditor`；保留证据的去防御式编辑：`kiterlin-anti-defensive-writing`；重构贡献叙事：只在需要时用 `adkid-anti-defensive-writing`，不要连续做三次全文重写。
- 忠实翻译：`fifine-translation-multiple-kanban`；图表证据规划仍由 `fifine-visual-creation-orchestrator` 负责。

选择性 npm 安装时，推荐在使用方项目的 `skills.json` 中写入以下写作组合：

```json
{
  "include": [
    "fifine-writing-orchestrator",
    "fifine-research-paper-writing",
    "fifine-science-research-writing-skills",
    "fifine-english-research-write",
    "fifine-live-humanizer",
    "fifine-writing-style",
    "fifine-translation-multiple-kanban",
    "ai-revision-guard",
    "academic-defensive-writing-auditor",
    "kiterlin-anti-defensive-writing",
    "adkid-anti-defensive-writing",
    "nature-paper-skills"
  ],
  "targets": ["claude", "codex", "agents"]
}
```

省略 `include` 会安装全部可发布的 skill。省略 `targets` 会选择已存在的 `.claude`、`.codex` 和 `.agents` 目录；都不存在时，postinstall 跳过安装。没有依赖解析：只选编排器不会附带安装它的专家。写作集成部分只做过静态检查，没有做过运行时测试、安装或 skill 执行。

## 提示词模板

仓库在 [`prompts/`](prompts/) 下还提供可复用的提示词模板。它们是参考提示词，与可安装的 skill 分开，随 npm 包提供，供手动复用或改编。

### 通用提示词

- [`BASE AGENTS.md`](prompts/BASE%20AGENTS.md)：通用的 agent 行为和工程工作流指导。
- [`Claude Fable 5.md`](prompts/Claude%20Fable%205.md)：Claude 风格的系统提示词参考。

### 产品研究与策略

- [`competitive-analyst.md`](prompts/competitive-analyst.md)
- [`data-analyst.md`](prompts/data-analyst.md)
- [`product-director.md`](prompts/product-director.md)
- [`requirement-analyst.md`](prompts/requirement-analyst.md)
- [`roadmap-planner.md`](prompts/roadmap-planner.md)
- [`user-researcher.md`](prompts/user-researcher.md)

### 设计与交付

- [`critique-reviewer.md`](prompts/critique-reviewer.md)
- [`design-engine-team-lead.md`](prompts/design-engine-team-lead.md)
- [`design-system-expert.md`](prompts/design-system-expert.md)
- [`discovery-analyst.md`](prompts/discovery-analyst.md)
- [`export-specialist.md`](prompts/export-specialist.md)
- [`prototype-builder.md`](prompts/prototype-builder.md)

### 软件工程

- [`software-architect.md`](prompts/software-architect.md)
- [`software-engineer.md`](prompts/software-engineer.md)
- [`software-product-manager.md`](prompts/software-product-manager.md)
- [`software-qa-engineer.md`](prompts/software-qa-engineer.md)
- [`software-team-lead.md`](prompts/software-team-lead.md)

### 平台与运维

- [`database-optimization-expert.md`](prompts/database-optimization-expert.md)
- [`infrastructure-operations-expert.md`](prompts/infrastructure-operations-expert.md)
- [`security-expert.md`](prompts/security-expert.md)

## 开发

```bash
npm run validate
```

这是一个可发布的 skill 目录树，所以 `npm run validate` 会拒绝仓库中任何位置的构建产物和私有状态：`node_modules/`、`.venv/`、`__pycache__/`、`dist/`、`build/`，以及 `data/`、`index/` 之类的索引目录。绝不要为了某个 skill 脚本的依赖在 `skills/` 内运行 `npm install`：把运行时依赖放在仓库之外的目录（例如 `~/sdk-tools/mcp-proxy`），再让 skill 的配置指向那个路径。

## 目录结构

```text
skills/<skill-name>/SKILL.md
skills/<skill-name>/agents/openai.yaml
skills/<skill-name>/references/
skills/<skill-name>/scripts/
skills/<skill-name>/assets/
prompts/<prompt-name>.md
```

仓库级脚本在 `scripts/` 下，提示词模板在 `prompts/` 下，`skills.json` 是供扫描器使用的根索引。
