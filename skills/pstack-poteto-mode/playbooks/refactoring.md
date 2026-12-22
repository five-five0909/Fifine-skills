### 重构（Refactoring）

**契约由你负责。结构改变，行为不变。** 它不同于增加行为的“功能开发”，也不同于纠正行为的“修 bug”。

如果清理时发现缺了某个功能或有真实的 bug，就把它拆出去，先按锁定的契约发布结构改动。允许重新设计，但要说明，并路由到“功能开发”。大型或横切的结构工作属于 **pstack-figure-it-out** skill。本 playbook 针对聚焦到中等规模的改动。

1. 先锁定行为契约。追踪受影响的子系统来了解契约，然后在移动任何结构之前，写一个特征测试、快照或等价性框架来捕获当前行为。如果该区域没有覆盖，就在触碰结构之前写好这个锁定。类型检查和 lint 不算锁定。
2. 按 **pstack-principle-model-the-domain** 说出代码缺少的结构。形状已经清晰且局部时，保留平淡的代码。重塑必须消除分支或非法状态，而不是增加间接层。
3. 说出目标形状。陈述如果今天从头构建，模块布局、类型和调用图应当是什么样（**pstack-principle-foundational-thinking**、**pstack-principle-redesign-from-first-principles**）。如果目标跨越函数边界，移动之前先运行 **pstack-architect** skill 确定形状。
4. 先减后加。引入新形状之前，删除死代码，折叠只有一个调用方的包装，去掉多余的校验器，并移除孤立的引用（**pstack-principle-subtract-before-you-add**）。发布能到达目标形状的最小改动（**pstack-principle-laziness-protocol**）。“也许有用”的臆测性清理要回退。
5. 以保持行为不变的小步移动，每一步都让锁定保持绿色。对 API 重塑，在同一批里迁移每个调用方并删除旧 API（**pstack-principle-migrate-callers-then-delete-legacy-apis**）。没有兼容垫片，没有新旧并行的路径。对照实际文件抽查每次重命名。重命名会悄悄漏掉字符串、文字和反向引用中的用法。用你配置的 refactoring 模型（默认 `claude-opus-5-5-xhigh-fast`）把机械性编辑委派给子 agent，并给出具体的范围（文件路径、要移动的名称、要保持的行为）。每个子 agent 的推理级别按“子 agent”一节，根据工作内容选择。
6. 在真实产物上证明行为没有改变，而不是“能编译”（**pstack-principle-prove-it-works**）。对较大的重塑，运行一次等价性检查：对比新旧输出的脚本、对新代码重放的已录制基线，或通过相应的控制 skill 在对应表面上做冒烟运行。
7. 确认改动值得保留。衡量成功的标准是读者负担降低（**pstack-principle-minimize-reader-load**）。如果 diff 没有在任何地方降低读者负担，就回退它。
8. rebase 成小而有序的提交。先是减法提交，然后是重塑，然后是后续清理。用 **pstack-principle-sequence-verifiable-units** 原则 skill 来塑造它们，让每个保持行为的切片在下一个之前保持绿色。运行**开 PR（Opening a PR）**。

**回复：** 改变了的结构、你对照的锁定、等价性证明、读者负担的变化、发布了什么、回退了什么。没有新行为。
