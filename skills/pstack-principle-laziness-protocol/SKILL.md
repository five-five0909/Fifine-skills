---
name: pstack-principle-laziness-protocol
description: "重构、评估 diff 大小，或忍不住想加抽象、加层、层层传递信号时使用。倾向于删除，以及能解决问题的最小改动。触发词：/pstack-principle-laziness-protocol、懒惰协议、最小改动、laziness protocol。"
disable-model-invocation: true
---

# 懒惰协议（Laziness Protocol）

- **集中决策。** 不要在多个地方重复同一个选择。把它收进唯一的事实来源，再把结果作为一个简单的标志传下去。
- **最小化 diff。** 做能解决问题的最小改动。更少的行数胜过“优雅”的样板代码。
