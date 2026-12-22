---
name: pstack-principle-type-system-discipline
description: "设计类型、评审函数签名，或用任何静态类型语言写代码时使用。让非法状态无法表示，给语义原始类型加品牌，在边界解析外部数据，穷尽所有变体，从权威 schema 派生类型。触发词：/pstack-principle-type-system-discipline、类型系统纪律、type system discipline。"
disable-model-invocation: true
---

# 类型系统纪律（Type System Discipline）

让编译器拒绝不可能的状态、不匹配的原始类型和未处理的变体。

- **给语义原始类型加品牌。** 如果两个参数的原始类型相同但含义不同，就给它们各自的类型。在创建时校验一次。
- **外部数据在解析之前没有类型。** JSON、RPC 载荷、CLI 参数、配置、环境变量和数据库行，都要在边界处经过返回类型化模型的解析函数。
- **从权威 schema 派生类型。** 如果某个形状归 schema 文件所有，就从它派生类型，而不是手写一份平行的类型。

TypeScript 语法见 **pstack-typescript-best-practices** skill。
