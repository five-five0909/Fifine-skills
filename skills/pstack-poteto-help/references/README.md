# pstack 中文版说明

> 本文译自上游 [pstack README](https://github.com/cursor/plugins/blob/main/pstack/README.md)（v0.15.51，MIT，作者 Lauren Tan，网名 poteto）。正文中的“我”指原作者。命令名已换成本中文包的 `pstack-` 前缀。

我是 [poteto](https://x.com/poteto)。我不是总裁，也不是 CEO，但我在 Meta、Netflix 和 Cursor 跟数百万行代码打过交道。我也是 React 核心团队的成员，参与构建和维护 React Compiler。

越来越多人觉得 AI 写了太多糟糕的代码。我同意。我不想像二十个粗制滥造者组成的团队那样发布代码。没有质量的产量不是我追求的目标。想走得快，先走得深。

**pstack 是我的答案。** 这些就是我每天在 Cursor 用来发布高质量代码的 skill。它把 Cursor 变成一支真正的工程团队。目标不是最大化代码行数，恰恰相反，pstack 帮你写更少、但质量更高的代码。

**pstack 让你放心地并行。** 当你能在一个 agent 上走得足够深，相信它会写出好的、可验证的代码时，你才能真正有把握地并行。用 `pstack-poteto-mode` 启动多个 agent，相信它们会把严谨的工程原则用在工作中。

**Cursor 让你兼得各家之长。** 每个前沿模型都有长处和短处。pstack 可以搭配任何模型使用。事实上，我的许多 skill 都用多模型工作流来发挥每个模型独有的长处。

fork 它，改进它，把它变成你自己的。

## 安装

安装本中文包：

```bash
npm install github:five-five0909/Fifine-skills
```

它会把 `pstack-*` 文件夹复制到项目中已有的 `.claude/skills/`、`.codex/skills/` 或 `.agents/skills/`。只想装其中几个时，在项目的 `skills.json` 里用 `include` 列出名称；这些 skill 会互相引用，建议整套安装。

想用英文原版，在 Cursor 中运行 `/add-plugin pstack`，在 Claude Code 中运行：

```bash
/plugin marketplace add cursor/plugins
/plugin install pstack@cursor-plugins
```

这套 skill 沿用 Cursor 的名称。在 Claude Code 中，[适配表](../../pstack-poteto-mode/references/claude-code.md)映射了每个 Cursor 名称；[`/pstack-setup`](../../pstack-setup/SKILL.md) 会把模型选择写入 `~/.claude/rules/pstack-models.md`；需要 Cursor 专有功能（例如 Bugbot 或 Automations）的步骤会跳过，并附一行说明。

## 开始使用

两步：

1. 运行 [`/pstack-setup`](../../pstack-setup/SKILL.md)，选择推理预算和想用的模型。
2. 凡是需要严谨的工作，都用 [`/pstack-poteto-mode`](../../pstack-poteto-mode/SKILL.md)。

刚接触？[pstack 指南](./guide/README.md)会带你完成第一项真实任务，从配置和写提示词，到验证和通宵运行。卡住了，或不确定该用哪个 skill？问 [`/pstack-poteto-help`](../../pstack-poteto-help/SKILL.md)。

就这些。其他 skill 视情况使用，mode skill 会在需要时替你调用。默认情况下，代码类委派（功能、重构、修 bug、性能、爬山优化）、行文和判断都交给 xhigh 级别的 Opus 5.5，没有角色会高于 xhigh。在评审小组之外，只有当你点名，或同一份说明的两次 Opus 5.5 运行都失败之后，才使用 Fable 5.2。默认的评审小组是 Fable 5.2 / Opus 5.5 / Gemini 4 Neon。这些都可以用 [`/pstack-setup`](../../pstack-setup/SKILL.md) 更改。

## 用法

在任务开始时使用 [`/pstack-poteto-mode`](../../pstack-poteto-mode/SKILL.md)。它读取你的请求，从一组 playbook 中挑选，并在步骤需要时运行其他 skill。

在输入任务之前，先从 `/` 菜单选中 `/pstack-poteto-mode`，这样 Cursor 会把 skill 附加到这条消息上。

### 直接用 [`/pstack-poteto-mode`](../../pstack-poteto-mode/SKILL.md)

这个 skill 是主要的捷径。需要 agent 做严谨的工程工作时，我都用它。它带有二十二个 playbook：

```
/pstack-poteto-mode 这个 pr 有个不明显的 bug：即使空闲，滚动位置也会每 750ms 漂移一次。
先复现，再修复并验证。
```

```
/pstack-poteto-mode 我去睡了。即使 ci 偶尔失败也把这个栈落地。早上之前我要看到全部合并。
```

<details>
<summary>二十二个 playbook</summary>

| Playbook | 用途 |
|---|---|
| [调查](../../pstack-poteto-mode/playbooks/investigation.md) | 只读的问题：X 怎么工作，Y 为什么这样造，我们确定吗。 |
| [修 bug](../../pstack-poteto-mode/playbooks/bug-fix.md) | 复现缺陷，找到根因，用运行时证据修复。 |
| [性能问题](../../pstack-poteto-mode/playbooks/perf-issue.md) | 追踪测得的慢，并对照基线改进。 |
| [爬山优化](../../pstack-poteto-mode/playbooks/hillclimb.md) | 朝着目标对一个指标做持续、科学的改进：循环检验假设，测量前后，每个被接受的改进一个提交。 |
| [运行时取证](../../pstack-poteto-mode/playbooks/runtime-forensics.md) | 通过插桩诊断实时症状（泄漏、空闲时 CPU 空转、画面故障）。 |
| [Trace 取证](../../pstack-poteto-mode/playbooks/trace-forensics.md) | 诊断已采集的性能分析产物（cpuprofile、trace、spindump、堆快照）。 |
| [功能开发](../../pstack-poteto-mode/playbooks/feature.md) | 新增或改变的行为，从命名好的数据形状开始构建。 |
| [重构](../../pstack-poteto-mode/playbooks/refactoring.md) | 保持行为不变地改变结构或形状。 |
| [原型](../../pstack-poteto-mode/playbooks/prototype.md) | 用完即弃的草图，低成本地做出设计或行为决定，或通过观察来定论需要实测的分叉。 |
| [视觉一致](../../pstack-poteto-mode/playbooks/visual-parity.md) | 两个实现之间像素级的 UI 等价。 |
| [编写 skill](../../pstack-poteto-mode/playbooks/authoring-a-skill.md) | 编写或编辑 SKILL.md。 |
| [评测](../../pstack-poteto-mode/playbooks/eval.md) | 以盲测检验 skill 或提示词的改动如何影响 agent 行为。 |
| [照看 PR](../../pstack-poteto-mode/playbooks/babysit.md) | 把一个 PR 或一个栈推进到可合并：冲突、评审线程、CI。 |
| [发布](../../pstack-poteto-mode/playbooks/shipping.md) | 独立验证全绿的栈，然后自底向上落地连续的已验证段，默认通过 GitHub，可用时通过 Origin。 |
| [自主运行](../../pstack-poteto-mode/playbooks/autonomous-run.md) | 不停地把一项长任务推进到完成。 |
| [全自动驾驶](../../pstack-poteto-mode/playbooks/autopilot-full.md) | 把相互独立的 PR 一直推进到合并，每个 PR 一个所有者。蜂群验证每个代码就绪的 head，之后对补丁的每次改动都重新检查。 |
| [自动驾驶栈](../../pstack-poteto-mode/playbooks/autopilot-stack.md) | 不合并的全自动驾驶。构建并验证 PR，由操作者评审和落地；只有当一个 PR 建立在另一个之上时才堆叠。 |
| [接手会话](../../pstack-poteto-mode/playbooks/session-pickup.md) | 恢复或接管前一个 agent 进行中的工作。 |
| [安全暂停](../../pstack-poteto-mode/playbooks/pause-safely.md) | 干净地中止进行中的工作，以便之后恢复。 |
| [多阶段计划](../../pstack-poteto-mode/playbooks/multi-phase-plan.md) | 跨阶段或堆叠 PR 的工作。 |
| [worktree 清理](../../pstack-poteto-mode/playbooks/worktree-cleanup.md) | 清除已合并或废弃的 worktree 和过时的 iOS 模拟器来回收磁盘，有安全关卡。 |
| [开 PR](../../pstack-poteto-mode/playbooks/opening-a-pr.md) | 从小而有序的提交打开可评审的 PR，使用 Conventional Commits 标题和简报式正文。在其他每个 playbook 的末尾调用。 |

</details>

调用之后，它会：

1. 把任务匹配到一个 [playbook](../../pstack-poteto-mode/playbooks/)，并打开待办列表，最前面的条目就是原样复制进来的步骤。
2. 在步骤触发时路由到其他 skill。
3. 写出没有套话的回复，从使用者和维护者的角度来讲。

完整的规则和 playbook 见 [`pstack-poteto-mode/SKILL.md`](../../pstack-poteto-mode/SKILL.md)。

想让 [`/pstack-poteto-mode`](../../pstack-poteto-mode/SKILL.md) 跨轮次保持开启，从 `/` 菜单选中它，然后按 Option+Enter（Mac）或 Alt+Enter（Windows），而不是 Enter。这会把它变成 [Custom Mode](https://cursor.com/docs/skills#using-a-skill-as-a-custom-mode)，Cursor 在 Agents Window 和 CLI 中提供这个功能。它在每一轮都留在上下文中，直到你退出该模式。直接按 Enter 只会附加到一条消息上。

[`/pstack-poteto-mode`](../../pstack-poteto-mode/SKILL.md) 与 Cursor 的 `/loop` 命令配合得非常好。你可以让 Cursor 工作许多个小时而不牺牲严谨。

## Skill

当某个步骤需要时，[`/pstack-poteto-mode`](../../pstack-poteto-mode/SKILL.md) 会替你运行其中大多数（`pstack-why`、`pstack-architect`、`pstack-arena`、`pstack-swarm`、`pstack-interrogate`、`pstack-unslop`、`pstack-no-comments`、`pstack-technical-writing`、`pstack-tdd` 以及各条原则）。下表用于你想直接使用某一个的时候：

```
/pstack-how 我们怎么取消运行？查找每个要取消的运行时有没有 n+1？
```

```
/pstack-interrogate 评审这个 pr。
```

<details>
<summary>全部 skill</summary>

| Skill | 何时使用 |
|---|---|
| [`/pstack-poteto-mode`](../../pstack-poteto-mode/SKILL.md) | 任何非琐碎任务的默认入口。 |
| [`/pstack-poteto-help`](../../pstack-poteto-help/SKILL.md) | 你刚接触 pstack，或不确定哪个 skill、playbook 或原则合适。它弄清你想做什么，回答那一部分，并给你一条可以输入的提示词。只在你输入命令时运行。 |
| [`/pstack-in-your-own-words`](../../pstack-in-your-own-words/SKILL.md) | 你想让 agent 在开始之前复述你的目标和问题。只在你输入命令时运行。 |
| [`/pstack-sharpen`](../../pstack-sharpen/SKILL.md) | 你想在发送之前把提示词改得更深，而不是更大：顶尖专业人士会做而你没有要求的事、他们会从什么原始材料开始、他们的方法和工具，以及能证明结果正确的外部检查。它交回重写后的提示词，要求 agent 对实验能定论的选择做原型，把产品和偏好选择留给你。它不执行任务。只在你输入命令时运行。 |
| [`/pstack-reframe`](../../pstack-reframe/SKILL.md) | 你说不出自己在构建的东西叫什么，所以没法清楚地向 agent 提要求。它从你的文件和你自己的话出发。如果描述可能对应不止一个问题，就列出可能的两三个，以及区分它们的迹象，并选出最可能的。然后给出 8 到 12 个专业术语，按会在多大程度上改变你要构建的东西排序，每个都对应你描述中的某一部分，以及一个链接已核对的真实项目。它还从 2 到 3 个以别的名字解决过同一问题的相邻领域借用术语，说明每个类比在哪里失效，然后用新词重写你的描述。只在你输入命令时运行。 |
| [`/pstack-how`](../../pstack-how/SKILL.md) | 你想走读某个子系统如何工作。 |
| [`/pstack-why`](../../pstack-why/SKILL.md) | 你想知道某样东西为什么这样造。它从记录而不是代码中找答案：引入它及其后每次改动的提交和 PR 讨论，线索不足时再看其他来源。它引用作者写过的内容，标明自己的推断，并说明记录没有回答什么。 |
| [`/pstack-recall`](../../pstack-recall/SKILL.md) | 你要开始或恢复工作，想从自己的聊天历史和共享记录中重建某个主题的近期上下文，得到一份紧凑的现状简报。 |
| [`/pstack-ketchup`](../../pstack-ketchup/SKILL.md) | 你想用大白话和小图了解这个聊天自你上一条消息以来的变化，每件等着你的事都列出来，并且只看回复就能决定，即使回复因此变长。 |
| [`/pstack-ketchup-video`](../../pstack-ketchup-video/SKILL.md) | 你想以带字幕的幻灯片短视频形式跟上进度，等着你的决定以文字放在下面。 |
| [`/pstack-blast-radius`](../../pstack-blast-radius/SKILL.md) | 你有一项看起来很小的改动，想知道它还可能弄坏什么，并通过运行代码（而不是断言）证明它安全所依赖的那个事实。 |
| [`/pstack-architect`](../../pstack-architect/SKILL.md) | 你将要写跨越函数边界的代码，想先定下调用方的用法、类型和模块形状。 |
| [`/pstack-arena`](../../pstack-arena/SKILL.md) | 你想对同一件事并行尝试 N 次，再取每次中最好的部分。 |
| [`/pstack-swarm`](../../pstack-swarm/SKILL.md) | 你想让 N 个 worker 并行处理不同切片或竞速，然后得到一份汇总报告。 |
| [`/pstack-interrogate`](../../pstack-interrogate/SKILL.md) | 你有一个 diff，想让不同的模型尝试击破它，只保留经运行证明的发现。 |
| [`/pstack-automate-me`](../../pstack-automate-me/SKILL.md) | 你想要自己的 `-mode` skill，依据你真实的工作方式起草。 |
| [`/pstack-make-bot-ui`](../../pstack-make-bot-ui/SKILL.md) | 你想要一个页面或仪表盘，其按钮能通过 webhook 唤醒 Grok Bot，包括发送密钥的交接和 Tailscale。 |
| [`/pstack-setup`](../../pstack-setup/SKILL.md) | 你想为每个角色选择 pstack 使用的模型。它检测你的模型并写入配置规则。 |
| [`/pstack-reflect`](../../pstack-reflect/SKILL.md) | 一项长任务落地了，你想把做法记录为对 skill 的编辑。 |
| [`/pstack-correct`](../../pstack-correct/SKILL.md) | 你总在纠正 agent 的同样错误。它从历史中挖掘错误类别，在可行的最高层级修复每一类（先是架构，然后是类型、lint 和 CI，然后是测试，文档放最后），并维护一张表，把每条规则与强制执行它的东西配对。 |
| [`/pstack-no-prose`](../../pstack-no-prose/SKILL.md) | 你想削减面向 agent 的 markdown 膨胀。它盘点文档、规则和 skill，用代码、类型、lint 或测试替换可强制执行的声明，删除死文字，并丢弃没有通过盲测消融的剩余文字。 |
| [`/pstack-teach`](../../pstack-teach/SKILL.md) | 你想真正理解一项改动或子系统，而不只是得到摘要。它运行 how 和 why，编织成一份平实的讲解，一张图一张图地搭起来。 |
| [`/pstack-tdd`](../../pstack-tdd/SKILL.md) | 你在修 bug，且有便宜的本地测试路径。先写失败的测试，再修复。 |
| [`/pstack-benchmark-checklist`](../../pstack-benchmark-checklist/SKILL.md) | 你运行了基准测试，或测得了加速或回退。在你汇报或依据它行动之前审查这个数字（瓶颈、调优、错误、重复运行、端到端相关性）。 |
| [`/pstack-no-comments`](../../pstack-no-comments/SKILL.md) | 在评审之前去除注释；启动 Comment Sicko，修复被采纳的发现，并为声称存在的约束提供编码方案。 |
| [`/pstack-typescript-best-practices`](../../pstack-typescript-best-practices/SKILL.md) | 你在读取或编辑 TypeScript。它把“类型系统纪律”原则落实为语法。 |
| [`/pstack-figure-it-out`](../../pstack-figure-it-out/SKILL.md) | 没有合适的自带 playbook。为任务设计一份严谨、可审计的 playbook。 |
| [`/pstack-show-me-your-work`](../../pstack-show-me-your-work/SKILL.md) | 你想要一条可评审的决策轨迹。把决策记录到可以提交的 TSV 中。 |
| [`/pstack-create-verification-skill`](../../pstack-create-verification-skill/SKILL.md) | 你的项目没有脚本化手段证明应用行为。它生成带功能地图的项目本地验证 skill，适用于任何语言或平台。 |
| [`/pstack-maintain-verification-skill`](../../pstack-maintain-verification-skill/SKILL.md) | 你的验证 skill 的功能地图已与应用脱节。一轮源码阅读加一次真实运行，最多产出一个只含已证实修正的 PR。 |
| [`/pstack-create-formal-verification-skill`](../../pstack-create-formal-verification-skill/SKILL.md) | 测试触及不到会击破竞态、重试、状态机、解析器或 unsafe 代码的情形。它用合适的工具验证一个性质，并生成项目本地 skill，在每次改动时重新检查。 |
| [`/pstack-maintain-formal-verification-skill`](../../pstack-maintain-formal-verification-skill/SKILL.md) | 形式化验证所覆盖的代码自上次检查以来有变化。它更新模型、框架或性质以匹配代码，重跑，并说明每个失败是验证的漂移还是代码的 bug。 |
| [`/pstack-statechart`](../../pstack-statechart/SKILL.md) | 负责某个行为或证明的人需要看到它，而不是读规格。它检查 TLA+ 模型或 Lean 4 证明，画成 Mermaid，标出每处规则违反或未证明的缺口，并给出到达每一处的最短路径。 |
| [`/pstack-unslop`](../../pstack-unslop/SKILL.md) | 你在清理文字。它去除 AI 痕迹。 |
| [`/pstack-bro`](../../pstack-bro/SKILL.md) | 你想用大白话重述上一条消息，没有术语。 |
| [`/pstack-technical-writing`](../../pstack-technical-writing/SKILL.md) | 用于文档、RFC、README、PR 描述和提交信息的分层文档标准（Diátaxis + Google 开发者风格 + STE + Global English）。 |

</details>

### 示例

多数时候我在任务开始时输入 [`/pstack-poteto-mode`](../../pstack-poteto-mode/SKILL.md)，让它路由到某个 playbook。其他 skill 在步骤需要时触发。有几个我会直接使用。

<details>
<summary>全部示例</summary>

```
修 bug：      /pstack-poteto-mode 这个 pr 有个不明显的 bug：即使空闲，滚动也会每 750ms 漂移。
              先复现，再修复并验证。
性能：        /pstack-poteto-mode 即使做了虚拟化，大列表加载仍要一两秒。跑一次 cpu trace，
              告诉我为什么。
功能：        /pstack-poteto-mode 在功能开关后面做一个小功能。验证它真的能用。
原型：        /pstack-poteto-mode 做两个 markdown 渲染器的原型让我比较。每个启动一个 agent。
多阶段：      /pstack-poteto-mode 把这些 skill 作为插件开源。不泄漏任何内部内容，在临时目录
              工作，先给我看依赖图。
通宵运行：    /pstack-poteto-mode 我去睡了。即使 ci 偶尔失败也把这个栈落地。早上之前我要看到
              全部合并。
照看 PR：     /pstack-poteto-mode 看看 pr 123。还有什么没处理的吗？
视觉一致：    /pstack-poteto-mode 这个开关打开时行距太高。第二张图是正确的。复现并修到一致。
自己想办法：  /pstack-poteto-mode 我要离开一下。把每个调用方从同步 store 迁移到新的异步 store，
              行为保持一致。回来时我想能相信它做对了。
how：         /pstack-how 我们怎么取消运行？查找每个要取消的运行时有没有 n+1？
why：         /pstack-why 这个功能开关为什么还没打开？
architect：   把这套插桩设计成高信号、没有误报。先 /pstack-architect。
arena：       /pstack-arena 把我的提示词原样放进竞技场。我想拿他们的提案和你的比较。
swarm：       /pstack-swarm 用各自的 check.sh 检查 packages/ 下的每个包。每个包一个 worker。
              一份报告。
interrogate： /pstack-interrogate 评审这个 pr。
tdd：         /pstack-tdd 实现
unslop：      用 /pstack-unslop 把新改动去掉套话并收紧。
reflect：     /pstack-reflect 这花的时间太长了。把我们学到的记下来，让下次运行不再重复。
correct：     /pstack-correct
no-prose：    /pstack-no-prose
决策日志：    /pstack-show-me-your-work 保留一条决策轨迹，我回来后评审。
automate-me： /pstack-automate-me
帮助：        /pstack-poteto-help 我该用哪个 skill 评审这个分支？
```

</details>

## `poteto-agent` 与 Comment Sicko 子 agent

[`/pstack-poteto-mode`](../../pstack-poteto-mode/SKILL.md) 在收到它的那个聊天中运行。playbook、待办列表和每次子 agent 启动都归那个聊天所有。

pstack 还提供 [`poteto-agent`](../../pstack-poteto-mode/references/poteto-agent.md)，用来包装运行期间启动的被委派者。它在做任何工作之前会完整阅读 `pstack-poteto-mode`，包括其中的原则索引。改用 `generalPurpose` 而不读这些内容会导致漂移。不要用 `poteto-agent` 来运行 playbook 本身。

pstack 还提供 [Comment Sicko](../../pstack-no-comments/references/comment-sicko.md)，一个只读的注释评审者。通常通过 [`/pstack-no-comments`](../../pstack-no-comments/SKILL.md) 调用，而不是直接调用。

上游插件会把这两个注册为 `subagent_type`。本中文包以参考文件的形式附带它们，宿主没有注册对应类型时，启动通用子 agent 并让它先读该文件。

## 原则

二十四个简短的 skill，每个一条原则。`pstack-poteto-mode` 内联了它们的索引，并在任务开始时阅读。独立文件的作用是让其他 skill 能按名称引用某条原则，也让索引能指向每条的完整规则。

<details>
<summary>全部二十四条原则</summary>

| 原则 | 分组 | 规则 |
|---|---|---|
| [懒惰协议](../../pstack-principle-laziness-protocol/SKILL.md) | 核心 | 倾向于删除，以及能解决问题的最小改动。 |
| [基础思维](../../pstack-principle-foundational-thinking/SKILL.md) | 核心 | 写逻辑之前先选定核心类型和数据结构，安排脚手架与功能的先后，追问并发参与者共享了什么。数据结构定对，下游代码就会显而易见。 |
| [从第一性原理重新设计](../../pstack-principle-redesign-from-first-principles/SKILL.md) | 核心 | 像这个需求从第一天起就是基础假设那样重新设计，而不是硬拴上去。 |
| [质疑前提](../../pstack-principle-attack-the-premise/SKILL.md) | 核心 | 两个或更多基于同一前提的修复都没通过同一道关卡时，先把前提写下来并直接检验，再写下一个修复。 |
| [先减后加](../../pstack-principle-subtract-before-you-add/SKILL.md) | 核心 | 先移除累赘、多余的校验器和残留引用，再在更简单的基础上构建。 |
| [最小化读者负担](../../pstack-principle-minimize-reader-load/SKILL.md) | 核心 | 数一数从问题到答案的层数和读者脑中的隐藏状态；折叠只有一个调用方的包装，缩小可变范围。 |
| [以结果为导向的执行](../../pstack-principle-outcome-oriented-execution/SKILL.md) | 核心 | 在有明确阶段边界的重写和迁移中向目标架构收敛，不用一次性的兼容代码维持平滑的中间状态。 |
| [体验优先](../../pstack-principle-experience-first/SKILL.md) | 核心 | 优先选择用户的愉悦，而不是实现上的方便；宁可少而精，不要多而糙。 |
| [穷尽设计空间](../../pstack-principle-exhaust-the-design-space/SKILL.md) | 核心 | 先做 2 到 3 个相互竞争的原型，并排比较，再做决定。 |
| [先造杠杆](../../pstack-principle-build-the-lever/SKILL.md) | 核心 | 任何非琐碎的工作，都造能完成或证明它的工具，不要手工做。工具就是评审者可以重跑的产物。 |
| [为领域建模](../../pstack-principle-model-the-domain/SKILL.md) | 架构 | 把领域编码进结构，而不是散落的条件判断。 |
| [边界纪律](../../pstack-principle-boundary-discipline/SKILL.md) | 架构 | 把防护集中在系统边界，信任内部类型，业务逻辑放在纯函数里。 |
| [类型系统纪律](../../pstack-principle-type-system-discipline/SKILL.md) | 架构 | 让非法状态无法表示，给语义原始类型加品牌，在边界解析外部数据，穷尽变体，从权威 schema 派生类型。 |
| [让操作幂等](../../pstack-principle-make-operations-idempotent/SKILL.md) | 架构 | 无论之前的运行完成了多少，都收敛到同一个最终状态。 |
| [先迁移调用方，再删除旧 API](../../pstack-principle-migrate-callers-then-delete-legacy-apis/SKILL.md) | 架构 | 在同一批改动里迁移调用方并删除旧 API，不保留兼容层。 |
| [先分离，再串行化共享状态](../../pstack-principle-separate-before-serializing-shared-state/SKILL.md) | 架构 | 先消除共享；只有当单一共享写入方确实是不变量时，才用结构手段串行化。 |
| [证明它能用](../../pstack-principle-prove-it-works/SKILL.md) | 验证 | 宣布完成之前对照真实产物验证，而不是代理指标、自我报告或“能编译”。 |
| [修复根因](../../pstack-principle-fix-root-causes/SKILL.md) | 验证 | 把每个症状追溯到系统第一次出错的地方，并在那里修复。只有当防护所处理的状态合法时，加防护才算修复。 |
| [把工作排成可验证的单元](../../pstack-principle-sequence-verifiable-units/SKILL.md) | 验证 | 把多步骤工作拆成每个都以可验证状态结束的小单元，检查一个再做下一个，并让交付顺序向评审者证明工作正确。 |
| [测试行为，而不是实现](../../pstack-principle-test-behavior-not-implementation/SKILL.md) | 验证 | 断言代码使用者能观察到的东西，让测试在行为被破坏时失败，在只有内部实现变化时继续通过。 |
| [解释数字](../../pstack-principle-explain-the-number/SKILL.md) | 验证 | 信任、汇报或依据测得的数字行动之前，找出限制它的因素，并排除它测到了别的东西。 |
| [保护上下文窗口](../../pstack-principle-guard-the-context-window/SKILL.md) | 委派 | 把大块内容交给子 agent，主线程只保留摘要。 |
| [绝不卡在等人上](../../pstack-principle-never-block-on-the-human/SKILL.md) | 委派 | 继续推进，呈现结果，让人事后纠偏；只有不可逆的动作才需要确认。 |
| [把教训编码进结构](../../pstack-principle-encode-lessons-in-structure/SKILL.md) | 元 | 把规则编码成 lint、元数据标志、运行时检查或脚本，而不是更多文字。 |

</details>

## 不包含在内

`pstack-poteto-mode` 引用了、但没有附带的东西：

- `/deslop` 和 `deslop` skill 随 `cursor-team-kit` 插件提供。
- `control-cli`（用于 CLI 和 TUI）和 `control-ui`（用于浏览器、Electron、Web）也随 `cursor-team-kit` 提供。
- `/create-skill` 是 Cursor 内置功能。Cursor 还内置了观察 PR 的 `/autopilot`。在 `pstack-poteto-mode` 中，PR 状态类请求会转到 [照看 PR playbook](../../pstack-poteto-mode/playbooks/babysit.md)。

想要全套，就在 pstack 之外安装 `cursor-team-kit`。

## 为什么没有规划 skill？

Cursor 已经有很好的 Plan Mode，与 pstack 配合得很好。但就我个人而言，我不相信规划。最好的规格就是代码。如果你确实想做计划，[`/pstack-poteto-mode`](../../pstack-poteto-mode/SKILL.md) 可以胜任，但它不是默认行为。

## 把它变成你自己的

`pstack-poteto-mode` 是我的风格。你想要的未必正好是这样。

输入 [`/pstack-automate-me`](../../pstack-automate-me/SKILL.md)。它挖掘你近期的会话记录，依据你真实的工作方式起草一个 `<你的名字>-mode` skill，底层仍通过 pstack 路由。你保留 pstack 作为基础，并在 `pstack-poteto-mode` 之外拥有自己的路由 skill。

模型也可以配置。输入 [`/pstack-setup`](../../pstack-setup/SKILL.md)。它检测你能访问的模型，并写入一条始终应用的小规则，把每个角色（代码、判断、评审小组）映射到模型。每个 skill 都会读取它，规则不存在时回退到合理的默认值，所以你只需覆盖想改的部分。

默认值改变之后，在改变之前写入的规则仍会锁定旧默认值，直到你再次运行 [`/pstack-setup`](../../pstack-setup/SKILL.md)。那次运行会替换它认得的旧默认值，并保留模型与默认值不同的其他角色。要去掉它不认得的锁定，先删除该角色的行或整个文件。

## 自动化

上游 pstack 还附带一个休眠的 [benny 自动化包](https://github.com/cursor/plugins/tree/main/pstack/automations/benny)。benny 对 Slack 上的问题反馈做分诊，然后用真实的 UI 证据复现并修复已确认的 bug。它依赖 Cursor Automations，只能在 Cursor 中使用，本中文包没有收录。

## 许可证

MIT。原始版权声明见 [`LICENSE`](../LICENSE)。
