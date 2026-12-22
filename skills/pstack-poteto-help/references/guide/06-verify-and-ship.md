# 验证结果并开 PR

“能编译”不是证据。[“证明它能用”原则](../../../pstack-principle-prove-it-works/SKILL.md)让 agent 在报告成功之前检查真实产物，而你的工作是让“真实产物”可以被检查。这一页讲解如何陈述完成条件、审查测得的数字、为应用生成验证 skill、对测试很少触及的性质做形式化验证、开 PR，以及把它推进到合并。

在大多数 agent 工作中，验证是最慢的一步，因为这一步通常在等人。让 agent 能够自己做，你就不再是瓶颈。跳过它，运行更多 agent 只会给你带来更多未经检查、需要评审的工作。

![一架原型飞机在真实的测试航线上飞行，她用秒表计时，机器人录像并核对清单；终端显示 verify: pass, evidence: captured。](https://raw.githubusercontent.com/cursor/plugins/main/pstack/docs/guide/images/verification.jpg)

## 一开始就说明完成条件

在第一条提示词里写明怎样算完成，用什么词都可以：

```text
/pstack-poteto-mode 给这个命令加上 json 输出。文本输出保持逐字节不变，json 能解析，两者都在示例项目上运行。给我看证据。
```

现在 agent 有三项可以运行的检查，而不是要去满足某种情绪。回复返回时，应当带有确切的命令和输出。如果某项检查无法运行，好的回复会说“无法下结论”。没有证据的自信回复是警告信号。

让检查与改动匹配：

- CLI 改动运行真实的命令。
- UI 改动在运行中的应用里走一遍改动的流程。必须与参考逐像素一致时，[视觉一致 playbook](../../../pstack-poteto-mode/playbooks/visual-parity.md) 对照冻结的基线对比截图，而不是靠肉眼判断。
- 解析器或迁移重放保存下来的输入。
- 性能改动比较前后的 profile。
- 存储改动读回写入的值。

要求把证明做成你能亲自检查的产物：先失败后通过的测试、前后对比的视频、trace、截图。如果修复已经合并，要求在 main 上再做一次同样的检查。产物胜过听起来合理的解释，因为你不必重放整个运行就能质疑它。

对于你不完全放心的小 diff，[`/pstack-blast-radius`](../../../pstack-blast-radius/SKILL.md) 找出它可能在别处弄坏什么。它找出让改动安全的那个事实，并通过运行代码来证明，而不是为它辩解。

## 用 `/pstack-benchmark-checklist` 审查测得的数字

前后对比的数字是最容易无意中弄错的证据。热缓存、某一边是 debug 构建，或从未在计时区间内运行的工作，都能产生令人信服的加速。在汇报或依据某个数字行动之前，输入：

```text
/pstack-benchmark-checklist 在写进 pr 之前审查这个导出加速
```

[`/pstack-benchmark-checklist`](../../../pstack-benchmark-checklist/SKILL.md) 问七个问题，每个都要求来自运行的证据：

1. 什么限制了这个数字，为什么不能再翻一倍？
2. 每一方是否都按生产环境的方式调优后运行？
3. 结果是否突破了物理极限，例如磁盘带宽或核心数？
4. 有没有出错或返回错误的输出？
5. 交替运行时能否复现，并有中位数和范围？
6. 在用户等待的端到端路径上，它重要吗？
7. 工作真的在计时区间内发生了吗？

返回的结论是更快、更慢、没有可测量的差异，或无法下结论，并附运行次数、范围和瓶颈。说不出瓶颈，或某一方没有调优时，它会说无法下结论。`/pstack-poteto-mode` 已经在“性能问题”和“爬山优化”playbook 中运行这份清单，所以当你在它们之外测量了什么，或别人的数字看起来好得不真实时，才需要自己输入。它是[“解释数字”原则](../../../pstack-principle-explain-the-number/SKILL.md)的实操形式。

## 创建项目的验证 skill

上面关于 UI 的那一条隐藏了一个真实的要求：agent 需要一种脚本化的方式来驱动你的应用。项目已经有的话，很好。没有的话，运行：

```text
/pstack-create-verification-skill
```

[`/pstack-create-verification-skill`](../../../pstack-create-verification-skill/SKILL.md) 采访的是仓库，不是你。它弄清用户接触什么，应用在本地如何启动，什么能驱动它（先找现有框架，否则用浏览器和 CDP、PTY 或普通 HTTP），什么证据能证明行为，以及两个实例能否并排运行。它只问你代码无法回答的问题。

它写入 `.cursor/skills/verify-<app>/`，即面向 agent 的指令，包含确切的“启动”“体检”“驱动”“证据”和“清理”章节，为它附带的脚本准备的“辅助工具”章节，以及 `features/` 下的功能地图，索引应用做什么、什么结果能证明每个功能可用。skill 附有一份[完整的功能地图示例](../../../pstack-create-verification-skill/references/feature-map-example/)，包含 README 索引，以及使用四个必需 H2 的每功能一个文件。交付之前，生成器会把 skill 从头到尾证明一次：启动、体检、驱动一个功能、采集证据、清理，然后确认证据在清理之后仍在。如果这次证明失败，不要使用其产出。

从此以后，“在应用中验证它”就是任何 agent 在这个仓库里都能执行的一步，不需要任何准备性的对话。想要特定形式的证明时，在提示词里点名：

```text
/pstack-poteto-mode 构建批量归档操作。用 /verify-<app> 验证你的改动，并给我视频和截图作为证明。
```

```text
/pstack-poteto-mode 用 /verify-<app> 复现这个。如果在 main 上能复现，就修好它，并给我一段视频作为证明。
```

验证 skill 可用之后，[`/pstack-swarm`](../../../pstack-swarm/SKILL.md) 可以按功能地图条目拆分一次完整检查，并汇总结果。一群验证者还能在足够大的样本上确认性能改进，或在 PR 发布之前对应用做模糊测试来找回退。

把验证 skill 当作基础设施，而不是一次性用品。提交它，让团队中的每个人和每个 agent 都以同样的方式驱动应用。然后[先造杠杆](../../../pstack-principle-build-the-lever/SKILL.md)。当 agent 总在写一次性脚本来点击应用时，要求做一个由 skill 调用的小型控制 CLI。agent 消耗的 token 更少，每次运行也变得可重复。agent 用得好的 CLI 有这些特点：

- 少数几个可组合的命令，每个都做实在的工作，而不是许多单薄的命令。
- 任何破坏性操作都有 `--dry-run` 选项。
- 子命令逐步展现功能，而不是一次全部展示。
- 错误信息说明应当怎么做。
- 内容丰富的 `--help` 文本。
- 机器可读的输出，例如 JSON。

顺便也让开发环境的搭建可重复：种子数据、测试用户，以及一条每次都以同样方式拉起环境的命令。

## 让验证 skill 保持真实

应用会变，功能地图会过时。至少每天运行一次，最好由定时自动化执行，这样谁都不必记着：

```text
/pstack-maintain-verification-skill
```

[`/pstack-maintain-verification-skill`](../../../pstack-maintain-verification-skill/SKILL.md) 审计生成的 skill：每个功能并行派一个只读源码阅读者，然后做一次驱动每个已收录功能的真实运行。它必定以三种结果之一结束。`clean` 表示完全覆盖且没有要发布的内容。`changed` 表示一个只含已证实修正的 PR，仅限于验证 skill 自己的目录。`blocked` 写明阻塞原因。它绝不编辑产品代码。如果真实运行抓到产品回退，它会汇报回退，而不是用文档编辑来掩盖。

## 用形式化验证 skill 证明一个性质

验证 skill 证明你驱动过的路径。有些 bug 存在于没有人驱动的路径上：两次重叠的重试、写到一半过期的锁、乱序到达的状态变化。测试很少触及这些情形。对这类 bug 代价高昂的代码，运行：

```text
/pstack-create-formal-verification-skill
```

[`/pstack-create-formal-verification-skill`](../../../pstack-create-formal-verification-skill/SKILL.md) 从代码中选择目标：代码做出的一项承诺，一旦被破坏就会伤害用户，而测试很少触及会破坏它的情形。它选择最合适的目标，而不是最容易验证的。也可以指定一个区域或 bug 从那里开始：

```text
/pstack-create-formal-verification-skill 任务租约和重试逻辑。一个任务绝不能同时运行两次。
```

由问题决定工具。事件是否可能以坏的顺序发生，适合用模型检查器检查小型设计模型，无论什么语言都默认用 TLA+。代码是否对每个输入都表现正确，适合用直接运行在代码上的验证器。如果你的语言没有可用的验证器，agent 会说明，并用生成的输入测试真实代码，而不是测试手写的函数模型。必须在任意规模下成立的性质可能需要证明。agent 会告诉你它选了哪个工具及原因。

它验证一个性质，并展示该性质会在代码的破坏版本上失败，因为你从未见过失败的检查什么也没证明。如果当前代码已经违反该性质，你会得到以代码词汇写成的一小串步骤作为反例。性质保持原样，所以发现就是发现。除非你要求，否则不改动产品代码。

它写出一个项目本地的 skill，告诉下一个 agent 某项改动是否触及已验证的代码、如何用一条命令运行检查，以及如何区分真实 bug 和建模错误。交付之前，生成器会在一个破坏该性质的临时改动上把这个 skill 走一遍，检查必须抓住它。交接会说明验证了什么、用了哪个工具和哪些界限、检查发现了什么，以及它没有覆盖什么。通过只覆盖模型或界限之内，不覆盖整个系统。

skill 还会记录每项检查覆盖哪些代码，以及检查上次与代码匹配的提交。绕过该 skill 的合并和重构，可能让检查在描述已不存在的代码时仍然通过。在它们之后，运行 [`/pstack-maintain-formal-verification-skill`](../../../pstack-maintain-formal-verification-skill/SKILL.md)。它依据代码更新验证，重跑，展示每项更新后的检查仍然能失败，并告诉你每个失败是验证的漂移还是代码的 bug。

## 把行为画成状态图

以模型术语写成的反例能说服你。负责该行为的产品经理或设计师需要以他们的语言看到它。运行：

```text
/pstack-statechart 用户离线编辑笔记时会看到什么
```

[`/pstack-statechart`](../../../pstack-statechart/SKILL.md) 画出用户所见内容的 Mermaid 状态图，由 TLA+ 模型生成，所以图与被检查的模型不会各自漂移。读者的规则（“离线时绝不会看到‘已同步’”）变成不变量。图会标出每个违反规则的状态，报告用读者的话给出到达它的最短路径。交接之前，agent 会在真实代码中复现每条 bug 路径，这样建模错误就不会被当作 bug 交给读者。它还能把 Lean 4 证明编译成引理依赖流程图和证明树，标出未证明的缺口、失败步骤、原生代码和自定义公理。

## 开 PR

```text
/pstack-poteto-mode 开 pr。小而有序的提交，证据写在描述里。
```

[开 PR playbook](../../../pstack-poteto-mode/playbooks/opening-a-pr.md) 在 worktree 中工作，把成果 rebase 成小而可落地的提交，清理 diff，写一份一分钟能读完的简报作为正文，并以可评审状态打开 PR。堆叠的后续 PR 胜过不断变大的分支。

## 用 Babysit 把 PR 推进到可合并

打开的 PR 会立刻开始积累阻塞。检查失败，评审者留言，主干前移。把这些琐事交给[照看 PR（Babysit）playbook](../../../pstack-poteto-mode/playbooks/babysit.md)：

```text
/pstack-poteto-mode 照看这个 pr，让它变绿。
```

Babysit 盯着 PR，在 GitHub 上使用自带的观察器，可用时使用 Origin CLI，并按顺序处理阻塞：先冲突，再评审线程，再 CI。它绝不 rebase 或 force-push。遇到冲突或过时的基础，它会交还给你，并写明哪个分支需要 rebase。它对评论的分诊带着怀疑，因为人和机器人会把真实的问题和噪声混在同一个列表里。真实的发现得到修复，噪声则被驳回，并在线程上贴出反证。如果你只想知道状态，就问得小一些，Babysit 会直接回答而不启动循环：

```text
/pstack-poteto-mode 看看 pr 123。还有什么没处理的吗？
```

Babysit 停在可合并的状态。即使一切都绿，它也绝不合并，因为合并是另一个决定。

## 用 Shipping 落地整个栈

变绿不等于安全。准备好落地时，说出来：

```text
/pstack-poteto-mode 落地这个栈。
```

[发布（Shipping）playbook](../../../pstack-poteto-mode/playbooks/shipping.md) 在启用任何东西之前独立验证每个 PR。每个 PR 由一个全新的 agent 在真实环境中证明行为，而且评判改动的 agent 绝不是写它的那个。然后 Shipping 只从底部落地连续的已验证段，一次一个 PR，默认通过 GitHub，Origin 的 CLI 可用时通过 Origin，并汇报第一个断开链条的 PR。位于未验证 PR 之上的已验证 PR 要等待，因为合并它会把下面的缺口一并带进来。

下一页：[睡觉时让工作继续](./07-overnight.md)。
