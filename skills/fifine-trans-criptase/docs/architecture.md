# 架构

`SKILL.md` 指导 agent；`scripts/semantic.mjs` 是本地 CLI。它调用 `scripts/lib.mjs` 中的转录逻辑、`lib/code-search/` 中的代码搜索，以及 `lib/shared/` 中共享的配置、加锁和诊断功能。不需要 MCP 服务器。

目标项目依次从显式参数、受支持的项目环境变量、当前工作目录解析。转录索引和代码索引相互独立。索引写入使用锁；索引可能包含明文，必须像源数据一样加以保护。代码读取会强制执行根目录、路径遍历和符号链接边界。配置和数据路径见 `environment.md`。
