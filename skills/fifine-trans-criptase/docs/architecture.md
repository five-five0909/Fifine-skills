# 架构

`SKILL.md` 指导 agent；`scripts/semantic.mjs` 是本地 CLI。它调用 `scripts/lib.mjs`（会话读取、索引和检索）、`lib/code-search/`（代码检索）和 `lib/shared/`（配置、加锁、诊断）。不需要 MCP 服务器。

- 目标项目依次从显式参数、`CLAUDE_PROJECT_DIR` / `CODEX_PROJECT_ROOT`、当前工作目录解析。
- 会话索引按项目真实路径归组，同一项目的 Claude 和 Codex 会话在同一个索引里；代码索引独立存放。
- 两种索引都是增量更新，写入时加锁，中途失败可直接重跑。
- 代码读取限制在根目录内，不允许路径遍历和符号链接越界。
- 配置统一由 `lib/shared/config.mjs` 解析，优先级和安全边界见 `environment.md`。

索引包含明文，必须像源数据一样保护。
