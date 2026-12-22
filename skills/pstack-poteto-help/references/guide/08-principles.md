# 用原则名称来引导

pstack 把 24 条原则作为独立的 skill 提供。`/pstack-poteto-mode` 在每项多步骤任务开始时阅读它们的索引，应用任务所触发的那些，并在回复中写明应用了哪条原则以及它改变了哪个决定。

你不需要调用原则，而是用它们的名称来引导。每个名称都指向 agent 已经读过的完整规则，所以一个短语就能比一段指令更精确地调整工作方向。

## 实际怎么引导

假设 agent 正要在三个现有的适配器上再硬加一个：

```text
用“先减后加”。先删掉过时的适配器，再为剩下的做设计。
```

假设它因为构建通过就宣称成功：

```text
应用“证明它能用”。运行真实的导入流程，给我看写入的记录。
```

假设两次并行的尝试正要写入同一个分支：

```text
先分离，再串行化共享状态。给每次尝试自己的 worktree，不要用锁。
```

每个短语之所以有效，是因为背后的规则是具体的。agent 仍要在回复中说明这条规则改变了哪个决定。引用了原则却没有对应的决定，说明 agent 只是念出了名称，并没有应用它。

## 24 条原则速览

核心原则决定造多少，以及何时重新思考设计：

- [懒惰协议（Laziness Protocol）](../../../pstack-principle-laziness-protocol/SKILL.md)倾向于删除，以及能解决问题的最小改动。
- [基础思维（Foundational Thinking）](../../../pstack-principle-foundational-thinking/SKILL.md)在写逻辑之前选定核心数据结构。
- [从第一性原理重新设计（Redesign from First Principles）](../../../pstack-principle-redesign-from-first-principles/SKILL.md)像新需求从第一天就在那样并入它。
- [质疑前提（Attack the Premise）](../../../pstack-principle-attack-the-premise/SKILL.md)把两个或更多失败的修复所共有的前提写下来，在下一个修复之前直接检验它。
- [先减后加（Subtract Before You Add）](../../../pstack-principle-subtract-before-you-add/SKILL.md)先移除累赘，再在其上构建。
- [最小化读者负担（Minimize Reader Load）](../../../pstack-principle-minimize-reader-load/SKILL.md)折叠读者必须记在脑中的层和隐藏状态。
- [以结果为导向的执行（Outcome-Oriented Execution）](../../../pstack-principle-outcome-oriented-execution/SKILL.md)让重写向目标设计收敛，而不是保留一次性的兼容状态。
- [体验优先（Experience First）](../../../pstack-principle-experience-first/SKILL.md)优先选择用户得到的结果，而不是实现上的方便。
- [穷尽设计空间（Exhaust the Design Space）](../../../pstack-principle-exhaust-the-design-space/SKILL.md)在没有先例时构建两三个相互竞争的原型。
- [先造杠杆（Build the Lever）](../../../pstack-principle-build-the-lever/SKILL.md)构建能完成或证明工作的脚本，让评审者可以重跑。当 agent 总在手工做同一件事时，让它写出自己希望拥有的工具或 skill。如果脚本每次都能以同样的方式完成某一步，就用脚本，把 agent 留给需要判断的事。

架构原则决定状态、校验和兼容性放在哪里：

- [为领域建模（Model the Domain）](../../../pstack-principle-model-the-domain/SKILL.md)把重复的规则编码进一个结构，而不是散落的条件判断。
- [边界纪律（Boundary Discipline）](../../../pstack-principle-boundary-discipline/SKILL.md)在边界校验，信任内部类型。
- [类型系统纪律（Type System Discipline）](../../../pstack-principle-type-system-discipline/SKILL.md)让非法状态无法表示。
- [让操作幂等（Make Operations Idempotent）](../../../pstack-principle-make-operations-idempotent/SKILL.md)让重试收敛到同一个最终状态。
- [先迁移调用方，再删除旧 API（Migrate Callers Then Delete Legacy APIs）](../../../pstack-principle-migrate-callers-then-delete-legacy-apis/SKILL.md)在同一批里迁移并删除。
- [先分离，再串行化共享状态（Separate Before Serializing Shared State）](../../../pstack-principle-separate-before-serializing-shared-state/SKILL.md)先去掉共享，再加协调。

验证原则定义什么算证明：

- [证明它能用（Prove It Works）](../../../pstack-principle-prove-it-works/SKILL.md)验证真实产物，而不是代理指标。
- [修复根因（Fix Root Causes）](../../../pstack-principle-fix-root-causes/SKILL.md)在改代码之前先复现并追溯到原因。
- [把工作排成可验证的单元（Sequence Work into Verifiable Units）](../../../pstack-principle-sequence-verifiable-units/SKILL.md)让每个小单元都以检查结束，再开始下一个。
- [测试行为，而不是实现（Test Behavior, Not Implementation）](../../../pstack-principle-test-behavior-not-implementation/SKILL.md)断言代码使用者能观察到的东西，让测试在行为被破坏时失败，并经受住内部实现的变化。
- [解释数字（Explain the Number）](../../../pstack-principle-explain-the-number/SKILL.md)在任何人信任或汇报测得的数字之前，指出限制它的因素，并排除它测到了别的东西。[`/pstack-benchmark-checklist`](../../../pstack-benchmark-checklist/SKILL.md) 把它变成七个要用真实运行来回答的问题。

委派原则让并行工作保持理智：

- [保护上下文窗口（Guard the Context Window）](../../../pstack-principle-guard-the-context-window/SKILL.md)把大量阅读交给子 agent，主聊天只保留发现。
- [绝不卡在等人上（Never Block on the Human）](../../../pstack-principle-never-block-on-the-human/SKILL.md)对可逆的工作直接推进，然后呈现结果。

还有一条元原则：

- [把教训编码进结构（Encode Lessons in Structure）](../../../pstack-principle-encode-lessons-in-structure/SKILL.md)把你重复过两次的建议变成 lint、检查或脚本。[`/pstack-correct`](../../../pstack-correct/SKILL.md) 把它应用到整个仓库，见[把它变成你自己的](./09-make-it-yours.md#用-pstack-correct-修好环境)。

不要背这份列表。现在浏览一遍，等你发现 agent 做了某件本可以由其中某个名称避免的事时，再回来看。词汇就是这样记住的。

下一页：[把它变成你自己的](./09-make-it-yours.md)。
