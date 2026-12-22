---
name: pstack-principle-explain-the-number
description: "在测量之前使用，也在你信任、汇报或依据某个测得的数字行动之前使用：加速、回退、吞吐、延迟或评测结果。找出限制它的因素，并排除“它测到的其实是别的东西”。触发词：/pstack-principle-explain-the-number、解释数字、explain the number。"
disable-model-invocation: true
---

# 解释数字（Explain the Number）

- **运行之前先写下决策。** 说明什么结果会改变这个决策，以及噪声下限是多少。当多次运行之间的离散程度大于效应本身时，就停下来。
- **问“为什么不能再翻一倍？”** 依据运行期间采集的 profile 或计数器，指出限制结果的资源或代码路径。读代码猜出来的不算瓶颈。
- **列出这个数字还可能测到了什么**（错误、被跳过或命中缓存的工作、根本没运行的代码、某一边没有调优、噪声、小到无关紧要的部分），并逐一用证据排除。
- **让运行次数、离散程度和瓶颈始终与数字放在一起。**

性能数字，请运行 [pstack-benchmark-checklist](../pstack-benchmark-checklist/SKILL.md) skill。评测结果，要问：每次运行是否都完成了任务，差距在多次试验和多个模型上是否都成立，以及这个场景是否重要。
