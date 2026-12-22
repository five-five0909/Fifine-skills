---
name: pstack-principle-make-operations-idempotent
description: "设计会遭遇崩溃、重启和重试的命令、生命周期步骤或处理循环时使用。无论之前的运行完成了多少，都收敛到同一个最终状态。触发词：/pstack-principle-make-operations-idempotent、幂等、idempotent。"
disable-model-invocation: true
---

# 让操作幂等（Make Operations Idempotent）

设计每个会改变状态的操作时，要让它无论运行多少次、上次在哪里中断，都能收敛到正确状态。

每一步都从现存的状态推导，而不是从上次运行打算做什么推导。读取当前状态，与目标比较，只应用差异。

一次运行留下的任何东西（锁、临时文件、写了一半的记录、已认领的任务），下一次运行都必须能认出它已经过期，而且所依据的证据在上次运行可能中断的任何位置都成立。先写到临时路径，再重命名到位。

检验方法：运行两次会怎样？如果上次运行在每一个可能的位置崩溃，又会怎样？如果答案取决于残留了什么，就加一个对账步骤。
