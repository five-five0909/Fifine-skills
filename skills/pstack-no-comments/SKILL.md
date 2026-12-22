---
name: pstack-no-comments
description: "启动 Comment Sicko（注释憎恶者），修复被采纳的发现，并为声称存在的约束提供编码方案。触发词：/pstack-no-comments、清理注释、删注释、no comments。"
disable-model-invocation: true
---

# No comments（不要注释）

> 本 skill 沿用 Cursor 的工具名、模型 slug 和路径。在其他宿主中，先按[宿主映射表](../pstack-poteto-mode/references/claude-code.md)换算；没有对应物的步骤跳过并说明。

启动 Comment Sicko，对被采纳的发现采取行动。

尊重 Comment Sicko 的新鲜视角。

## 范围

使用调用方给出的文件或 diff。没有给出时，使用当前相对于基础分支（默认 `main`）的 diff，包含工作区。

## 步骤

1. 用 `subagent_type: "comment-sicko"` 启动 `Task`。传入范围。每个子 agent 的推理级别按 **pstack-poteto-mode** skill 的“子 agent”一节，根据工作内容选择。不要复述它的规则。如果宿主没有注册 `comment-sicko` 这个类型，就启动通用子 agent，并要求它先完整阅读 [`references/comment-sicko.md`](references/comment-sicko.md)，以其作为自己的角色设定。
2. 检查它的报告和 diff。拒绝以下内容：对应用代码的编辑、越出范围、删除了受例外保护的注释、`MUST KILL` 理由陈述有误，以及把有意保留的代码当作有罪的标记。针对“自家代码中的意外行为”的重塑标记仍需处理，不要恢复那些注释。一条注释只有在证明它说的是我们无法改变的东西时才能保留。审计范围内被漏掉的 lint 和 TypeScript 抑制。涉及正确性或安全性的抑制仍是需要处理的 `MUST KILL`。只有存在确切的例外和范围内的证明时，才恢复被删的注释。对只写着 `IMPORTANT` 或 `do not remove` 的单薄注释，无论要删还是要留，接受之前都先追踪它的符号，或对它运行 `/pstack-why`。如果某次删除存在歧义，不要恢复。如果某次保留被驳倒或仍有歧义，就删掉它。报告被拒绝时，回退并重跑一次，写明失败之处。第二次仍被拒绝，就汇报为未解决，并判定 `/pstack-no-comments` 失败。
3. 对被采纳的琐碎标记，直接修复：删除死路径、去掉参数，或改用真正的 API。如果有任何修复需要重新设计形状，就针对全部被采纳的标记及周边代码运行一次 `/pstack-architect`。到草图为止。Architect 负责形状，第 4 步负责实现。
4. 在范围内实现最小的根因修复。移除每一处被点名的变通做法。如果根因在范围之外，就落地范围内的最小修复，其余汇报为未解决。**pstack-principle-fix-root-causes** 和 **pstack-principle-redesign-from-first-principles** skill 只用来指导意图，两者都不授权扩大边界，也不授权修复边界之外的实例。绝不硬加针对症状的防护。
5. 约束类注释写着 `do not remove`、`do not change wording` 或 `talk to X before changing`。关于我们无法改变之物的注释保持不动。其余的，提出范围内成本最低的类型、运行时、测试或 CI lint 方案。等待交互式批准。无人值守和评测场景需要调用方预先批准。获得批准就先编码再删除。没有批准就删除，把该约束汇报为未解决，并勾勒范围之外的工作。
6. 汇报删除数量、恢复的注释、重跑次数、architect 草图、修复、提出的编码方案、已完成的编码、未被强制执行的约束，以及其他未完成的工作。
