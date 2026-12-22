# 写代码之前先设计

面对困难的设计，只尝试一次就会锁定模型想到的第一个形状。`/pstack-architect` 在实现之前定下类型和边界。`/pstack-arena` 对同一份说明做多次尝试，并合并最好的部分。`/pstack-interrogate` 让其他模型尝试击破结果。如果工作是覆盖而不是设计综合，`/pstack-swarm` 会分发切片或竞速，并汇总它们的结果。

两个最常见的设计错误，是接受 agent 的第一个设计，以及打磨没有经过代码检验的计划。这一页两个都解决。你通过代码来规划。原型回答未决问题，README 或教程设定目标，书面计划放在最后。

![三个机器人在各自的桌上起草相互竞争的桥梁模型，上方是 /architect、/arena 和 /interrogate 面板，一个拿着写字板的评委机器人带着怀疑检查。](https://raw.githubusercontent.com/cursor/plugins/main/pstack/docs/guide/images/design.jpg)

## 用 `/pstack-architect` 定下形状

```text
/pstack-architect 写任何代码之前先设计导入流水线。我最在意调用方怎么使用它。
```

[`/pstack-architect`](../../../pstack-architect/SKILL.md) 先追踪改动触及的每一个系统。然后勾勒两种不同的形状，各自包含类型、签名和模块边界，选出满足以下条件的那一个：每份状态只有一个所有者，每项任务只有一种做法，调用方需要知道的最少。设计规模大或有争议时，它会运行 `/pstack-arena`，而不是独自勾勒。如果你想在有任何代码之前看到设计，就在提示词里说明。

代码开始之后，设计并非神圣不可侵犯。如果同样的变通反复出现，`/pstack-architect` 会重新设计，而不是绕着它打补丁。

## 用 `/pstack-arena` 分发多次尝试

```text
/pstack-arena 把我的提示词原样放进竞技场。我想拿他们的提案和你的比较。
```

[`/pstack-arena`](../../../pstack-arena/SKILL.md) 是底层的通用工具。N 个子 agent 并行尝试同一份设计或代码说明，各自写入自己的 worktree 或目录。来自不同模型厂商的只读评委按评分标准给每个候选者打分。没有其他厂商的模型可运行时，协调者跳过评委，自己选定基础。协调者从头到尾阅读每个候选者，选定一个基础，嫁接落选者最好的想法，并验证结果。

```mermaid
flowchart LR
    A[一项任务] --> B[已配置的小组]
    B --> C[候选者 1]
    B --> D[候选者 2]
    B --> E[候选者 N]
    C --> F[交叉评委]
    D --> F
    E --> F
    F --> G[选定基础]
    G --> H[嫁接最好的部分]
    H --> I[验证]
```

小组来自你的 [`/pstack-setup`](../../../pstack-setup/SKILL.md) 配置，你可以按任务调整。决定重要时多要几个候选者，不重要时少要几个：

```text
/pstack-arena 这个，5 个候选者。缓存键的格式以后很难改。
```

## 用 `/pstack-swarm` 覆盖切片和竞速

```text
/pstack-swarm 用各自的 check.sh 检查 packages/ 下的每个包。每个包一个 worker。一份报告。
```

[`/pstack-swarm`](../../../pstack-swarm/SKILL.md) 把 N 个 worker 分发到独立的切片、覆盖矩阵、检验泳道、探索分区或声明好的竞速组。每个 worker 都有自己的范围和检查，然后报告 `PASS`、`ISSUES` 或 `BLOCKED`。父级等待这些 worker，返回一份紧凑的报告，包含任何缺口或缺席。

当并行能换来覆盖，或能让独立的检查竞速时使用它。`/pstack-arena` 给每个 worker 同一份设计或代码说明，然后选定基础并嫁接最好的部分。`/pstack-swarm` 覆盖切片，或按预先声明的选择规则运行竞速。它不使用选定基础和嫁接的那套仪式。

## 用 `/pstack-interrogate` 击破它

```text
/pstack-interrogate 整个分支，但要带着怀疑。除非是真实的 bug 或回退，否则不要挑小毛病。
```

[`/pstack-interrogate`](../../../pstack-interrogate/SKILL.md) 把改动及其意图交给已配置模型上的对抗者，每个都尝试用在真实代码上的运行来击破它。不同的对抗者会找到不同的失败。只有重跑其命令显示出违背意图的失败时，发现才会保留。报告列出每个经过验证的发现以及找到它的对抗者，然后是每个对抗者丢弃了什么及原因，不应用任何修改。

“丢弃”列表也要读。你可以推翻结论。

## 做原型，不要争论

绝不接受第一个设计。要求多做几个，从看得见的证据中挑选：

```text
/pstack-poteto-mode 为新的下拉菜单做几个原型方案。截图或录视频让我比较。
```

[原型 playbook](../../../pstack-poteto-mode/playbooks/prototype.md) 在临时目录中构建用完即弃的草图，把各个变体放在一个切换器后面，逐个操作，并采集截图或时间。它对行为和算法也有效，不只是 UI。原型就是用代码做规划。它们让 agent 通过运行来回答自己的未决问题，而不是问你，也为你想不到的选项留出空间。

同样的想法可以放大到真正的设计。把 `/pstack-architect` 与原型搭配，并保留一道评审关卡：

```text
/pstack-poteto-mode 我们需要对外部 webhook 限流。先用 /pstack-architect 设计，用原型回答未决问题。继续之前让我评审。
```

不要把对抗者花在抽象的计划上。`/pstack-interrogate` 会丢弃每个没有经运行证明的发现，所以背后没有代码的计划没有多少可供击破的东西。让原型解决问题，然后评审构建出来的东西。

## 共享代码先写 README

对其他代码会使用的包或 API，从用户会读的文档开始：

```text
/pstack-poteto-mode 先写一份教程，讲我会怎样使用新的配置包。然后用 /pstack-teach 告诉我它为什么比现在的好。
```

先写教程会迫使你采用调用方的视角。你向假想的用户描述 API，再回头写实现。文档也成了 agent 用来核对自己工作的具体目标。文档本身重要时，点名 [`/pstack-technical-writing`](../../../pstack-technical-writing/SKILL.md)，让教程始终是教程，而不是同时漂移成参考和解释。

## 设计敲定之后再计划

pstack 有意不提供规划 skill。确实想要书面计划时，在设计敲定之后提出：

```text
/pstack-poteto-mode 把这个设计变成计划。小而可验证的 PR，每个都有自己的验证步骤。
```

[多阶段计划 playbook](../../../pstack-poteto-mode/playbooks/multi-phase-plan.md) 用原型解决剩余的未决问题，然后为每个 PR 写一节，每节都以改动有效的证明结束。单有通过的测试套件不算这样的证明。计划就是交付物。playbook 不实现它，只有你说开始才执行。

做迁移时，在提示词里写明标准：

```text
/pstack-poteto-mode 计划把我们的 ui 库迁移到新的样式系统。小而可验证的 PR，每个都有视觉回归检查。结果必须与原来完全一致，bug 也包括在内。
```

“bug 也包括在内”防止迁移途中悄悄修东西，否则新旧输出就无法比较。对持续多日的项目，可以把计划暂时提交进仓库，让其他 agent 看到进行中的工作。工作落地后删除它。

## 一项任务值得多少设计工作？

你可能想知道是否每项改动都需要这些。不需要。大多数改动一样都不需要。大致的阶梯：

- 一项你不放心的、已完成的小改动，只需要 `/pstack-interrogate`。
- 跨越函数边界或转移归属的改动，值得用 `/pstack-architect`；设计规模大或有争议时，它会带上 `/pstack-arena`。
- 独立尝试能有帮助的单独决定，例如命名、格式或算法，直接用 `/pstack-arena`。
- 覆盖矩阵、一组并行检查，或有声明好的分组的竞速，用 `/pstack-swarm`。
- 运行一下就能回答的未决问题，例如布局、时序或做法，做原型，不要争论。
- 有争议且难以撤销的设计，用 `/pstack-architect`，发布之前再用 `/pstack-interrogate`。
- 跨多个 PR 的工作，在设计敲定之后写计划。

`/pstack-poteto-mode` 已经应用了这个阶梯。跨边界的工作会自行触发 `/pstack-architect`，所以主要在想要比默认更多或更少的审视时，才直接使用它们。

下一页：[构建并清理改动](./05-build-and-clean.md)。
