---
name: pstack-principle-migrate-callers-then-delete-legacy-apis
description: "引入新的内部 API 而旧调用方仍然存在时使用。在同一批改动里迁移调用方并删除旧 API，而不是保留兼容层。触发词：/pstack-principle-migrate-callers-then-delete-legacy-apis、迁移调用方、删除旧接口、migrate callers。"
disable-model-invocation: true
---

# 先迁移调用方，再删除旧 API（Migrate Callers Then Delete Legacy APIs）

- 更新测试以断言新契约，删除只保护重构前实现细节的测试

**适用条件：**
- 没有外部用户依赖向后兼容
- 项目能够承受协调一致的破坏性变更
- 新 API 是某次简化或重构的一部分
