---
name: pstack-automate-me
description: "适用于 /pstack-automate-me、“automate me”、“创建/更新/刷新我的 -mode skill”、“把我的偏好或工作风格变成 skill”，或希望 agent 按用户的工作方式行事。通过 create-skill 和 pstack-unslop 起草或修订个人 -mode skill，可选地从近期会话记录中提取新证据。"
disable-model-invocation: true
---

# Automate me（把我自动化）

> 本 skill 沿用 Cursor 的工具名、模型 slug 和路径。在其他宿主中，先按[宿主映射表](../pstack-poteto-mode/references/claude-code.md)换算；没有对应物的步骤跳过并说明。

一套引导流程，把用户的工作习惯变成 agent 会遵循的 skill。产出是一个为该用户量身定制的 `-mode` skill（例如 `jay-mode`、`priya-mode`）。

本 skill 编排另外三样东西：一轮内联挖掘（见步骤 1）、Cursor 内置的 `create-skill`（负责编写），以及 **pstack-unslop** skill（负责行文纪律）。它安排它们的顺序，不取代它们。

## 流程

### 0. 检查是否已有 skill

递归查找与用户代号匹配的 `.cursor/skills/**/*-mode/SKILL.md` 和 `~/.cursor/skills/*-mode/SKILL.md`。mode skill 可以放在个人分类目录里（`.cursor/skills/<handle>/`），不一定在顶层。如果已经存在，用 `AskQuestion` 确认意图（除非用户已经说过“更新我的 skill”之类的话）：

- 更新现有 skill（重复运行时的默认选项）
- 从头开始（少见，做之前先问原因）

更新模式会改变后续流程：
- 步骤 1 只挖掘 skill 上次编辑之后的历史（`git log -1 --format=%cI <path>`）。
- 步骤 2 问的是什么变了、缺了什么，而不是从零问要记录什么。
- 步骤 4 就地编辑现有文件。保留用户没有否定过的章节，修订有新证据的章节，只为真正的新规则添加新章节。

### 1. 挖掘用户的历史

分发之前先定位当前工作区的会话记录。系统提示词会给出该工作区的 `agent-transcripts/` 目录，只使用这个路径。不要对 `~/.cursor/projects/*/` 做通配匹配，那会越过工作区边界，读到无关项目的私人聊天。

在这个范围内调查近期的 agent 对话，寻找反复出现的模式。让多个子 agent 并行处理不同的历史切片（例如最近 2 到 4 周，分成 3 片，让每片都有足够的材料）。每个子 agent 的推理级别按 **pstack-poteto-mode** skill 的“子 agent”一节，根据工作内容选择。每个负责切片的子 agent 从父级提供的、限定在本工作区内的路径读取会话记录，寻找以下信号，并返回一份简短的结构化列表，列出看到的模式和证据指针。默认值得寻找的信号：

- 回复偏好（长度、语气、格式、“说简单点”之类的纠正）
- 委派习惯（子 agent、模型、专门的工作流、并行度）
- 验证态度（“完成”意味着什么，单元测试还是真实复现，由谁评审）
- 代码与行文纪律（风格、引用的原则、lint/格式化工具）
- 流程约定（worktree、提交、PR、评审/合并工具）
- 元偏好（任务中途修 skill、提议新 skill）

在提升某个信号之前，先跨切片核对。出现在 2 个以上切片中的模式可信度高。孤立的信号很弱，通常会被丢弃。

### 2. 直接问用户

挖掘会漏掉尚未出现过的意图。使用 `AskQuestion` 工具（结构化多选），而不是让用户从头打字。

形式：一到两个问题，每个 4 到 6 个选项，分类问题使用 `allow_multiple: true`。先问宽泛的（“哪些方面最重要？”），再针对选中的方面用具体选项追问。结构化轮次之后，再用一个自由作答的聊天问题，补上选项漏掉的内容。

不要一口气抛出 20 个问题。

### 3. 聚类发现

把合并后的信号归入各个章节。常见的有（只用适用的）：

- **回复风格**：长度、语气、格式。
- **自主性**：不询问时可以做到什么程度，MCP 工具的使用。
- **先理解**：界定或调查一项改动时该用哪些 skill。
- **子 agent**：默认设置、并行度、模型与任务的对应、专门的工作流。
- **行文/代码纪律**：原则、lint 工具、风格指南。
- **评审与验证**：复现态度、验证 skill、真实环境测试工具。
- **流程**：git worktree、提交、PR、评审/合并工具。
- **Skill**：编写 skill 的习惯、先修 skill、提议新 skill。

**pstack-poteto-mode** skill 展示了这种形状。读它是为了把握粒度，不要复制内容。该用户的规则与 poteto-mode 的规则不同。

### 4. 起草 skill

使用 Cursor 内置的 `create-skill` skill 编写。放置位置：

- 路径：保留现有 mode skill 的分类。新建 mode 时，如果仓库里已经有该代号的个人分类目录，就用 `.cursor/skills/<handle>/<handle>-mode/SKILL.md`。否则默认放在项目的 `.cursor/skills/<handle>-mode/SKILL.md`（用户更想要个人 skill 时，放在 `~/.cursor/skills/<handle>-mode/`）。
- 代号：用户的名字或自选的标识。
- Frontmatter 的 `description`：由用户的名字、`/<handle>-mode` 和“按他们的风格工作”触发，不要用“写代码”“评审 PR”之类的通用关键词。
- Frontmatter 格式：遵循 `create-skill` 的 YAML 规则。`description` 保持为单个 YAML 标量。标点或换行需要时，给它加引号，或使用 `description: >-` 并缩进续行。
- Frontmatter 默认设置 `disable-model-invocation: true`。只有当用户明确希望自己的 mode 每一轮都生效时才取消。

### 5. 迭代行文

对每一行应用 **pstack-unslop** skill 和 `create-skill` 的写作指南。

把草稿给用户看，听取反馈。预期要迭代多次。狠心删减，mode skill 不是手册。

### 6. 落地

在从 main 拉出的 worktree 中工作。提交并开 PR。不要直接推送到 main。

## 护栏

- **不要对单次对话过拟合。** 说过一次、另一次又自相矛盾的偏好是噪声。要有多个实例才能写成规则。
- **不要耍聪明。** 对 agent 读者来说，复述其他 skill 的内容、发明比喻或写“诗意”的文字，只有成本没有收益。保持可操作。
- **引用，不要内联。** 用户依赖的其他 skill 应当以路径引用出现，而不是粘贴摘录。用户在别处维护的原则文档同理。
- **章节保持最少。** 只有当用户在某方面有具体的、非默认的规则时才加章节。“清晰沟通”不算一个章节。“短段落。比较选项时用表格。只有条目真正并列时才用项目符号。”才算。
- **称呼保持通用。** 祈使句里用“用户”或“人”，不要用作者的名字。
- **不要强求对称。** 如果用户没有值得写下来的流程规则，就完全跳过“流程”章节。

## 评估

`-mode` skill 是主观产物。`create-skill` 式的测试/迭代基准循环在这里没有用。和用户一起凭感觉检查：读起来像他们吗？漏了什么吗？然后交付。

只有当 skill 的触发准确率在实际使用中成为问题时，才运行描述优化循环。

## 何时不用

- 用户想要针对某项任务的 skill（不是工作习惯）：单用 `create-skill` 就行，不需要挖掘。
- 用户想记录一个很窄的工作流（例如“我怎么写提交信息”）：那是普通 skill，不是 mode skill。
