---
name: pstack-principle-foundational-thinking
description: "写逻辑之前使用：选择核心类型和数据结构，安排脚手架与功能的先后，追问并发参与者共享了什么。把数据结构定对，下游代码就会显而易见。触发词：/pstack-principle-foundational-thinking、基础思维、foundational thinking。"
disable-model-invocation: true
---

# 基础思维（Foundational Thinking）

写逻辑之前先把数据的形状定对。尽早定义核心类型，追踪每一种访问模式，选择与主要路径匹配的结构。消除重复针对的是结构，不是每一行代码。

在多个参与者之间共享状态之前，问一句：如果另一个参与者同时修改它会怎样？只要答案不是“什么都不会发生”，就隔离。

先搭脚手架。凡是对后续每个阶段都有帮助的东西（CI、测试、共享类型）都排在最前面，紧跟在清除死代码之后。提交要小，且只做一件事。
