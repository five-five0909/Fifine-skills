# Fifine-skills

面向 Claude Code、Codex 及其他 AI 编程工具的可复用 agent skill 源码仓库。

## 安装

```bash
npm install github:five-five0909/Fifine-skills
```

本仓库直接从 GitHub 安装。源码仓库可能包含 `.codegraph/`、任务文件和维护文档等开发资源，但 `postinstall.js` 只把明确白名单中的可发布 skill 分发到目标项目。

## 统一的 skill 标准

本仓库内的 skill 内容应遵循**兼容 `.agents` 的中立标准**：

- skill 文档不应假定只有 Claude 才有的全局路径
- skill 文档不应写死作者机器上的路径
- `.claude/.codex/.agents` 是**分发目标**
- skill 内容本身应保持与宿主无关

pstack 系列是例外：它忠实翻译自 Cursor 插件，保留 Cursor 的工具名、模型 slug 和路径，用到这些名称的 skill 开头会指向[宿主映射表](skills/pstack-poteto-mode/references/claude-code.md)。

`fifine-ppt-typography-designer` 的字体文件存放在 Git 之外的 ModelScope 数据集 `fifine/fifine-font` 中。默认目录会同步该数据集，也可以用 `PPT_TYPOGRAPHY_FONT_ROOT` 或 `--root` 指定现有的本地字体库。私有数据集的凭据通过 `MODELSCOPE_API_TOKEN` 提供，绝不写死 token。删除本地字体文件之前，先确认远端有完整且一致的副本，并检查每个字体的再分发许可。

## 项目级配置

在项目根目录创建 `skills.json`，控制安装哪些 skill、安装到哪里：

```json
{
  "include": ["fifine-handoff", "tech-diagrams"],
  "targets": ["claude", "codex"]
}
```

省略 `include` 会安装全部可发布的 skill。省略 `targets` 会自动检测已存在的 `.claude`、`.codex` 和 `.agents` 目录；都不存在时跳过安装。根目录的 `skills.json` 是本地扫描索引，不是安装白名单。安装时不解析依赖：只选编排器不会附带安装它调用的 skill。pstack 系列的 skill 互相引用，建议整套安装。

## 可发布的 skill

| Skill | 说明 |
|-------|-------------|
| fifine-paddleocr-vl | PaddleOCR-VL 官方 AI Studio API 文档解析工具，将 PDF/图片/扫描件解析为 Markdown 和图片资产 |
| fifine-handoff | 面向新会话目标的交接文档：写出一次性 handoff 文件 + 可直接粘贴的首条消息，让下一位 agent 带着目标继续 |
| fifine-grill-me-cn | 方案压力测试工具 |
| fifine-prompt-amplifier | 指令强化工具 |
| fifine-media-to-txt | 本地视频/音频转文稿工具，使用 ffmpeg + DashScope ASR 输出 transcript.txt |
| fifine-tavily-search | Tavily 实时网络搜索 |
| fifine-trans-criptase | 会话续接与本地代码/文档检索工具 |
| fifine-adaptive-runtime-orchestrator | 自适应运行时编排与性能诊断：自动探测执行环境、选择执行器与 Shell、自适应轮询长任务，并按 measure-first 方法做性能优化 |
| fifine-session-memory-curator | 将会话偏好、纠错、踩坑和经验整理为可审计、可修订的全局 agent 记忆 |
| fifine-file-naming-organizer | 文件/文件夹命名与整理：【状态标签】+YYYYMMDD+核心信息+版本号，只读体检存量并按确认计划改名/移动，含定稿锁定、冲突拒绝、映射日志与回滚 |
| generative-ui | 生成交互式 HTML/SVG widget、Chart.js 图表、UI mockup 与生成艺术 |
| scientific-figure-making | 面向论文、报告和幻灯片的 matplotlib 出版级科学图表制作 |
| baoyu-image-gen | 多 provider AI 生图，支持文生图、参考图、比例和批量生成 |
| fifine-enhance-slide-image | 逐页美化 PPT、截图或文字为统一风格的幻灯片图片，保留原文、数据与真实素材 |
| stem-illustration | 面向科研、教育、工程的 STEM 机制图、流程图、信息图和教学插图生成 |
| tech-diagrams | 生成系统架构、C4、网络、数据流、序列等专业技术图 |
| academic-figure-skill | 面向 Nature/Cell/Science 风格投稿的学术图表规划、润色、QA 与导出 |
| nature-figure | 面向 Nature/高影响力期刊的 Python/R 投稿级科学图表工作流 |
| fifine-visual-creation-orchestrator | 面向 AI/计算机顶会与 Nature 投稿的科研 Figure Planner：按科学问题从 18 类 180 图型中选图，规划多 panel 证据链、Nature/NMI 风格、后端与专业 skill |

