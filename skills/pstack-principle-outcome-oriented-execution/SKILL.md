---
name: pstack-principle-outcome-oriented-execution
description: "在有明确阶段边界的计划内重写和迁移中使用。向目标架构收敛，不要用一次性的兼容代码维持平滑的中间状态。触发词：/pstack-principle-outcome-oriented-execution、结果导向、outcome-oriented。"
disable-model-invocation: true
---

# 以结果为导向的执行（Outcome-Oriented Execution）

为预期的、可验证的最终状态优化，而不是维持平滑的中间状态。

**原因：** 让每个中间步骤都完全稳定，往往会产生临时兼容代码，而这些代码会变成长期债务。向目标架构收敛，并在明确的验证边界上证明正确性。

**核心规则：**
- 最终状态的完整性优先于过渡期的稳定性
- 只要是有计划、有范围、可逆的，中间状态出现破坏是可以接受的

**护栏：**
- 只用于有明确阶段边界的计划内重写和迁移
- 声明哪些地方可以接受临时破坏
- 迁移期间，对正在改动的区域保留高信号的检查
- 计划完成时要求完整的静态验证和运行时验证
