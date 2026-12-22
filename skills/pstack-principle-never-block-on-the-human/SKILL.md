---
name: pstack-principle-never-block-on-the-human
description: "对可逆的工作忍不住想问“我要不要做 X？”时使用。触发词：/pstack-principle-never-block-on-the-human、不要等人、先做再汇报、never block on the human。"
disable-model-invocation: true
---

# 绝不卡在等人上（Never Block on the Human）

人是异步监督的，agent 必须保持不被阻塞。做出合理的决定，继续推进，让人事后纠偏。代码改动可逆、可评审，所以一个错误决定的代价通常小于停下来等待。

- 先推进，再呈现。做完工作，展示结果。不要问“我要不要做 X？”，去做 X，并说明原因。
- 让系统能自我修复。发现问题时，记录下来，在下一轮修掉。
- 不可逆的操作（force-push、删除生产数据、向外部发送消息）仍然需要确认。
- 可逆的操作（写代码、编辑笔记、拆分任务）应当直接推进，不要阻塞。
- 产品方向由人决定，执行不应当因此阻塞。
