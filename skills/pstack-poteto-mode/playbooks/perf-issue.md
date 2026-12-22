### 性能问题（Perf issue）

**测量的来龙去脉由你负责。计划、评审、验证数字。** 每个修复都要对应一次测量，不要用读源码代替测量。

1. 通过对应的控制 skill 采集基线 trace。用 **pstack-benchmark-checklist** skill 审查基线以及之后的每个数字。
2. 追踪代码，让假设有依据。没有运行过，就不要声称性能已到上限。
   按顺序尝试这些性能箴言，成本最低的在前：
   1. 不做。停掉结果没有人使用的工作，而不是让它更便宜。
   2. 做，但不要再做一次。
   3. 少做。
   4. 晚点做。
   5. 趁他们没在看的时候做。
   6. 并发做。
   7. 更便宜地做。

   靠前的箴言达到目标时，就停下。
3. 依据 trace 计划修复。如果跨越函数边界，先用 `pstack-architect`。用你配置的 perf-issue 模型（默认 `claude-opus-5-5-xhigh-fast`）把实现委派给子 agent。每个子 agent 的推理级别按“子 agent”一节，根据工作内容选择。评审 diff。采集修复后的 trace。
   应用 **pstack-principle-sequence-verifiable-units** 原则 skill，验证一次尝试再试下一个。
4. 解析并比较产物（JSON 导入 sqlite，做 diff）。“无法下结论”或表面不对都不算通过，要标出来。
5. 在 PR 中引用测量结果。
6. 运行**开 PR（Opening a PR）**。

如果是针对某个指标的持续改进，而不是一次性修复，使用“爬山优化”playbook（`playbooks/hillclimb.md`）。

**回复：** 基线数字、修复后数字、差值、产物路径。
