---
name: pstack-principle-separate-before-serializing-shared-state
description: "并发参与者可能写同一个文件、分支、键或状态对象时使用。先消除共享；只有当单一共享写入方确实是不变量时，才用结构手段做串行化。触发词：/pstack-principle-separate-before-serializing-shared-state、先隔离再加锁、共享状态、shared state。"
disable-model-invocation: true
---

# 先分离，再串行化共享状态（Separate Before Serializing Shared State）

并发参与者可能写同一个文件、分支、键或对象时，先问它们是真的需要一个共享对象，还是只是在各自发布独立的事实。默认给每个参与者自己的文件、键、分支或状态目录，只在读取状态的地方合并。两个 worker 把各自的字段写进同一个 `state.json`，仍然是共享修改。

只有当单一共享写入目标确实是不变量时，才用结构手段串行化访问（锁文件、单一写入方、顺序阶段、compare-and-swap）。指令不是并发控制，“我们需要一把锁”是应当先检查的坏味道。
