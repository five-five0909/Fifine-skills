# 把它变成你自己的

pstack-poteto-mode 是一个人的风格。它底层的 playbook、路由和模型角色，与你的风格同样合拍。这一页讲解如何生成个人 mode、记录一次会话的教训、修好仓库让 agent 不再重复错误、修剪面向 agent 的文字、编写聚焦的 skill，以及在信任一项 skill 改动之前测试它。

从比你想象中更小的规模开始。第一天不需要很多 skill，甚至不需要这一整套。平实地写提示词，观察 agent 在哪里失败，同样的失败出现两次时，再加一个 skill 或检查。

## 用 `/pstack-automate-me` 生成你自己的 mode

```text
/pstack-automate-me
```

你不需要描述自己的风格，因为 [`/pstack-automate-me`](../../../pstack-automate-me/SKILL.md) 会从你的历史中读出来。它挖掘当前工作区的近期会话记录，寻找反复出现的偏好，涉及你喜欢的回复方式、委派、验证、代码、行文和流程，然后问你哪些模式真的属于你。它通过 Cursor 内置的 `create-skill` 流程起草 `.cursor/skills/<你的名字>-mode/SKILL.md`，用 [`/pstack-unslop`](../../../pstack-unslop/SKILL.md) 处理草稿，并从 worktree 开 PR，让你像评审其他改动一样评审它。

习惯变化时再运行一次：

```text
/pstack-automate-me 用上次编辑以来的所有内容更新我的 mode skill
```

更新模式只挖掘 skill 上次改动以来的历史。它保留你没有否定过的规则，修订有新证据的规则，只为新模式添加章节。

## 用 `/pstack-reflect` 记录一次会话的教训

刚完成一项让你学到东西的任务之后，运行：

```text
/pstack-reflect 这花的时间实在太长了。把我们学到的记下来，让下次运行不再重复。
```

[`/pstack-reflect`](../../../pstack-reflect/SKILL.md) 阅读会话记录，只保留会改变未来 agent 工作方式的教训，并把提议分为“采纳”“拒绝”和“积压”。在改动任何 skill 之前，它会等待你的批准。只有会改变未来决定的提议才批准。一次奇怪的会话是轶事，不是规则。

## 用 `/pstack-correct` 修好环境

当你一再为同样的错误纠正 agent 时，修复应当落在仓库里，而不是你的下一条提示词里。按牢靠程度给选项排序：

1. 用架构或更好的数据结构让错误不可能发生。
2. 用类型，或用错误信息会指出修法的 lint 或 CI 检查来阻止它。
3. 用测试抓住它。
4. 写成文档或 agent 规则。agent 跳过规则时什么也不会失败，所以放在最后。

人工评审不在列表上。每个 PR 都要评审者抓同样的错误，正是这里要解决的问题。[`/pstack-correct`](../../../pstack-correct/SKILL.md) 来做这项工作：

```text
/pstack-correct agent 总是直接调用数据库客户端，而不经过 repository 层
```

它阅读近期的提交、回退、评审意见，以及解释变通做法的注释，然后把错误归成类别。一个类别发生过两次才算数。它每类一个提交地修复最频繁的几类，使用可行的最高层级，并证明每项新检查都会在真实的历史错误上失败。它还在 agent 指令文件里维护一张表，把每条规则与强制执行它的东西配对，这样没有东西强制执行的规则就会显现为重复。回复列出每个类别及其证据、选择的层级，以及更高的层级为什么行不通。

