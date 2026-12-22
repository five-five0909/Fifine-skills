# pstack 指南

> 译自上游 [pstack guide](https://github.com/cursor/plugins/tree/main/pstack/docs/guide)（v0.15.51，MIT）。插图链接指向上游仓库。

当你不再微观管理 agent 时，pstack 效果最好。你描述想要什么，以及怎样才算完成。`/pstack-poteto-mode` 选择 playbook，在步骤需要时运行其他 skill，并向你展示证据。本指南用贴近实际的提示词来教这个习惯。

你会学到：

1. [配置 pstack](./01-setup.md)。安装 skill 并选择模型。
2. [通过 `/pstack-poteto-mode` 分派工作](./02-poteto-mode.md)。给它一个目标，看它选择 playbook。
3. [理解代码](./03-understand.md)。先做只读调查，然后在编辑任何东西之前使用 `/pstack-how`、`/pstack-why`、`/pstack-teach` 和 `/pstack-recall`。
4. [设计改动](./04-design.md)。在代码锁定形状之前，使用 `/pstack-architect`、`/pstack-arena`、`/pstack-swarm`、`/pstack-interrogate`、原型和计划。
5. [构建并清理改动](./05-build-and-clean.md)。构建类 playbook、`/pstack-tdd`、`/pstack-unslop` 和 `/pstack-no-comments`。
6. [验证并发布](./06-verify-and-ship.md)。在真实应用上证明行为，对测试很少触及的部分做形式化验证，用 `/pstack-benchmark-checklist` 审查数字，然后开一个聚焦的 PR 并推进到合并。
7. [睡觉时让工作继续](./07-overnight.md)。先建立信任再循环、通宵契约、可审计的决策日志，以及超越单个 agent 的 Project 和自动化。
8. [用原则名称来引导](./08-principles.md)。能在任务中途调整 agent 方向的 24 个名称。
9. [把它变成你自己的](./09-make-it-yours.md)。你自己的 mode、针对重复错误的 `/pstack-correct`，以及如何测试对 skill 的改动。
10. [做法与陷阱](./10-recipes-and-pitfalls.md)。可以照抄的提示词和应当避开的错误。

第一次按顺序阅读。之后每一页都能单独使用。

卡住了，或分不清哪个 skill 合适时，输入 [`/pstack-poteto-help`](../../../pstack-poteto-help/SKILL.md) 并附上问题：

```text
/pstack-poteto-help 我该用哪个 skill 评审这个分支？
```

它会回答，给你一条可以发送的提示词，并链接答案所在的 skill 或指南页面。它不会开始干活，因为一次 pstack 运行会消耗真实的 token，所以由你在准备好时发送提示词。它只在你输入命令时运行。

## 如果只记住一件事

用你自己的话，给 agent 一个目标，以及检查它的方法：

```text
/pstack-poteto-mode 运行中途发生重试时，导出会写入重复的行。先复现，再修复并验证。
```

你不需要点名 playbook 或罗列 skill。“先复现”和一个可检查的结果，就是 `/pstack-poteto-mode` 需要的全部路由信号。它匹配到“修 bug”playbook，把步骤复制进待办列表，并在每一步触发时调用正确的 skill。

下一页：[配置 pstack](./01-setup.md)。
