# 构建改动并清理 diff

构建类 playbook 有一条共同的纪律。说出你观察到的，让 playbook 去要求证据。这一页展示每种常见的构建任务应在提示词里写什么，然后讲解让 diff 保持可评审的清理习惯。

## 用你知道的内容写每个构建 playbook 的提示词

修 bug 的提示词陈述症状，并要求先复现：

```text
/pstack-poteto-mode 这个命令在重试之后会输出两条记录。先复现，再修复并验证。
```

功能开发的提示词陈述行为，以及什么不能改变：

```text
/pstack-poteto-mode 加一个 --json 标志。文本输出保持逐字节不变。两种形式都要验证。
```

重构的提示词在移动结构之前先锁定行为：

```text
/pstack-poteto-mode 把解析移进一个模块，行为零改变。先记录当前输出，之后证明它没有变化。
```

性能的提示词陈述测量结果，而不是印象：

```text
/pstack-poteto-mode 在这份测试数据上启动要 1.8 秒。抓 trace，修掉测得的原因，给我看前后对比。
```

它们各自路由到对应的 playbook（[修 bug](../../../pstack-poteto-mode/playbooks/bug-fix.md)、[功能开发](../../../pstack-poteto-mode/playbooks/feature.md)、[重构](../../../pstack-poteto-mode/playbooks/refactoring.md)、[性能问题](../../../pstack-poteto-mode/playbooks/perf-issue.md)），由 playbook 补上你没有写的步骤：修复之前先复现，实现之前先命名数据形状，重组之前先锁定行为，优化之前先做 profile。

要持续改进某一个数字，有[爬山优化 playbook](../../../pstack-poteto-mode/playbooks/hillclimb.md)。给它指标、目标和最少尝试次数，它就会用冻结的测量框架，一次检验一个假设地循环。它保留有效的改进，回退其他一切。

两个性能 playbook 都会对自己的数字运行 [`/pstack-benchmark-checklist`](../../../pstack-benchmark-checklist/SKILL.md)。“性能问题”审查它的基线以及之后的每个数字，“爬山优化”在冻结框架之前审查它。[验证并发布](./06-verify-and-ship.md#用-pstack-benchmark-checklist-审查测得的数字)说明了何时需要自己输入它。

有时你想在任何修复之前先知道原因。对实时症状，例如泄漏、CPU 空转或视觉故障，[运行时取证 playbook](../../../pstack-poteto-mode/playbooks/runtime-forensics.md) 会给运行中的进程插桩。对已经采集的 profile，[Trace 取证 playbook](../../../pstack-poteto-mode/playbooks/trace-forensics.md) 读取产物，并把热帧映射到源码。两者返回的都是诊断，不是修复：

```text
/pstack-poteto-mode 这是一次慢启动的 cpuprofile。告诉我时间花在哪里、由哪些源码行负责。先不要修。
```

## 用 `/pstack-tdd` 先写失败的测试

当 bug 有便宜的本地测试路径时，整条提示词可以只有几个字：

```text
/pstack-tdd 实现
```

在上下文中，这就够了。[`/pstack-tdd`](../../../pstack-tdd/SKILL.md) 写出因预期原因而失败的最小测试，然后修复，然后重跑测试。如果测试需要大范围搭建框架或脆弱的 mock，skill 会说明，并改用最接近的可执行检查。在真实命令是更强证据的地方，不要强行写测试。

## 按名称加载 TypeScript 规则

[`pstack-typescript-best-practices`](../../../pstack-typescript-best-practices/SKILL.md) 把类型系统原则变成具体的规则：可辨识联合、边界处的 `unknown`、穷尽变体、从 schema 派生的类型。它不会自动加载，所以任务涉及 `.ts` 或 `.tsx` 文件时，输入 `/pstack-typescript-best-practices`。

## 提交之前先清理

[开 PR playbook](../../../pstack-poteto-mode/playbooks/opening-a-pr.md) 在每次提交之前对 diff 运行 `/deslop`，pstack-poteto-mode 则对 PR 描述和提交正文应用 [`/pstack-unslop`](../../../pstack-unslop/SKILL.md)。`/deslop` 随 `cursor-team-kit` 插件提供，不在 pstack 中。如果没有它，就用平实的话要求同样的结果：移除旁白式注释、没有依据的防护、死掉的兼容路径和无关的编辑。

对于行文，`/pstack-unslop` 接受一个目标以及你的任何额外规则：

```text
/pstack-unslop readme 的改动，不要破折号
```

你会形成自己的简写。对“unslop 一下，收紧”这样简短的提示词，skill 能很好地读懂意图。

## 用 `/pstack-no-comments` 去除注释

注释需要单独过一遍，而且不能由写它们的 agent 来做。作者会为自己的注释辩护，就像你会为你的注释辩护一样。所以在评审之前，把它们交给新的眼睛：

```text
/pstack-no-comments 这个 diff
```

[`/pstack-no-comments`](../../../pstack-no-comments/SKILL.md) 会启动 [Comment Sicko](../../../pstack-no-comments/references/comment-sicko.md)，一个只读的评审者，保留名单很短：许可证头、公开 API 的文档注释、解释代码无法说明之事的链接、由你无法改造的外部依赖强加的行为。其他的都删掉。你自己代码里的意外得不到这种放行。那条注释会以重构标记的形式返回，`/pstack-no-comments` 会从根因修复它采纳的标记。如果某条注释声称存在约束，例如“do not remove”，skill 会提议把这个说法编码成类型、测试或 lint。无论哪种方式，注释都会去掉。

这种分工值得记清楚。`/deslop` 清理代码里的套话，`/pstack-unslop` 清理行文里的套话，`/pstack-no-comments` 把注释交给没有写过它们的评审者。

**陷阱：** 清理不是可有可无的打磨。带有旁白式注释和防御性累赘的 diff，在评审者眼里就是没做完，而多出来的代码正是下一个 bug 藏身之处。如果 diff 感觉臃肿，在提交之前就说“deslop 一下”，不要等评审指出来。

下一页：[验证并发布](./06-verify-and-ship.md)。
