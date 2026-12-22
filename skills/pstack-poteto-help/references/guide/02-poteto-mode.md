# 通过 `/pstack-poteto-mode` 分派工作

`/pstack-poteto-mode` 是正门。你给它一个目标，它匹配二十二个 playbook 中的一个，把该 playbook 的步骤复制进待办列表，并在步骤需要时调用其他 skill。在这一页，你会了解好的提示词是什么样，以及实际上需要写得多么少。

![调度员扳动道岔，让乘着轨道手摇车的机器人驶向亮灯的闸门，上方的 /poteto-mode 发车牌列着 BUG FIX、FEATURE 和 INVESTIGATION。](https://raw.githubusercontent.com/cursor/plugins/main/pstack/docs/guide/images/router.jpg)

## 你的提示词会经历什么

```mermaid
flowchart TD
    A[你的提示词] --> B[pstack-poteto-mode]
    B --> C[阅读“原则”一节]
    C --> D{匹配任务}
    D -->|只读问题| E[调查]
    D -->|缺陷| F[修 bug]
    D -->|新行为| G[功能开发]
    D -->|只改结构| H[重构]
    D -->|测得的慢| I[性能问题]
    D -->|大型工作或无匹配| J[pstack-figure-it-out]
    E --> K[验证并汇报]
    F --> K
    G --> K
    H --> K
    I --> K
    J --> K
```

图中是常见的路线。还有其他 playbook，用于对某个指标爬山优化、诊断运行时症状和已采集的 trace、原型、视觉一致、编写和评测 skill、自主运行、开 PR、把 PR 或栈照看到可合并、发布已验证的栈、以自动驾驶方式运行 PR 队列或栈、接手会话、安全暂停、多阶段计划，以及 worktree 清理。完整的一套见 [playbook 目录](../../../pstack-poteto-mode/playbooks/)。

## 说目标，不说仪式

你不需要写规格。说出哪里不对或你想要什么，再加上你已经知道的、能为 agent 节省时间的内容：

```text
/pstack-poteto-mode 重试之后用户会收到两条通知。先复现，再修复并验证。
```

这是一条“修 bug”提示词。“先复现”是真正的约束，不是客套，playbook 会遵守它。看着待办列表填满“修 bug”的步骤。

## 提示词里写什么

有用的提示词最多包含五样东西，每样一句话就够：

- **目标。** 说出哪里不对，或你想要什么。
- **完成检查。** 它必须能通过或失败。“变得更好”和“做一个小时”都不是检查。
- **你想看到的证明。** 要求真实的命令输出、流程的视频、存储值，或前后对比的数字。
- **你已经知道的。** 一个症状、一个复现步骤、一行日志或一个链接，能省去 agent 的一次搜索。
- **真正的约束。** “先复现”“先不要改任何代码”“行为零改变”和“继续之前让我评审”，每一条都会改变 agent 的做法。

下面这条提示词五样俱全：

```text
/pstack-poteto-mode 从昨天部署以来，csv 导出会丢掉最后一行。失败的任务 id 是 4812。先复现，再修复。完成的定义是 6 万行的测试数据每一行都导出。给我看前后的行数。
```

有两样东西最好不写：

- **怎么做。** 说明要达成什么，给 agent 留出余地，让它找到比你会选的更好的路。skill 列表也一样，见下面的陷阱。
- **你对原因的推测，至少一开始不要写。** 说出猜测会把搜索收窄到你所指的地方。先让 agent 重述问题，再分享你的直觉。

遇到嘈杂的反馈，例如很长的线程或含糊的 bug，把重述作为第一步：

```text
/pstack-poteto-mode 读这个线程。用你自己的话、用大白话重述背后的问题。先不要改任何代码。
```

误读会在重述中显现，那时还没有任何代码。在那里纠正，代价是一条消息，而不是一次错误的修复。如果只要重述、不需要 playbook，运行 [`/pstack-in-your-own-words`](../../../pstack-in-your-own-words/SKILL.md)。它会重述 agent 认为你的目标是什么、你想解决什么问题。

不确定提示词是否瞄准了方向时，发送之前先对它运行 [`/pstack-sharpen`](../../../pstack-sharpen/SKILL.md)：

```text
/pstack-sharpen 为 v2 配置格式写一份迁移指南。
```

agent 会说出顶尖专业人士会做而你没有要求的事、他们会从什么最原始的材料开始、会用什么方法和工具，以及除了你和 agent 之外什么能证明结果是对的。然后它重写你的提示词，要求的正是这些，更深但不更大。重写后的提示词要求 agent 对实验能定论的选择做原型，并依据观察到的结果推荐一个选项，把产品和偏好选择留给你。它不执行任务。读一读重写后的版本，然后发送，例如配合 `/pstack-poteto-mode`。

说不出自己想要什么时，先对你自己的描述和文件运行 [`/pstack-reframe`](../../../pstack-reframe/SKILL.md)：

```text
/pstack-reframe 设置页有些字段立即保存，有些要提交才保存，用户会丢失编辑。
```

agent 给出 8 到 12 个专业术语，按会在多大程度上改变你要构建的东西排序。每个都附有它所对应的描述部分、一个使用它的真实项目（链接已核对），以及它能让你向 agent 提出什么要求。它还从 2 到 3 个以别的名字解决过同一问题的相邻领域借用术语，并说明每个类比在哪里失效。然后用新词重写你的描述。发送重写后的版本，或对它运行 `/pstack-sharpen`。

## 后续要简短

当对话已经带有上下文时，提示词几乎可以缩到没有。下面这些都够用：

```text
/pstack-poteto-mode 做吧
```

```text
继续
```

```text
一直做到完成
```

简短之所以有效，是因为 playbook 保有结构，而 Custom Mode 让 `/pstack-poteto-mode` 在每一轮都留在上下文中。[配置 pstack](./01-setup.md#运行第一项任务)说明了如何启动。你的话承载意图，skill 承载严谨。

## 用“新任务”切换任务

长聊天会积累上一项任务的上下文。换话题时，说出来：

```text
/pstack-poteto-mode 新任务。弄清缓存项为什么在登出之后仍然存在。先不要改任何代码。
```

“新任务”告诉 `/pstack-poteto-mode` 重新匹配，而不是继续之前的 playbook。“先不要改任何代码”把这一次锁定为“调查”。没有这两句话，正处于“功能开发”中途的 mode 往往会把你的问题当作下一个功能步骤。

## 给并行工作各自的机器

如果在一台电脑上让多个 agent 处理同一个仓库，它们会争抢工作区、端口和构建输出。最干净的隔离是[云端子 agent](https://cursor.com/docs/subagents#cloud-subagents)。每个都有自己的虚拟机和分支，可以安装依赖、运行你的应用并录制结果视频，而不碰你的机器。在任务前输入 `/in-cloud`，或让父级聊天把工作交给云端子 agent。

工作必须留在本地时，一开始就要求使用 worktree：

```text
/pstack-poteto-mode 新任务。在全新的 worktree 中从 <base> 拉分支，然后把解析器改动移植过去。
```

每项任务都在自己的分支和 worktree 中，agent 就不会踩到彼此的文件。worktree 占用磁盘和机器资源，所以一台笔记本同时只能运行几个。[开 PR playbook](../../../pstack-poteto-mode/playbooks/opening-a-pr.md) 对代码改动本来就在 worktree 中工作，所以多数情况下，只有当特定的基础或位置重要时才需要说明。

worktree 会越积越多。磁盘紧张时，问：

```text
/pstack-poteto-mode 什么在吃我的磁盘？清掉可以安全清除的 worktree。
```

[worktree 清理 playbook](../../../pstack-poteto-mode/playbooks/worktree-cleanup.md) 按合并状态、未提交的工作，以及哪些聊天仍在触及它，给每个 worktree 分类。它只删除证据表明可以删除的，对任何含有未提交工作的都暂停等你决定。

## 让它继续运行

要离开时，说明怎样算完成，然后走开：

```text
/pstack-poteto-mode 我要离开一下。继续做，直到迁移检查报告旧调用方为零。记录你的决策。
```

你之后要评审的工作会经由 [`/pstack-figure-it-out`](../../../pstack-figure-it-out/SKILL.md) 路由，它设计这次运行的各个阶段，并保留一份 [`/pstack-show-me-your-work`](../../../pstack-show-me-your-work/SKILL.md) 决策日志。[睡觉时让工作继续](./07-overnight.md)讲解完整的通宵契约。

**陷阱：** 不要在提示词里罗列 skill（“用 /pstack-architect，然后 /pstack-arena，然后 /pstack-interrogate……”）。playbook 已经排好了它们的顺序，手写的顺序通常会打乱或漏掉 playbook 本会保留的步骤。只有想覆盖某个具体选择时才点名 skill。

完整的路由规则见 [`pstack-poteto-mode`](../../../pstack-poteto-mode/SKILL.md) 本身。

下一页：[理解代码](./03-understand.md)。
