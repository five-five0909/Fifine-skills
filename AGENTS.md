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
  "include": ["fifine-lit-speed-read", "fifine-pdf-ref-classify"],
  "targets": ["claude", "codex"]
}
```

省略 `include` 会安装全部可发布的 skill。省略 `targets` 会自动检测已存在的 `.claude`、`.codex` 和 `.agents` 目录；都不存在时跳过安装。根目录的 `skills.json` 是本地扫描索引，不是安装白名单。推荐的写作 `include` 组合见 README；只选编排器不会安装专家，也不会解析依赖。pstack 系列的 skill 互相引用，建议整套安装。

## 可发布的 skill

| Skill | 说明 |
|-------|-------------|
| fifine-rethlas | AI 驱动的数学公式形式化证明工具，驱动完整证明工作流 |
| fifine-paper-idea-hook-forge | 论文 PDF 结构化解构工具，提取 hook 并输出 HTML 分析报告 |
| fifine-paper-weaver | 统一论文阅读 skill，支持 first-pass / second-pass / full / custom 模式 |
| fifine-paddleocr-vl | PaddleOCR-VL 官方 AI Studio API 文档解析工具，将 PDF/图片/扫描件解析为 Markdown 和图片资产 |
| fifine-handoff | 面向新会话目标的交接文档：写出一次性 handoff 文件 + 可直接粘贴的首条消息，让下一位 agent 带着目标继续 |
| fifine-lit-speed-read | 学术文献速读/精读引导工具，输出 HTML 阅读报告 |
| fifine-paper-topic-refiner | 研究选题精炼工具 |
| fifine-pdf-ref-rename | 文献文件批量重命名 |
| fifine-pdf-ref-classify | 文献自动分类 |
| fifine-grill-me-cn | 方案压力测试工具 |
| fifine-paper-llm-research-grill | LLM/PyTorch 研究方向自检 |
| fifine-paper-write-research-grill | 写稿前结构化审问 |
| fifine-live-humanizer | 中文创作与改稿，保留材料事实、自然中文韵律和活人感 |
| fifine-writing-style | 可选择角色的写作风格工具，支持按角色特点写作/改写，并通过 original/final 自动学习风格规则 |
| fifine-science-research-writing-skills | STEMM 研究论文、学位论文和期刊稿件的起草、修订、审阅与分章节指导 |
| fifine-research-radar | 论文方向追踪雷达，调用 Node 脚本检索 arXiv/OpenAlex/S2，生成 H1/H2/H3 分级 HTML 报告 |
| fifine-research-search | 学术检索方法论知识库 skill，提供平台路由、API 优先策略、元数据 schema 和站点经验 |
| fifine-prompt-amplifier | 指令强化工具 |
| fifine-media-to-txt | 本地视频/音频转文稿工具，使用 ffmpeg + DashScope ASR 输出 transcript.txt |
| fifine-translation-multiple-kanban | 多语言/批量文档翻译工具，保留结构并支持 JobID 分块、可选 HTML/Markdown 输出 |
| fifine-research-paper-writing | ML/CV/NLP 论文 Abstract / Introduction / Method / Experiments / Conclusion 写作与改写 |
| fifine-english-research-write | 英文科技论文写作与润色，按 IMRaD 章节调用短语库、时态/衔接/语态规则和句式基线 |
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
| fifine-writing-orchestrator | 写作策划与主导编排：唯一主笔、按需专家、事实/原文锁定优先、缺失技能诚实降级 |
| kiterlin-anti-defensive-writing | MIT 来源适配器，保留证据边界的去防御式改写 |
| adkid-anti-defensive-writing | MIT 中英文贡献叙事与去防御式表达适配器 |
| academic-defensive-writing-auditor | MIT 学术防御式表达审计，区分修辞冗余与科学边界 |
| ai-revision-guard | MIT 最小修改与原文对照，防止过度精修和事实漂移 |
| nature-paper-skills | MIT/Apache-2.0 获许可子集，保留署名/NOTICE；未许可 rebuttal-response 不发布 |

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

## 本地/引入的写作 skill 与许可

本地有七个引入的适配器：`kiterlin-anti-defensive-writing`、`adkid-anti-defensive-writing`、`academic-defensive-writing-auditor`、`ai-revision-guard`、`nature-paper-skills`、`momojee-writing-skills` 和 `writing-guard-skill`。第八个是原创的轻量编排层 `fifine-writing-orchestrator`。扫描索引包含全部八个，但这不代表授权再分发。

`momojee-writing-skills` 因混有许可未明和非商业材料而仅限本地。`writing-guard-skill` 虽然声明为 MIT，但缺少第三方 Apache 署名/声明，补齐之前仅限本地。两者都不在可发布白名单中，并由 `.npmignore` 按确切路径排除。`nature-paper-skills` 中许可未明的 `references/upstream/skills/core/rebuttal-response/` 不进入 npm 归档，postinstall 也不会复制，直接从 GitHub 安装时同样如此。它的 `source.json` 描述的是保留在本地的库存，不代表无条件发布；使用之前先检查该可选文件是否存在，缺失时要说明。

每个引入的包（包括 pstack 系列）都要保留 `source.json`、适用的许可证、署名和声明。已下载或在 GitHub 上公开，不等于允许再分发；根目录的 MIT 声明不会覆盖组件的许可。其他源码扫描器/安装器可能发现仅限本地的条目，需要明确选择；postinstall 的白名单管不到那些工具。

## Skill 路由

自然语言自动路由取决于宿主是否发现已安装的 skill 元数据，不作保证。使用一个主笔、按需的专家、证据优先的约束，并检查实际可用性、说明回退；不要创建相互竞争的调度器，也不要重复全文重写。写作集成部分只做过静态审查，没有做过运行时测试、安装或 skill 执行。

| 用户意图 | Skill |
|----------|-------|
| 自然语言写作策划、起草、改写或审校，需要选一个主笔并按需组合专家 | fifine-writing-orchestrator |
| 通用 STEMM 论文、学位论文分章节写作 | fifine-science-research-writing-skills |
| Nature 类全稿结构、Review/Survey 架构、引文/统计/投稿专项审校 | nature-paper-skills |
| 原文锁定、最小修改、防止反复精修和事实漂移 | ai-revision-guard |
| 防御式表达诊断（默认只审计） | academic-defensive-writing-auditor |
| 保留证据、局限和负结果的去防御式改写 | kiterlin-anti-defensive-writing |
| 需要重构中英文贡献叙事，且证据支持 | adkid-anti-defensive-writing |
| ML/CV/NLP 论文分章节写作、改写、段落逻辑和审稿人自检 | fifine-research-paper-writing |
| 英文科技论文句子/段落/IMRaD 章节润色，需短语库、时态、衔接和语态指导 | fifine-english-research-write |
| 英文学术写作有模板化或 AI 味，需保真润色 | fifine-english-research-write，按需 ai-revision-guard |
| 中文面向读者创作/改稿有模板化或 AI 味 | fifine-live-humanizer（中文风格/标点约束不得扩散到英文论文） |
| 写作/改写时需要先选择角色、按角色特点输出 | fifine-writing-style |
| 证明数学题，形式化验证 | fifine-rethlas |
| 方案压力测试、找逻辑漏洞 | fifine-grill-me-cn |
| 论文 PDF 结构化拆解、提取 hook | fifine-paper-idea-hook-forge |
| 文献快速阅读、输出摘要报告 | fifine-lit-speed-read |
| LLM/PyTorch 研究方向审查 | fifine-paper-llm-research-grill |
| 本地视频或音频转文稿 | fifine-media-to-txt |
| 多语言、批量或文件翻译，并保留段落/表格结构 | fifine-translation-multiple-kanban |
| 论文全流程精读（摘要/引言/方法/实验） | fifine-paper-weaver |
| OCR、解析扫描件/图片/PDF 为 Markdown | fifine-paddleocr-vl |
| 需要把当前会话按明确目标交接到新会话，并生成可直接粘贴的首条消息 | fifine-handoff |
| 强化/改写一条 AI 指令 | fifine-prompt-amplifier |
| PDF 文献自动分类到主题桶 | fifine-pdf-ref-classify |
| PDF 文献按元数据批量重命名 | fifine-pdf-ref-rename |
| 需要实时联网搜索当前信息 | fifine-tavily-search |
| 研究选题模糊，需要聚焦精炼 | fifine-paper-topic-refiner |
| 写稿/论文前的结构化自我审问 | fifine-paper-write-research-grill |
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