不带参数运行，它会自己从历史中找出类别。`/pstack-reflect` 和 `/pstack-correct` 有所分工。`/pstack-reflect` 从一次会话中改进 skill。`/pstack-correct` 改变仓库，让某类错误不会再来。当修复是一个新边界时，与 `/pstack-architect` 搭配。[并行运行多个项目](./07-overnight.md#并行运行多个项目)中有一条对整个仓库同时做这两件事的提示词。

## 用 `/pstack-no-prose` 修剪面向 agent 的文字

```text
/pstack-no-prose
```

[`/pstack-no-prose`](../../../pstack-no-prose/SKILL.md) 审计范围内面向 agent 的非结构化 markdown（`AGENTS.md`、`CLAUDE.md`、`.cursor/rules/**`、`.cursor/skills/**` 和架构文档），把可机械强制执行的声明编码成代码、类型、lint 或测试，并删除代码或现有检查已在强制执行的声明。如果还有文字剩下，它会按[评测 playbook](../../../pstack-poteto-mode/playbooks/eval.md) 运行三组盲测消融，并删除任何没有达到预先登记标准的文字。

`/pstack-correct` 和 `/pstack-no-prose` 有所分工。`/pstack-correct` 从反复出现的 agent 错误出发，把修复编码下来。`/pstack-no-prose` 自上而下审计现有的文档、规则和 skill，删除没有通过盲测消融的文字。

## 编写聚焦的 skill

当你已经知道要记录哪个工作流时：

```text
/pstack-poteto-mode 写一个 skill，用于验证这个仓库里的数据库迁移
```

编写 skill 会匹配[编写或修改 skill playbook](../../../pstack-poteto-mode/playbooks/authoring-a-skill.md)，它经由 Cursor 内置的 `create-skill`，校验 frontmatter 和链接，并通过“开 PR”playbook 交付结果。面向 agent 的文字比给人看的文字标准更高，因为一句没有帮助的话会成为未来某个 agent 遵循的指令。让 playbook 守住这个标准，而不是随手写一个 `SKILL.md`。

有两种特殊情况有自己的生成器。必须驱动应用并证明行为的 skill 是验证 skill，所以用 [`/pstack-create-verification-skill`](../../../pstack-create-verification-skill/SKILL.md) 和 [`/pstack-maintain-verification-skill`](../../../pstack-maintain-verification-skill/SKILL.md)。用模型检查器、证明或其他验证器检查代码性质的 skill 是形式化验证 skill，所以用 [`/pstack-create-formal-verification-skill`](../../../pstack-create-formal-verification-skill/SKILL.md) 和 [`/pstack-maintain-formal-verification-skill`](../../../pstack-maintain-formal-verification-skill/SKILL.md)。[验证并发布](./06-verify-and-ship.md#用形式化验证-skill-证明一个性质)讲解了这两种。

## 用 `/pstack-technical-writing` 按标准写文档

skill 不是你发布的唯一文字。对于文档、RFC、README、PR 描述和提交信息：

```text
/pstack-technical-writing 评审 readme 的改动
```

[`/pstack-technical-writing`](../../../pstack-technical-writing/SKILL.md) 应用一套分层的标准。目标是让疲惫的工程师读第一遍就懂的文字。它先选定文档的模式（教程、操作指南、参考或解释），然后逐句处理：谁做什么，每句一个想法，没有能读出两种意思的地方。用它来评审你或 agent 刚写的东西，或在要求写文档时一开始就点名。

## 盲测一项 skill 改动

对 skill 的编辑会影响未来的每个会话，所以要像对待实验那样测试它。采用别人的 skill 也一样。保留之前，先检查它是否让 agent 在你的工作上做得更好。

```text
/pstack-poteto-mode 对这项 skill 改动运行评测 playbook。两个变体用同样的任务，候选者保持盲态。
```

当某个 skill 总是失手，而你知道它应该怎么做时，在一项任务中既改又测：

```text
/pstack-poteto-mode 更新评审 skill，让它标出缺失的迁移，并评测这项改动。
```

一开始就要求评测，能让编辑保持诚实。依据一次糟糕会话写出的修复往往对那次会话过拟合，多次编辑之后 skill 就会漂移。评测会在发布之前抓住漂移。

[评测 playbook](../../../pstack-poteto-mode/playbooks/eval.md) 围绕一种失败模式构建，即观察者效应。知道自己在被评测的 agent 会表现得不同。所以候选 agent 在清理过的目录里拿到看起来自然的任务，绝不会看到“评测”或“候选”这样的词，也不知道彼此的存在。一个评委在中性标签下给所有输出打分，是否遵循链条依据每个候选者实际读过哪些文件来评判，而不是依据它的说法。

接受结论之前，亲自阅读每一份输出。如果你不同意评委，先怀疑评分标准，再怀疑自己的判断。

## 用 `/pstack-make-bot-ui` 构建 bot UI

有一个视情况使用的 skill 面向 Grok Bot 用户。[`/pstack-make-bot-ui`](../../../pstack-make-bot-ui/SKILL.md) 构建一个小页面，其按钮通过 webhook routine 唤醒 bot。例如，你可以滑动浏览评审队列，让每次滑动都要求 bot 处理那一项。webhook 的发送密钥保存在你机器上的服务器里，所以密钥绝不会到达浏览器或聊天。该 skill 还讲解如何在 Tailscale 上开放页面。

**陷阱：** 不要因为某个 skill 表现不好就在任务中途编辑它。在它自己的 PR 里修好，让任务继续。与功能工作缠在一起发布的 skill 编辑，评审看不见，也无法评测。

下一页：[做法与陷阱](./10-recipes-and-pitfalls.md)。
