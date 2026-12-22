# 值得照抄的提示词

换成真实的路径、skill 和完成检查。随意的措辞也有效。

## 理解

- `/pstack-poteto-mode 读一下 <线程>。用你自己的话、用大白话重述背后的问题。`
- `/pstack-in-your-own-words <又长又乱的请求>`
- `/pstack-sharpen <你准备发送的提示词>`
- `/pstack-reframe <你正在构建的东西，用你自己的话说>`
- `/pstack-poteto-mode 调查为什么会 <症状>。告诉我我们知道什么、你用了什么数据，以及你最好的几个假设。先不要改任何代码。`
- `用 /pstack-how 了解 <子系统>，然后用 /pstack-why 弄清它最近为什么坏了。`
- `/pstack-recall 我上周在 <主题> 上的工作，然后读 <issue>。`
- `/pstack-teach 你为什么这样实现，而不是 <另一种方式>？你牺牲了什么、换来了什么？`
- `/pstack-poteto-mode 接手这个分支。读决策日志，看完成了什么，然后继续。不要重做已完成的工作。`

## 构建

- Bug：`/pstack-poteto-mode <症状>。先复现，再修复并验证。`
- 应用中的 bug：`/pstack-poteto-mode 用 /verify-<app> 复现这个。如果在 main 上能复现，就修好它，并给我一段视频作为证明。`
- 有便宜测试的 bug：`/pstack-poteto-mode 先复现 <bug>。如果有便宜的测试路径，就用 /pstack-tdd。然后修复并重跑。`
- 功能：`/pstack-poteto-mode 增加 <行为>。<当前输出> 必须逐字节不变。两者都要验证。`
- 重构：`/pstack-poteto-mode 把 <代码> 移进一个模块，行为零改变。先记录当前输出，之后证明它没有变化。`
- 性能：`/pstack-poteto-mode <操作> 在 <测试数据> 上要花 <时间>。抓 trace，修掉测得的原因，给我看前后对比。`

## 设计与计划

- `/pstack-poteto-mode 为 <功能> 做几个原型方案。截图或录视频让我比较。`
- `/pstack-poteto-mode 我们需要 <功能>。先用 /pstack-architect 设计，用原型回答未决问题。继续之前让我评审。`
- `/pstack-poteto-mode 先写一份教程，讲我会怎样使用 <新包>。然后用 /pstack-teach 告诉我它为什么比现在的好。`
- `让 /pstack-arena 对这个线程和我们的做法给出第二意见。`
- `/pstack-poteto-mode 把这个设计变成计划。小而可验证的 PR，每个都有自己的验证步骤。`
- `/pstack-poteto-mode 计划把 <库> 迁移到 <目标>。小而可验证的 PR。结果必须与原来完全一致，bug 也包括在内。`

## 评审与发布

- `/pstack-interrogate 整个分支，但要带着怀疑。先不要改任何东西。除非是真实的 bug 或回退，否则不要挑小毛病。` “丢弃”列表也要读。
- `/pstack-no-prose <目录或仓库>` 审计面向 agent 的 markdown，把可强制执行的规则编码进代码和 lint，并通过盲测消融修剪其余部分。
- `/pstack-create-formal-verification-skill 证明 <性质> 在 <模块> 中成立，即使 <步骤> 交错或重试。` 该处代码合并或重构之后：`/pstack-maintain-formal-verification-skill`。
- `/pstack-swarm 用各自的检查脚本检查 <目录> 下的每个包。每个包一个 worker。一份报告。`
- `/pstack-poteto-mode 开 PR。小而有序的提交，证据写在描述里。`
- `/pstack-poteto-mode 照看这个 PR，让它变绿。` 只看状态：`/pstack-poteto-mode 看看 pr <编号>。还有什么没处理的吗？`
- `/pstack-poteto-mode 落地这个栈。`

## 离开与回来

- `/pstack-poteto-mode 我去睡了。在从 <基础> 拉出的全新 worktree 中完成 <目标>。完成的定义是 <检查>。保留决策日志。提交之前不用问我。/loop 直到完成。如果几个小时后真的卡住了，就停下来写明原因。`
- `/pstack-show-me-your-work 帮我跟上你昨晚做的事。` 先读它的“注意”一节。
- `/pstack-ketchup` 让你跟上这个聊天自你上一条消息以来的变化，并列出每个等着你的决定。
- `/pstack-poteto-mode 对这个队列全自动驾驶。每个条目相互独立。`
- `/pstack-poteto-mode 对这些改动自动驾驶，但不要合并。我来落地。`
- `/pstack-reflect 把我们学到的记下来，让下次运行不再重复。` 只批准会改变未来决策的编辑。
- `/pstack-bro` 用大白话重述上一条回复。
