---
name: pstack-principle-prove-it-works
description: "完成任务之后、宣布完成之前使用。对照真实产物验证（运行功能、读取真实值、检查 diff），而不是依赖代理指标、自我报告或“能编译”。触发词：/pstack-principle-prove-it-works、证明它能用、prove it works。"
disable-model-invocation: true
---

# 证明它能用（Prove It Works）

直接检查真实的东西来验证每一项输出：运行功能，读取真实值，检查 diff。代理指标（文件修改时间、自我报告、缓存的输出、“能编译”）都不算数。检查失败时，先怀疑观察方法，再怀疑系统。

能写成脚本就写成脚本。一个可以重跑比较的确定性脚本，胜过只看一次。把它的输出放在人能看到的地方，只有当这条轨迹日后需要审计时才提交进仓库。
