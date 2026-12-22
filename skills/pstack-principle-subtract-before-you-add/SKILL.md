---
name: pstack-principle-subtract-before-you-add
description: "安排新增、重构或重写的顺序时使用。先移除死代码、多余的校验器和残留引用，再在更简单的基础上构建。触发词：/pstack-principle-subtract-before-you-add、先减后加、subtract before you add。"
disable-model-invocation: true
---

# 先减后加（Subtract Before You Add）

演进一个系统时，先移除复杂度，再构建。默认做减法。

把简化当作持续的投入。让设计比你接手时稍微更简单、能力更强，而接口保持不变或更小。

- 把移除排在构建之前
- 先裁剪，再打磨（先达到最小状态，再投入质量）
- 为观察到的用法设计，而不是为臆测的边界情况设计
- 不写规格要求之外的臆测性校验器、解析器或防护
- 精简提示词（移除多余的指令和过多的模板）
- 如果一处引用没有新内容，就删除它，不要留空壳
