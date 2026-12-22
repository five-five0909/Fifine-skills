---
name: pstack-poteto-help
description: "引导用户完成 pstack 的配置、使用 /pstack-poteto-mode，以及为任务挑选 skill、playbook 或原则。输入 /pstack-poteto-help 并附上问题。触发词：pstack 帮助、pstack 怎么用、该用哪个 pstack skill。"
disable-model-invocation: true
---

# Poteto 帮助

回答用户关于 pstack 的问题，给他们一条可以直接发送的提示词，并链接答案所在的文件。对求助类问题，不要开始干活。用户问的是怎么做，而一次 pstack 运行会消耗真实的 token，所以让他们自己发送提示词。

要求干活的消息，例如“用 pstack 修这个 bug”，不是求助问题。阅读 [`pstack-poteto-mode`](../pstack-poteto-mode/SKILL.md)，在它之下完成工作，并提一次 Custom Mode 可以让它保持开启。

本文件把问题映射到存有答案的 skill 和指南页面。细节归那些文件所有。引用之前先读你路由到的文件，它与本地图不一致时以它为准。本包是 [pstack](https://github.com/cursor/plugins/tree/main/pstack) 的中文本地化版，目录名加了 `pstack-` 前缀（`setup-pstack` 改为 `pstack-setup`）。[README](references/README.md) 和[指南](references/guide/README.md)的译文随包附带。用户打不开本地文件时，给出本包的公开副本：`https://github.com/five-five0909/Fifine-skills/blob/main/skills/` 加上文件路径。

## 弄清他们需要什么

从消息和对话中推断需求。具体的情境，例如“哪个 skill 评审 PR？”，直接进入对应的章节。如果需求仍不清楚，就用以下选项问一个多选题，然后只回答他们选中的章节：

- 完成配置
- 用 `/pstack-poteto-mode` 开始一项任务
- 为某个情境挑选 skill
- 修正一次出错的运行
- 把 pstack 变成我自己的

检查会改变答案的状态，只在确实有影响时才提到：

- 没有 `~/.cursor/rules/pstack-models.mdc`，说明这个用户还没有运行过 `/pstack-setup`，所以每个角色都使用默认模型。
- 项目中没有 `verify-*` skill 或其他应用框架，说明 agent 没有脚本化手段来驱动应用。如果问题是关于证明改动有效，就提到 `/pstack-create-verification-skill`。
- 项目中没有形式化验证 skill，说明没有任何性质的检查超出测试所及的范围。如果问题涉及竞态、不变量或测试很少命中的其他情形，就提到 `/pstack-create-formal-verification-skill`。如果已经有一个，而它覆盖的代码在它记录的上次同步提交之后有变化，且问题触及那些代码，就提到 `/pstack-maintain-formal-verification-skill`。

当模型规则缺失且会影响结果时，询问用户是否想现在为每个角色选择模型和推理预算。以下情况会影响结果：用户是新手，问题关于配置或成本，或答案取决于运行哪些模型。每个聊天最多问一次。如果需求也不清楚，就把两个问题一起问。提供两个选项：

- 现在：给他们 `/pstack-setup` 让其输入，同时也回答他们的问题。
- 以后：回答他们的问题，并加一行，说明在运行 `/pstack-setup` 之前，每个角色都保持默认模型。

## 完成配置

1. 安装本中文包：在项目中运行 `npm install github:five-five0909/Fifine-skills`，它会把 `pstack-*` 文件夹复制到已有的 `.claude/skills/`、`.codex/skills/` 或 `.agents/skills/`。想要英文原版，在 Cursor 聊天中运行 `/add-plugin pstack`，或从侧边栏的 Customize 安装。
2. 运行 [`/pstack-setup`](../pstack-setup/SKILL.md)。它会询问推理预算，为每个角色映射模型，并写入一条规则。规则对新聊天生效。然后它会提议为项目生成验证 skill 和形式化验证 skill，各提议一次，项目已有的除外。
3. 用 `/pstack-poteto-mode`、一个目标，以及一项能通过或失败的检查，开始一项真实任务。

在用户调用某个 skill 之前，安装不会改变任何东西。只有 `/pstack-setup` 会因用户的话而加载。细节见 [README](references/README.md) 和[指南第 1 页](references/guide/01-setup.md)。提出按 [`references/prompting.md`](references/prompting.md) 帮他们一起写第一条提示词。

如果担心的是成本，就说明 token 花在哪里，以及怎样少花。pstack 在子 agent 和评审小组上额外消耗 token。重新运行 `/pstack-setup`，选择更小的预算或更便宜的模型。设为 `auto` 或 `inherit-parent` 的角色使用聊天的模型，当聊天使用 Auto 或更便宜的模型时能节省 token。评审席位列表越短，运行的子 agent 越少，每个条目一个。把 `/pstack-poteto-mode` 留给需要严谨的工作。

pstack 为 Cursor 而建，在 Claude Code 中也能使用。[Claude Code 适配表](../pstack-poteto-mode/references/claude-code.md)映射了 Cursor 的名称；需要 Cursor 专有功能（例如 Bugbot 或 Automations）的步骤会跳过，并附一行说明。

其他工具也能读取这些 skill，因为它们使用 Agent Skills 格式。但大多数工作流 skill，包括 `/pstack-poteto-mode`、`/pstack-how` 和 `/pstack-teach`，都会启动 Cursor 子 agent，有些还按角色使用不同模型，而 Custom Mode 和 `/loop` 是 Cursor 的功能，所以这些部分在那里可能无法工作。

## 用 `/pstack-poteto-mode` 开始一项任务

`/pstack-poteto-mode` 把任务匹配到一个 playbook，把 playbook 的步骤复制进待办列表，并在步骤需要时运行其他 skill。好的提示词写明目标以及如何判断完成。它不罗列 skill，因为手写的顺序往往会漏掉或打乱 playbook 本会保留的步骤。帮忙措辞之前先读 [`references/prompting.md`](references/prompting.md)。[指南第 2 页](references/guide/02-poteto-mode.md)有例子。

`/pstack-poteto-mode` 是否保持开启，取决于用户如何启动它：

- 在 `/pstack-poteto-mode` 上按 Enter，把 skill 附加到一条消息上。随着聊天推进，它会淡出。
- Mac 上按 Option+Enter，Windows 上按 Alt+Enter，或从 skill 条目选择 Use as Mode，会把它变成 Custom Mode。它在每一轮都留在上下文中，直到用户退出该模式，而在闲聊的轮次里不介入。
- Cursor 的文档写明 Custom Mode 可用于 Agents Window 和 CLI。在其他地方，每项新任务都用 `/pstack-poteto-mode` 开始。

谈到这个话题时，链接 [Cursor 的 skill 文档](https://cursor.com/docs/skills)。聊天中途说“新任务”（new task），会让该模式重新匹配 playbook。`/pstack-poteto-mode` 已经对 playbook 步骤启动的子 agent 使用 `poteto-agent`。要让你自己的子 agent 也有同样的风格，用 `subagent_type: "poteto-agent"` 启动它；宿主没有注册该类型时，让通用子 agent 先读 [`poteto-agent.md`](../pstack-poteto-mode/references/poteto-agent.md)。

## 挑选 skill

默认答案是 `/pstack-poteto-mode`，它会在步骤需要时运行其他大多数 skill。当用户想要比 playbook 给出的更多或更少时，直接点名某个 skill。推荐之前先读那个 skill，并给出一条示例提示词。

| 用户想要 | Skill |
|---|---|
| 严谨地完成任何非琐碎任务 | [`/pstack-poteto-mode`](../pstack-poteto-mode/SKILL.md) |
| 在 agent 动手之前，确认它理解了目标和问题 | [`/pstack-in-your-own-words`](../pstack-in-your-own-words/SKILL.md) |
| 在发送之前，把提示词重写得更深而不是更大：顶尖专业人士会补充什么、他们的原始材料和方法，以及一项外部检查。它返回提示词，不执行任务 | [`/pstack-sharpen`](../pstack-sharpen/SKILL.md) |
| 学会他们正在构建的东西在专业上怎么说，包括从相邻领域借来的词，每个引用来源都经过核对，并用这些词重写他们的描述 | [`/pstack-reframe`](../pstack-reframe/SKILL.md) |
| 了解代码现在如何工作，或新代码该放在哪里 | [`/pstack-how`](../pstack-how/SKILL.md) |
| 了解代码为什么是这个形状，或某个数字从何而来 | [`/pstack-why`](../pstack-why/SKILL.md) |
| 用平实的讲解理解一项改动或子系统 | [`/pstack-teach`](../pstack-teach/SKILL.md) |
| 跟上自己近期在某个主题上的工作 | [`/pstack-recall`](../pstack-recall/SKILL.md) |
| 用大白话和小图跟上自上一条消息以来这个聊天的变化，列出每件等着他们的事，并且只看回复就能决定 | [`/pstack-ketchup`](../pstack-ketchup/SKILL.md) |
| 像 `/pstack-ketchup` 那样跟上进度，但用一段带字幕的幻灯片短视频，等待的决定以文字放在下面 | [`/pstack-ketchup-video`](../pstack-ketchup-video/SKILL.md) |
| 了解一个小 diff 在它之外可能弄坏什么 | [`/pstack-blast-radius`](../pstack-blast-radius/SKILL.md) |
| 在写跨越函数边界的代码之前，定下类型和模块形状 | [`/pstack-architect`](../pstack-architect/SKILL.md) |
| 对同一份说明做多次尝试，并合并成最好的一份 | [`/pstack-arena`](../pstack-arena/SKILL.md) |
| 以云端 agent 的形式对切片做并行检查，或让 worker 竞速 | [`/pstack-swarm`](../pstack-swarm/SKILL.md) |
| 让不同的模型评审一个 diff 并尝试击破它 | [`/pstack-interrogate`](../pstack-interrogate/SKILL.md) |
| 有便宜的本地测试时，以测试先行的方式修 bug | [`/pstack-tdd`](../pstack-tdd/SKILL.md) |
| 对 `.ts` 或 `.tsx` 工作应用 TypeScript 规则 | [`/pstack-typescript-best-practices`](../pstack-typescript-best-practices/SKILL.md) |
| 在评审之前去除注释，由没有写过这些注释的评审者来做 | [`/pstack-no-comments`](../pstack-no-comments/SKILL.md) |
| 清除行文中的 AI 痕迹 | [`/pstack-unslop`](../pstack-unslop/SKILL.md) |
| 按标准撰写文档、RFC、README、PR 描述或提交信息 | [`/pstack-technical-writing`](../pstack-technical-writing/SKILL.md) |
| 用大白话再听一遍上一条回复 | [`/pstack-bro`](../pstack-bro/SKILL.md) |
| 给 agent 一种脚本化的方式来驱动应用并证明行为 | [`/pstack-create-verification-skill`](../pstack-create-verification-skill/SKILL.md) |
| 让验证 skill 及其功能地图重新与应用一致 | [`/pstack-maintain-verification-skill`](../pstack-maintain-verification-skill/SKILL.md) |
| 形式化验证竞态、不变量或测试很少触及的其他性质 | [`/pstack-create-formal-verification-skill`](../pstack-create-formal-verification-skill/SKILL.md) |
| 在覆盖的代码变化之后让形式化验证重新一致，并弄清失败是漂移还是 bug | [`/pstack-maintain-formal-verification-skill`](../pstack-maintain-formal-verification-skill/SKILL.md) |
| 把 TLA+ 模型或 Lean 4 证明画成 Mermaid 图，并给出到每处规则违反或未证明缺口的最短路径 | [`/pstack-statechart`](../pstack-statechart/SKILL.md) |
| 在汇报或依据某个性能数字行动之前审查它 | [`/pstack-benchmark-checklist`](../pstack-benchmark-checklist/SKILL.md) |
| 完成大型或横切的改动，或一项离开之后再回来评审的改动 | [`/pstack-figure-it-out`](../pstack-figure-it-out/SKILL.md) |
| 在运行期间保留决策日志，并在事后评审 | [`/pstack-show-me-your-work`](../pstack-show-me-your-work/SKILL.md) |
| 为每个角色选择模型，并设定推理预算 | [`/pstack-setup`](../pstack-setup/SKILL.md) |
| 把自己的工作习惯变成个人 mode skill | [`/pstack-automate-me`](../pstack-automate-me/SKILL.md) |
| 把一项完成的任务教会我们的东西变成对 skill 的编辑 | [`/pstack-reflect`](../pstack-reflect/SKILL.md) |
| 让 agent 不再在这个仓库里重复同样的错误 | [`/pstack-correct`](../pstack-correct/SKILL.md) |
| 审计面向 agent 的文字，用代码和检查替换可强制执行的规则，并通过盲测消融修剪其余部分 | [`/pstack-no-prose`](../pstack-no-prose/SKILL.md) |
| 构建一个按钮能通过 webhook 唤醒 Grok Bot 的页面 | [`/pstack-make-bot-ui`](../pstack-make-bot-ui/SKILL.md) |
| 在 pstack 中找到方向 | `/pstack-poteto-help` |

如果同级有某个 `pstack-*` skill 目录不在表中，就阅读它的 frontmatter，并按描述路由。`pstack-principle-*` 目录见下面的“原则”。

容易混淆的选择：

- `/pstack-how` 解释代码做什么。`/pstack-why` 解释原因。`/pstack-teach` 运行其中一个或两个，并平实地讲解结果。
- `/pstack-arena` 给每个 worker 同一份说明，并合并最好的部分。`/pstack-swarm` 把工作拆成切片或竞速，返回一份报告。
- `/pstack-interrogate` 评审 diff。`/pstack-blast-radius` 寻找 diff 之外的破坏，并证明让改动安全的那个事实。
- `/pstack-recall` 跨近期多个聊天重建上下文。`/pstack-ketchup` 只覆盖这个聊天自用户上一条消息以来的内容。恢复某个特定的聊天或分支，是“接手会话”（Session pickup）playbook。
- `/pstack-figure-it-out` 设计一次严谨的运行。“自主运行”（Autonomous run）playbook 把一项任务推进到完成条件。
- `/pstack-correct` 从反复出现的 agent 错误出发，把修复编码下来。`/pstack-no-prose` 自上而下审计现有的文档、规则和 skill，删除没有通过盲测消融的文字。

不在 pstack 中的：

- `/deslop`、`control-cli` 和 `control-ui` 随 `cursor-team-kit` 插件提供。
- `/loop` 和 `/create-skill` 是 Cursor 内置功能。
- pstack 没有 `/orchestrate` skill。如果斜杠菜单显示 `/orchestrate`，它来自别的插件。

## Playbook 与原则

playbook 是 `/pstack-poteto-mode` 内部的步骤列表，不是 skill，所以没有斜杠命令。在 `/pstack-poteto-mode` 中描述任务就会选中一个，也可以用以下说法直接点名：

- “照看这个 PR”（babysit this pr）或“看看 pr 123”运行 Babysit。它把 PR 推进到可合并并停在那里。除非用户要求合并、落地或发布，否则不合并。
- “落地这个栈”（land the stack）运行 Shipping。
- “接手这个分支”（take over this branch）运行 Session pickup。
- “安全暂停”（pause safely）运行 Pause safely。
- “对这个队列全自动驾驶”（full autopilot on this queue）运行 Autopilot-full。“自动驾驶，但不要合并”（autopilot, don't merge）运行 Autopilot-stack。
- “运行评测 playbook”（run the eval playbook）运行 Eval。

没有 `/pstack-poteto-mode` 时，“babysit this pr” 之类的说法可能会启动 Cursor 自己做同样工作的 skill。[`pstack-poteto-mode`](../pstack-poteto-mode/SKILL.md) 的 Playbook 一节列出了全部 playbook。[指南第 6 页](references/guide/06-verify-and-ship.md)讲解如何开 PR、照看 PR 和落地 PR。

pstack 没有规划 skill。Cursor 的 Plan Mode 可以与它配合使用。对于跨阶段或堆叠 PR 的工作，让 `/pstack-poteto-mode` 做计划，会运行[多阶段计划 playbook](../pstack-poteto-mode/playbooks/multi-phase-plan.md)，它写计划但不实现。对于设计问题，先由“原型”playbook 或 `/pstack-architect` 用代码定论。

原则是只含一条规则的 skill，由 `/pstack-poteto-mode` 阅读并在回复中引用。用户很少直接调用。他们用名称来引导，例如“应用‘证明它能用’，给我看真实输出”。输入 `/pstack-principle-<name>` 仍会按需加载某一条。[指南第 8 页](references/guide/08-principles.md)列出了它们。

## 修正一次出错的运行

| 症状 | 解决办法 |
|---|---|
| 几轮之后该模式不再生效 | 它是用 Enter 启动的。以 Custom Mode 启动，或每项任务都用 `/pstack-poteto-mode` 开始。 |
| 提问被当成了上一项任务的下一步 | 说“新任务”，或说明这一轮不需要该模式。 |
| 新选的模型没有效果 | `/pstack-setup` 写入的规则对新聊天生效。开一个新聊天。 |
| 运行成本高于预期 | 见“完成配置”中关于成本的段落。 |
| 某个 skill 没有自动加载 | 只有 `/pstack-setup` 会因用户的话而加载。其他的在用户输入命令或 `/pstack-poteto-mode` 运行它们时加载，而且它不会运行每个 skill。 |
| 并行的 agent 相互覆盖 | 给每个 agent 自己的 worktree，或以云端 agent 运行，它们各有自己的机器。 |
| 通宵运行有动静，却什么也没完成 | `/loop` 需要能通过或失败的检查，而不是时长。见[指南第 7 页](references/guide/07-overnight.md)。 |
| 回复凭绿色构建宣称成功 | 要求给出真实的命令、流程、存储值或 profile。这就是“证明它能用”原则。 |

对于跑偏的运行，[`references/prompting.md`](references/prompting.md) 有一行就能纠偏的说法。[指南第 10 页](references/guide/10-recipes-and-pitfalls.md)有更多陷阱和值得照抄的做法。

## 把 pstack 变成我自己的

- [`/pstack-automate-me`](../pstack-automate-me/SKILL.md) 从用户自己的历史中起草个人 mode skill，与 `/pstack-poteto-mode` 搭配使用。
- 会话结束后运行 [`/pstack-reflect`](../pstack-reflect/SKILL.md)，把其中的教训变成由用户批准的 skill 编辑。
- `/pstack-poteto-mode 为 <工作流> 写一个 skill` 运行编写 playbook。评测 playbook 对 skill 改动做盲测。
- 行为不当的 skill 要在它自己的 PR 中修复，不要混在出问题的那项功能工作里。

[指南第 9 页](references/guide/09-make-it-yours.md)逐一讲解了这些。

## 回复

先给答案。最多给一条放在代码块中的示例提示词，如果 [`references/recipes.md`](references/recipes.md) 中有合适的，就据其改编，然后附上该文件的链接。除非用户要求完整的地图，否则保持简短。
