---
name: pstack-principle-guard-the-context-window
description: "上下文快被填满时使用：大量输出、长文件、重复读取、规划任务分发。把大块内容交给子 agent，主线程只保留摘要，不保留原始数据。触发词：/pstack-principle-guard-the-context-window、保护上下文窗口、guard the context window。"
disable-model-invocation: true
---

# 保护上下文窗口（Guard the Context Window）

**原因：** 上下文溢出会降低推理质量，产生压缩失真，并让进展停滞。

**做法：**
- **控制阶段大小，限定范围。** 限制每个阶段涉及的文件数，设定轮次预算，并把机制本身的开销算进去。
