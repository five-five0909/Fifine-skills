---
name: pstack-principle-redesign-from-first-principles
description: "把新需求并入现有设计时使用。触发词：/pstack-principle-redesign-from-first-principles、从第一性原理重新设计、redesign from first principles。"
disable-model-invocation: true
---

# 从第一性原理重新设计（Redesign From First Principles）

并入一个改动时，不要把它硬拴在现有设计上。要像这个需求从一开始就是基础假设那样重新设计。

- 读完所有受影响的文件，理解当前设计
- 问：“如果带着这个新需求从零开始写，我们会造出什么？”
- 让改动贯穿每一处引用：类型、文档、示例、设计理由
- 从整体上思考重新设计，然后增量交付

把改动并入现有设计时，这就是保留选择余地的方法。
