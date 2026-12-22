---
name: pstack-principle-boundary-discipline
description: "接入校验、错误处理或框架适配器时使用。把防护集中在系统边界（CLI、配置、网络、外部 API），内部信任类型，业务逻辑放在纯函数里。触发词：/pstack-principle-boundary-discipline、边界纪律、boundary discipline。"
disable-model-invocation: true
---

# 边界纪律（Boundary Discipline）

在数据跨越系统边界的地方（CLI 参数、配置文件、外部 API、网络）做校验、收窄类型和处理错误。进入内部之后就信任类型：不重复校验，不写多余的空值检查。在边界处把原始数据解析成领域类型，不让传输层和框架的类型出现在公开接口上。业务逻辑放在不依赖框架的纯函数里，调用它们的外壳要薄。

两个检验。这份数据此刻是否正在跨越边界？如果不是，这次校验就是多余的。这段逻辑能不能写成外壳直接调用的纯函数？如果能，就抽出来。