### pstack 系列（中文版）

译自 [cursor/plugins 的 pstack](https://github.com/cursor/plugins/tree/main/pstack) v0.15.51（MIT，作者 Lauren Tan）。除 `pstack-setup` 外都不会自动触发，需要用户输入命令，或由 `pstack-poteto-mode` 在步骤中调用。中文说明与指南见 [`pstack-poteto-help/references/`](skills/pstack-poteto-help/references/README.md)。

| Skill | 说明 |
|-------|-------------|
| pstack-architect | 写代码前先勾勒类型与模块形状 |
| pstack-arena | 多候选并行，择优并嫁接 |
| pstack-automate-me | 把个人工作习惯变成 mode skill |
| pstack-benchmark-checklist | 审查性能测量是否可信 |
| pstack-blast-radius | 找出改动在 diff 之外会弄坏什么 |
| pstack-bro | 用大白话重述上一条消息 |
| pstack-correct | 让 agent 的重复错误不可能再发生 |
| pstack-create-formal-verification-skill | 为高风险代码生成形式化验证 skill |
| pstack-create-verification-skill | 生成驱动真实应用的验证 skill |
| pstack-figure-it-out | 为没有现成流程的大任务设计 playbook |
| pstack-how | 解释代码如何工作、该放哪里 |
| pstack-in-your-own-words | 复述用户的目标与问题 |
| pstack-interrogate | 多模型对抗评审，只留已证明的发现 |
| pstack-ketchup | 让用户跟上本聊天的变化与待决事项 |
| pstack-ketchup-video | 用字幕短视频让用户跟上进度 |
| pstack-maintain-formal-verification-skill | 让形式化验证与代码保持一致 |
| pstack-maintain-verification-skill | 维护验证 skill 与功能地图 |
| pstack-make-bot-ui | 制作通过 webhook 唤醒 bot 的页面 |
| pstack-no-comments | 清理注释并修复其掩盖的问题 |
| pstack-no-prose | 用代码和检查替换 agent 文档 |
| pstack-poteto-help | pstack 使用指引与 skill 选择 |
| pstack-poteto-mode | 严谨执行任务的总入口 |
| pstack-principle-attack-the-premise | 原则：质疑前提 |
| pstack-principle-boundary-discipline | 原则：边界纪律 |
| pstack-principle-build-the-lever | 原则：先造杠杆 |
| pstack-principle-encode-lessons-in-structure | 原则：把教训编码进结构 |
| pstack-principle-exhaust-the-design-space | 原则：穷尽设计空间 |
| pstack-principle-experience-first | 原则：体验优先 |
| pstack-principle-explain-the-number | 原则：解释数字 |
| pstack-principle-fix-root-causes | 原则：修复根因 |
| pstack-principle-foundational-thinking | 原则：基础思维 |
| pstack-principle-guard-the-context-window | 原则：保护上下文窗口 |
| pstack-principle-laziness-protocol | 原则：懒惰协议 |
| pstack-principle-make-operations-idempotent | 原则：让操作幂等 |
| pstack-principle-migrate-callers-then-delete-legacy-apis | 原则：先迁移调用方，再删除旧 API |
| pstack-principle-minimize-reader-load | 原则：最小化读者负担 |
| pstack-principle-model-the-domain | 原则：为领域建模 |
| pstack-principle-never-block-on-the-human | 原则：绝不卡在等人上 |
| pstack-principle-outcome-oriented-execution | 原则：以结果为导向的执行 |
| pstack-principle-prove-it-works | 原则：证明它能用 |
| pstack-principle-redesign-from-first-principles | 原则：从第一性原理重新设计 |
| pstack-principle-separate-before-serializing-shared-state | 原则：先分离，再串行化共享状态 |
| pstack-principle-sequence-verifiable-units | 原则：把工作排成可验证的单元 |
| pstack-principle-subtract-before-you-add | 原则：先减后加 |
| pstack-principle-test-behavior-not-implementation | 原则：测试行为，而不是实现 |
| pstack-principle-type-system-discipline | 原则：类型系统纪律 |
| pstack-recall | 重建近期工作上下文 |
| pstack-reflect | 把会话经验落实为 skill 编辑 |
| pstack-reframe | 教会用户专业词汇并重写描述 |
| pstack-setup | 配置各角色模型与推理预算 |
| pstack-sharpen | 把提示词改得更深而不是更大 |
| pstack-show-me-your-work | 保留可评审的决策日志 |
| pstack-statechart | 把 TLA+ 模型或 Lean 4 证明画成图 |
| pstack-swarm | 并行分发 worker 并汇总成一份报告 |
| pstack-tdd | 先写失败的测试再修 bug |
| pstack-teach | 把一项工作讲明白 |
| pstack-technical-writing | 分层的技术写作标准 |
| pstack-typescript-best-practices | TypeScript 类型与边界规则 |
| pstack-unslop | 去除文字中的 AI 痕迹 |
| pstack-why | 依据提交与 PR 记录解释原因 |

## 已归档的 skill

写作、学术研究、数学证明和批量翻译类的 25 个 skill 已移到 `archive/`，不再安装，也不参与路由。清单、许可限制和恢复步骤见 [`archive/README.md`](archive/README.md)。

归档目录中的入口文件一律叫 `SKILL.archived.md`。不要在 `archive/` 下放 `SKILL.md`，否则递归扫描仓库的安装器会重新发现它；校验器会拒绝这种情况。

## 引入 skill 的许可

每个引入的包（包括 pstack 系列）都要保留 `source.json`、适用的许可证、署名和声明。已下载或在 GitHub 上公开，不等于允许再分发；根目录的 MIT 声明不会覆盖组件的许可。

## Skill 路由

自然语言自动路由取决于宿主是否发现已安装的 skill 元数据，不作保证。使用前检查 skill 是否实际可用，不可用时说明回退方式。

| 用户意图 | Skill |
|----------|-------|
| 方案压力测试、找逻辑漏洞 | fifine-grill-me-cn |
| 本地视频或音频转文稿 | fifine-media-to-txt |
| OCR、解析扫描件/图片/PDF 为 Markdown | fifine-paddleocr-vl |
| 需要把当前会话按明确目标交接到新会话，并生成可直接粘贴的首条消息 | fifine-handoff |
| 强化/改写一条 AI 指令 | fifine-prompt-amplifier |
| 需要实时联网搜索当前信息 | fifine-tavily-search |
| 归纳当前会话的用户偏好、纠错和踩坑经验，并维护可修订的全局 agent 记忆 | fifine-session-memory-curator |
| 命令、构建、训练或远程任务可能超出单次调用，需要后台运行与等待 | fifine-adaptive-runtime-orchestrator |
| 不确定该用 Bash 还是 PowerShell、能等多久、任务是否还活着 | fifine-adaptive-runtime-orchestrator |
| 需要性能诊断/优化、benchmark/profiling、并发度选择、GPU/CPU 利用率解释或吞吐量提升 | fifine-adaptive-runtime-orchestrator |
| 新建文件/文件夹需要按【状态标签】+日期+核心信息+版本号命名，或统一存量文件与目录结构 | fifine-file-naming-organizer |
| 需要版本号升降级规则、定稿锁定、改名映射记录与回滚 | fifine-file-naming-organizer |
| 需要交互式可视化、HTML/SVG widget、Chart.js 图表、UI mockup 或生成艺术 | generative-ui |
| 需要 matplotlib 论文图、报告图、热图、多 panel 或出版级科学图表 | scientific-figure-making |
| 需要通用 AI 生图、参考图生图、批量生图或多 provider 图片生成 | baoyu-image-gen |
| 需要逐页美化或重绘现有 PPT、页面截图或文字，并保持内容与素材保真 | fifine-enhance-slide-image |
| 需要 PPT 字体搭配、字体样张或 PPTX 排版 | fifine-ppt-typography-designer（本地条目；字体从 ModelScope 同步或指定本地目录） |
| 需要科研机制图、实验流程图、STEM 教学插图、学术海报或概念信息图 | stem-illustration |
| 需要系统架构图、C4、网络图、数据流、序列图或云架构技术图 | tech-diagrams |
| 需要 Nature/Cell/Science 风格学术图表规划、润色、QA 或投稿导出 | academic-figure-skill |
| 需要 Python 或 R 制作、审查、润色 Nature/高影响力期刊投稿级科学图表 | nature-figure |
| AI/ML/DL/LLM/RAG/Agent/CV/系统论文需要按科学问题选 Figure Type、规划 Nature/NMI 多 panel、选择 R/Python/Graphviz/专业图 skill | fifine-visual-creation-orchestrator |
| 需要严谨完成编程任务：修 bug、功能、重构、性能、PR 照看与发布、通宵运行 | pstack-poteto-mode |
| 不知道该用哪个 pstack skill，或想学习它的用法 | pstack-poteto-help |
| 配置 pstack 各角色的模型与推理预算 | pstack-setup |
| 理解代码如何工作 / 为什么这样造 / 想听明白的讲解 | pstack-how / pstack-why / pstack-teach |
| 写代码前定形状 / 多方案择优 / 多模型对抗评审代码 | pstack-architect / pstack-arena / pstack-interrogate |
| 改动在 diff 之外会弄坏什么 | pstack-blast-radius |
| 审查自己测得的性能数字是否可信 | pstack-benchmark-checklist |
| 为项目生成驱动真实应用的验证 skill / 形式化验证 skill | pstack-create-verification-skill / pstack-create-formal-verification-skill |

## 运行时与性能规则

长时间运行的命令、后台任务、远程执行、benchmark/profiling 或性能优化，使用 `fifine-adaptive-runtime-orchestrator`。详细规则以 `skills/fifine-adaptive-runtime-orchestrator/SKILL.md` 和 `skills/fifine-adaptive-runtime-orchestrator/references/performance-diagnosis.md` 为准，不要在各工具的配置中重复整套规则。概要：探测真实的目标/运行时，调优之前先建立公平的基线，优化有效的任务吞吐/延迟而不是利用率本身，一次只对一个主要假设做 benchmark，保持正确性和可复现性，并保护硬件安全。

## Agent 工具

agent 工具放在 `agent_tool/` 下，按宿主分组。CodeBuddy Code 的工具在 `agent_tool/cbc/`；其中 `codebuddy-watchdog/` 子目录包含插件源码、控制器、配置示例和测试，安装与操作见其 README。仓库中的改动不会自动更新已安装的插件或其运行时状态。这些工具只属于源码仓库，既不是 postinstall 白名单中的 skill，也不在 npm 包的 `files` 列表中。

## 分发目标

| 工具 | Skill 路径 |
|------|------------|
| Claude Code | `.claude/skills/{name}/` |
| Codex | `.codex/skills/{name}/` |
| 通用 agent | `.agents/skills/{name}/` |

## 重要边界

安装本 GitHub 仓库的用户，最终在项目的 skill 目录中只应收到与 skill 相关的文件。源码仓库中的开发资源不属于分发内容。
